from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.vaccination import VaccinationCreateRequest, VaccinationResponse
from app.services.medical_service import register_vaccination, get_pet_vaccinations

router = APIRouter()


@router.post("/", response_model=VaccinationResponse)
def create_vaccination(data: VaccinationCreateRequest, db: Session = Depends(get_db)):
    return register_vaccination(db, data)


@router.get("/pet/{pet_id}", response_model=list[VaccinationResponse])
def get_vaccinations(pet_id: int, db: Session = Depends(get_db)):
    return get_pet_vaccinations(db, pet_id)