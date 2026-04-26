import os
import hashlib
import hmac
import logging
from google.cloud import firestore
from config import FIREBASE_PROJECT_ID, HASH_SALT
from db.patient_schema import PatientProfile, SymptomReport

logger = logging.getLogger(__name__)

_db = None


def get_db():
    global _db
    if _db is None:
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "./firebase-service-account.json")
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = credentials_path
        _db = firestore.Client(project=FIREBASE_PROJECT_ID)
        logger.info("[firestore] Client initialized")
    return _db


def hash_number(whatsapp_number: str) -> str:
    """Double-hash privacy architecture: Raw phone number -> SHA-256 -> HMAC-SHA256"""
    clean = whatsapp_number.replace("whatsapp:", "").strip()
    step1 = hashlib.sha256(clean.encode()).hexdigest()
    step2 = hmac.new(HASH_SALT.encode(), step1.encode(), hashlib.sha256).hexdigest()
    return step2


def get_patient_ref(user_hash: str):
    return get_db().collection("patients").document(user_hash)


def get_patient(user_hash: str) -> dict:
    """CRUD: Read"""
    try:
        doc = get_patient_ref(user_hash).get()
        return doc.to_dict() if doc.exists else {}
    except Exception as e:
        logger.error(f"[firestore] get_patient failed: {e}")
        return {}


def create_patient(user_hash: str, pin_code: str = None, language: str = "en") -> dict:
    """CRUD: Create"""
    profile = PatientProfile(user_hash=user_hash, pin_code=pin_code, language=language)
    profile.update_village_id()
    
    data = profile.model_dump(exclude_none=True)
    try:
        data["last_updated"] = firestore.SERVER_TIMESTAMP
        get_patient_ref(user_hash).set(data)
        logger.info(f"[firestore] Created patient: {user_hash[:8]}...")
        return data
    except Exception as e:
        logger.error(f"[firestore] create_patient failed: {e}")
        return {}


def upsert_patient(user_hash: str, data: dict):
    """CRUD: Update"""
    try:
        # Protect symptoms_log from being overwritten by general updates
        if "symptoms_log" in data:
            del data["symptoms_log"]
            
        # Dynamically derive village_id if pin_code is updated
        if "pin_code" in data and data["pin_code"] and len(data["pin_code"]) >= 4:
            data["village_id"] = f"VIL-{data['pin_code'][:4]}"
            
        data["last_updated"] = firestore.SERVER_TIMESTAMP
        data["days_since_contact"] = 0
        get_patient_ref(user_hash).set(data, merge=True)
        logger.info(f"[firestore] Upserted patient: {user_hash[:8]}...")
    except Exception as e:
        logger.error(f"[firestore] upsert_patient failed: {e}")


def append_symptom(user_hash: str, message: str, disease: str = None, confidence: float = None, risk: str = None):
    """Append-only functionality for longitudinal health record."""
    try:
        report = SymptomReport(
            message=message,
            disease_suspected=disease,
            confidence=confidence,
            risk_level=risk
        ).model_dump(exclude_none=True)
        
        if "timestamp" in report and not isinstance(report["timestamp"], str):
            report["timestamp"] = report["timestamp"].isoformat()
            
        get_patient_ref(user_hash).update({
            "symptoms_log": firestore.ArrayUnion([report]),
            "last_updated": firestore.SERVER_TIMESTAMP
        })
        logger.info(f"[firestore] Appended symptom for: {user_hash[:8]}...")
    except Exception as e:
        logger.error(f"[firestore] append_symptom failed: {e}")


def delete_patient(user_hash: str):
    """CRUD: Delete"""
    try:
        get_patient_ref(user_hash).delete()
        logger.info(f"[firestore] Deleted patient: {user_hash[:8]}...")
    except Exception as e:
        logger.error(f"[firestore] delete_patient failed: {e}")


def mark_patient_visited(user_hash: str, status: bool = True):
    """Updates the visit status of a patient in the general triage collection."""
    try:
        get_patient_ref(user_hash).update({"is_visited": status})
        logger.info(f"[firestore] Patient {user_hash[:8]} marked as visited={status}")
    except Exception as e:
        logger.error(f"[firestore] mark_patient_visited failed: {e}")

def mark_pregnancy_visited(doc_id: str, status: bool = True):
    """Updates the visit status of a pregnant woman."""
    try:
        db = get_db()
        db.collection("pregnant_women").document(doc_id).update({"is_visited": status})
        logger.info(f"[firestore] Pregnancy record {doc_id[:8]} marked as visited={status}")
    except Exception as e:
        logger.error(f"[firestore] mark_pregnancy_visited failed: {e}")

def update_ward_stats(ward_id: str, disease: str, is_critical: bool = False):
    """Increments ward disease counts and priority scores in real-time."""
    try:
        if not ward_id: return
        ward_ref = get_db().collection("ward_summary").document(ward_id)
        ward_data = ward_ref.get().to_dict()
        
        if ward_data:
            counts = ward_data.get("disease_counts", {})
            counts[disease] = counts.get(disease, 0) + 1
            
            updates = {
                "disease_counts": counts,
                "total_patients": ward_data.get("total_patients", 0) + 1,
                "last_updated": firestore.SERVER_TIMESTAMP
            }
            if is_critical:
                updates["critical_count"] = ward_data.get("critical_count", 0) + 1
                updates["priority_score"] = ward_data.get("priority_score", 0) + 10
            else:
                updates["priority_score"] = ward_data.get("priority_score", 0) + 5
                
            ward_ref.update(updates)
            logger.info(f"[firestore] Ward stats updated for {ward_id}")
    except Exception as e:
        logger.error(f"[firestore] update_ward_stats failed: {e}")
