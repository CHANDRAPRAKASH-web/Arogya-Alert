import logging
import json
from groq import AsyncGroq
from config import GROQ_API_KEY, GROQ_MODEL
from db.firestore_client import get_patient, upsert_patient
from core.medical_data import DISEASE_SYMPTOM_MASTER

logger = logging.getLogger(__name__)
groq_client = AsyncGroq(api_key=GROQ_API_KEY)

async def process_triage(message: str, lang_code: str, user_hash: str, suspected_disease: str) -> dict:
    """
    Stateful follow-up Q&A loop for specific diseases.
    Ensures 3-4 questions are asked before a final assessment.
    """
    patient = get_patient(user_hash)
    chat_history = patient.get("chat_history", [])
    q_count = patient.get("current_question", 0)
    
    # Add user message to history
    chat_history.append({"role": "user", "content": message})
    
    disease_data = DISEASE_SYMPTOM_MASTER.get(suspected_disease, {})
    
    prompt = f"""
    You are an expert clinical triage assistant for rural India.
    The patient is being screened for: {suspected_disease.upper()}
    
    Target Symptoms: {disease_data.get('primary_symptoms', [])}
    High Risk Flags: {disease_data.get('high_risk_flags', [])}
    
    Rules:
    1. Ask ONE follow-up question at a time to check for these symptoms.
    2. Be empathetic but clinical.
    3. If you have enough information, or if we have already asked {q_count} questions (limit is 4), provide a final classification.
    
    Current Question Count: {q_count}/4
    
    Return ONLY JSON:
    {{
      "status": "ask" | "classified",
      "question": "next question in {lang_code}",
      "disease": "{suspected_disease}",
      "confidence": 0.0-1.0
    }}
    """
    
    try:
        response = await groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": prompt},
                *chat_history[-6:] # Last 3 turns
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        status = result.get("status", "ask")
        
        if status == "ask" and q_count < 4:
            bot_question = result.get("question")
            chat_history.append({"role": "assistant", "content": bot_question})
            
            upsert_patient(user_hash, {
                "chat_history": chat_history, 
                "disease_suspected": suspected_disease,
                "current_question": q_count + 1,
                "status": "classifying"
            })
            return {
                "should_proceed": False, 
                "response": bot_question,
                "disease": suspected_disease,
                "status": "classifying"
            }
            
        else: # "classified" or hit limit
            disease = result.get("disease", suspected_disease)
            confidence = float(result.get("confidence", 0.6))
            
            # Final summary and response template
            disease_data = DISEASE_SYMPTOM_MASTER.get(disease, {})
            recommendation = disease_data.get("action", "Please visit your nearest PHC.")
            food_list = disease_data.get("food_recommendations", {}).get("eat", [])
            food = "\n- ".join(food_list) if food_list else "Standard healthy diet."
            
            # Use LLM to generate the final response and a dashboard summary
            summary_prompt = f"""
            You are a health assistant summarizing a triage for {disease}.
            Language: {lang_code}
            
            Conversation History:
            {chat_history}
            
            Details:
            - Suspected Disease: {disease.upper()}
            - Confidence: {int(confidence*100)}%
            - Recommended Action: {recommendation}
            - Dietary Advice: {food}
            
            TASK:
            1. Generate a "user_response": A warm, empathetic final assessment in {lang_code}. 
               - Start with a reassuring statement (e.g., "Don't worry, we're here to help you get better.").
               - Use Emojis (e.g. ✅, 🏥, 🍎, ✨).
               - Use Bold headers.
               - Include sections: Assessment Complete, Suspected Condition, Action Required, Dietary Advice, and **✨ What to do next?**.
               - The "What to do next?" section should guide the user (e.g., "Shall I send a notification to your ASHA worker?", "Do you have any other questions for me?", "How are you feeling now?").
               - IMPORTANT: Always add a final line: "✅ *Send 'OK' when you are done with this assessment.*"
            2. Generate "dashboard_summaries": A brief clinical summary (max 10 words) in English, Kannada, and Tamil of the key symptoms confirmed.
            
            Return ONLY a valid JSON object:
            {{
                "user_response": "...",
                "dashboard_summaries": {{"en": "...", "kn": "...", "ta": "..."}}
            }}
            """
            
            summary_response = await groq_client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[{"role": "user", "content": summary_prompt}],
                temperature=0.3,
            )
            try:
                # Clean the response for JSON parsing
                content = summary_response.choices[0].message.content.strip()
                content = content.lstrip('\ufeff\n\r ')
                # Handle possible markdown backticks
                json_str = content
                if "```json" in content:
                    json_str = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    json_str = content.split("```")[1].split("```")[0].strip()
                
                try:
                    data = json.loads(json_str)
                    final_response = data.get("user_response", "")
                    dashboard_summaries = data.get("dashboard_summaries", {"en": "Symptom check complete."})
                except:
                    # Regex fallback if JSON is malformed
                    import re
                    match = re.search(r'"user_response":\s*"(.*?)"', json_str, re.DOTALL)
                    if match:
                        final_response = match.group(1).replace("\\n", "\n")
                        dashboard_summaries = {"en": "Symptom check complete."}
                    else:
                        raise ValueError("No user_response found")
                        
            except Exception as e:
                logger.error(f"[question_engine] Parsing failed: {e}")
                # Ultimate fallback: Clean up the raw string to remove JSON noise
                final_response = summary_response.choices[0].message.content.strip()
                final_response = re.sub(r'```(json)?', '', final_response).strip()
                final_response = re.sub(r'\{.*?"user_response":\s*"(.*?)".*\}', r'\1', final_response, flags=re.DOTALL)
                dashboard_summaries = {"en": "Symptom check complete."}

            # Update patient profile for Dashboard
            is_critical = confidence >= 0.8
            stage = "critical" if is_critical else "moderate"
            
            upsert_patient(user_hash, {
                "chat_history": chat_history, 
                "disease_suspected": disease, 
                "disease_stage": stage,
                "stage_detail_translations": dashboard_summaries,
                "status": "post_assessment",
                "current_question": 0
            })
            
            from db.firestore_client import append_symptom, update_ward_stats
            full_symptom_report = "\n".join([f"{msg['role']}: {msg['content']}" for msg in chat_history])
            append_symptom(user_hash, message=full_symptom_report, disease=disease, confidence=confidence)
            
            # Update Dashboard Analytics
            ward_id = patient.get("ward_id")
            update_ward_stats(ward_id, disease, is_critical)
            
            return {
                "should_proceed": True,
                "disease": disease,
                "confidence": confidence,
                "response": final_response
            }
            
    except Exception as e:
        logger.error(f"[question_engine] Error: {e}")
        return {"should_proceed": False, "response": "I'm sorry, I encountered an error. Please try again."}