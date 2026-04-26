from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone

class SymptomReport(BaseModel):
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    message: str
    disease_suspected: Optional[str] = None
    confidence: Optional[float] = None
    risk_level: Optional[str] = None

class PatientProfile(BaseModel):
    user_hash: str
    language: str = "en"
    status: str = "new"  # new, onboarding, triage, resolved
    onboarding_step: Optional[str] = "ask_name"
    name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    ward_id: Optional[str] = None
    is_visited: bool = False
    pin_code: Optional[str] = None
    village_id: Optional[str] = None
    chat_history: List[Dict[str, Any]] = Field(default_factory=list)
    symptoms_log: List[SymptomReport] = Field(default_factory=list)
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def update_village_id(self):
        """Derives village_id from the first 4 digits of the PIN code, if available."""
        if self.pin_code and len(self.pin_code) >= 4:
            self.village_id = f"VIL-{self.pin_code[:4]}"
        return self.village_id

    def add_symptom(self, message: str, disease: str = None, confidence: float = None, risk: str = None):
        """Appends a new symptom report to the longitudinal health record."""
        report = SymptomReport(
            message=message,
            disease_suspected=disease,
            confidence=confidence,
            risk_level=risk
        )
        self.symptoms_log.append(report)
        self.last_updated = datetime.now(timezone.utc)
