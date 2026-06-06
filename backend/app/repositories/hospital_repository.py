from sqlalchemy.orm import Session

from app.models.hospital import Hospital


def get_hospital_by_username(db: Session, username: str):
    return db.query(Hospital).filter(Hospital.username == username).first()


def get_hospital_by_email(db: Session, email: str):
    return db.query(Hospital).filter(Hospital.email == email).first()


def get_hospital_by_business_number(db: Session, business_number: str):
    return db.query(Hospital).filter(Hospital.business_number == business_number).first()


def create_hospital(db: Session, hospital: Hospital):
    db.add(hospital)
    db.commit()
    db.refresh(hospital)
    return hospital


def get_pending_hospitals(db: Session):
    return db.query(Hospital).filter(Hospital.status == "pending").all()


def get_hospital_by_id(db: Session, hospital_id: int):
    return db.query(Hospital).filter(Hospital.id == hospital_id).first()


def update_hospital_status(db: Session, hospital: Hospital, status: str):
    hospital.status = status
    db.commit()
    db.refresh(hospital)
    return hospital