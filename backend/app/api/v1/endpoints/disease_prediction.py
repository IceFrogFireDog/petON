from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.disease_prediction_service import (
    predict_for_pet,
    predict_manual,
)


router = APIRouter()


class ManualPredictRequest(BaseModel):
    species: str | None = None
    breed: str | None = None
    age_years: float | None = None
    record_text: str = ""


@router.get("/pet/{pet_id}")
def predict_by_pet(pet_id: int, db: Session = Depends(get_db)):
    """등록된 펫의 종/품종/생일/진료기록을 기반으로 가능 질환 예측."""
    result = predict_for_pet(db, pet_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.post("/manual")
def predict_by_manual(req: ManualPredictRequest):
    """펫 등록 없이 직접 정보를 입력해 예측."""
    return predict_manual(
        species=req.species,
        breed=req.breed,
        age_years=req.age_years,
        record_text=req.record_text,
    )
