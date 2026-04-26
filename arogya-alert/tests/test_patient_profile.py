import sys
import os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, ".")

from db.firestore_client import (
    hash_number,
    create_patient,
    upsert_patient,
    append_symptom,
    get_patient,
    delete_patient
)
from db.patient_schema import PatientProfile

def test_1_privacy_double_hash():
    number = "whatsapp:+919876543210"
    hash1 = hash_number(number)
    hash2 = hash_number(number)
    # Ensure it's deterministic and doesn't match single sha256
    import hashlib
    single_sha = hashlib.sha256("+919876543210".encode()).hexdigest()
    assert hash1 == hash2
    assert hash1 != single_sha
    print("✅ PASS | Double-hash privacy architecture")

def test_2_create_with_pin():
    profile = PatientProfile(user_hash="temp_hash", pin_code="560034")
    profile.update_village_id()
    assert profile.village_id == "VIL-5600"
    print("✅ PASS | Derive village_id from PIN code on create")

def test_3_create_without_pin():
    profile = PatientProfile(user_hash="temp_hash")
    profile.update_village_id()
    assert profile.village_id is None
    print("✅ PASS | Gracefully handle missing PIN code")

def test_4_default_language():
    profile = PatientProfile(user_hash="temp_hash")
    assert profile.language == "en"
    print("✅ PASS | Schema defaults to 'en' language")

def test_5_default_status():
    profile = PatientProfile(user_hash="temp_hash")
    assert profile.status == "new"
    print("✅ PASS | Schema defaults to 'new' status")

def test_6_default_timestamp():
    profile = PatientProfile(user_hash="temp_hash")
    assert profile.last_updated is not None
    print("✅ PASS | Schema sets default timestamp")

def test_7_create_patient_db():
    user_hash = "test_user_db_123"
    create_patient(user_hash, pin_code="110011")
    patient = get_patient(user_hash)
    assert patient["village_id"] == "VIL-1100"
    assert patient["status"] == "new"
    print("✅ PASS | DB Create patient")

def test_8_upsert_patient_db():
    user_hash = "test_user_db_123"
    upsert_patient(user_hash, {"status": "asking_questions"})
    patient = get_patient(user_hash)
    assert patient["status"] == "asking_questions"
    print("✅ PASS | DB Upsert patient status")

def test_9_upsert_village_id_update():
    user_hash = "test_user_db_123"
    upsert_patient(user_hash, {"pin_code": "400001"})
    patient = get_patient(user_hash)
    assert patient["village_id"] == "VIL-4000"
    print("✅ PASS | DB Dynamic village_id update on PIN change")

def test_10_append_symptom():
    user_hash = "test_user_db_123"
    append_symptom(user_hash, message="I have fever", disease="unknown", confidence=0.0)
    patient = get_patient(user_hash)
    assert len(patient.get("symptoms_log", [])) >= 1
    print("✅ PASS | DB Append symptom to log")

def test_11_upsert_protects_symptoms():
    user_hash = "test_user_db_123"
    upsert_patient(user_hash, {"status": "classified", "symptoms_log": []})
    patient = get_patient(user_hash)
    # symptoms_log should NOT have been overwritten
    assert len(patient.get("symptoms_log", [])) >= 1
    print("✅ PASS | DB Upsert protects symptoms_log[] from overwrite")

def test_12_delete_patient():
    user_hash = "test_user_db_123"
    delete_patient(user_hash)
    patient = get_patient(user_hash)
    assert not patient
    print("✅ PASS | DB Delete patient")

def run_all():
    print("=" * 60)
    print("🧪 Patient Memory Layer Tests")
    print("=" * 60)
    test_1_privacy_double_hash()
    test_2_create_with_pin()
    test_3_create_without_pin()
    test_4_default_language()
    test_5_default_status()
    test_6_default_timestamp()
    test_7_create_patient_db()
    test_8_upsert_patient_db()
    test_9_upsert_village_id_update()
    test_10_append_symptom()
    test_11_upsert_protects_symptoms()
    test_12_delete_patient()
    print("=" * 60)
    print("🎉 All 12 tests passed!")

if __name__ == "__main__":
    run_all()
