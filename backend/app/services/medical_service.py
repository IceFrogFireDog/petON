from sqlalchemy.orm import Session

from app.models.medical_record import MedicalRecord
from app.models.vaccination import Vaccination
from app.models.prescription import Prescription
from app.models.health_log import HealthLog
from app.repositories.medical_repository import (
    create_medical_record,
    get_medical_records_by_pet_id,
    create_vaccination,
    get_vaccinations_by_pet_id,
    create_prescription,
    get_prescriptions_by_pet_id,
    create_health_log,
    get_health_logs_by_pet_id,
)


def register_medical_record(db: Session, data):
    record = MedicalRecord(
        pet_id=data.pet_id,
        hospital_id=data.hospital_id,
        visit_date=data.visit_date,
        diagnosis=data.diagnosis,
        treatment=data.treatment,
        note=data.note,
    )
    return create_medical_record(db, record)


def get_pet_medical_records(db: Session, pet_id: int):
    return get_medical_records_by_pet_id(db, pet_id)


def register_vaccination(db: Session, data):
    vaccination = Vaccination(
        pet_id=data.pet_id,
        hospital_id=data.hospital_id,
        vaccine_name=data.vaccine_name,
        vaccination_date=data.vaccination_date,
        next_due_date=data.next_due_date,
        note=data.note,
    )
    return create_vaccination(db, vaccination)


def get_pet_vaccinations(db: Session, pet_id: int):
    return get_vaccinations_by_pet_id(db, pet_id)


def register_prescription(db: Session, data):
    prescription = Prescription(
        pet_id=data.pet_id,
        hospital_id=data.hospital_id,
        prescribed_date=data.prescribed_date,
        medicine_name=data.medicine_name,
        dosage=data.dosage,
        frequency=data.frequency,
        duration=data.duration,
        instruction=data.instruction,
        file_path=data.file_path,
    )
    return create_prescription(db, prescription)


def get_pet_prescriptions(db: Session, pet_id: int):
    return get_prescriptions_by_pet_id(db, pet_id)


def register_health_log(db: Session, data):
    health_log = HealthLog(
        pet_id=data.pet_id,
        log_date=data.log_date,
        weight=data.weight,
        walk_time=data.walk_time,
        food_amount=data.food_amount,
        memo=data.memo,
    )
    return create_health_log(db, health_log)


def get_pet_health_logs(db: Session, pet_id: int):
    return get_health_logs_by_pet_id(db, pet_id)