from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.health_log import HealthLogCreateRequest, HealthLogResponse
from app.services.medical_service import register_health_log, get_pet_health_logs

router = APIRouter()


@router.post("/", response_model=HealthLogResponse)
def create_health_log(data: HealthLogCreateRequest, db: Session = Depends(get_db)):
    return register_health_log(db, data)


@router.get("/pet/{pet_id}", response_model=list[HealthLogResponse])
def get_health_logs(pet_id: int, db: Session = Depends(get_db)):
    return get_pet_health_logs(db, pet_id)