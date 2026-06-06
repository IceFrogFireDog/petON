from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.medical_record import MedicalRecordCreateRequest, MedicalRecordResponse
from app.services.medical_service import register_medical_record, get_pet_medical_records

router = APIRouter()


@router.post("/", response_model=MedicalRecordResponse)
def create_medical_record(data: MedicalRecordCreateRequest, db: Session = Depends(get_db)):
    return register_medical_record(db, data)


@router.get("/pet/{pet_id}", response_model=list[MedicalRecordResponse])
def get_medical_records(pet_id: int, db: Session = Depends(get_db)):
    return get_pet_medical_records(db, pet_id)