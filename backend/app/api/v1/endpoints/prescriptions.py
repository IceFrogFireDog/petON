from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.prescription import PrescriptionCreateRequest, PrescriptionResponse
from app.services.medical_service import register_prescription, get_pet_prescriptions

router = APIRouter()


@router.post("/", response_model=PrescriptionResponse)
def create_prescription(data: PrescriptionCreateRequest, db: Session = Depends(get_db)):
    return register_prescription(db, data)


@router.get("/pet/{pet_id}", response_model=list[PrescriptionResponse])
def get_prescriptions(pet_id: int, db: Session = Depends(get_db)):
    return get_pet_prescriptions(db, pet_id)