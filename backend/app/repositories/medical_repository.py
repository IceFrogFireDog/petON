from sqlalchemy.orm import Session

from app.models.medical_record import MedicalRecord
from app.models.vaccination import Vaccination
from app.models.prescription import Prescription
from app.models.health_log import HealthLog
from app.models.notification import Notification


def create_medical_record(db: Session, medical_record: MedicalRecord):
    db.add(medical_record)
    db.commit()
    db.refresh(medical_record)
    return medical_record


def get_medical_records_by_pet_id(db: Session, pet_id: int):
    return db.query(MedicalRecord).filter(MedicalRecord.pet_id == pet_id).all()


def create_vaccination(db: Session, vaccination: Vaccination):
    db.add(vaccination)
    db.commit()
    db.refresh(vaccination)
    return vaccination


def get_vaccinations_by_pet_id(db: Session, pet_id: int):
    return db.query(Vaccination).filter(Vaccination.pet_id == pet_id).all()


def create_prescription(db: Session, prescription: Prescription):
    db.add(prescription)
    db.commit()
    db.refresh(prescription)
    return prescription


def get_prescriptions_by_pet_id(db: Session, pet_id: int):
    return db.query(Prescription).filter(Prescription.pet_id == pet_id).all()


def create_health_log(db: Session, health_log: HealthLog):
    db.add(health_log)
    db.commit()
    db.refresh(health_log)
    return health_log


def get_health_logs_by_pet_id(db: Session, pet_id: int):
    return db.query(HealthLog).filter(HealthLog.pet_id == pet_id).all()


def create_notification(db: Session, notification: Notification):
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def get_notifications_by_user_id(db: Session, user_id: int):
    return db.query(Notification).filter(Notification.user_id == user_id).all()