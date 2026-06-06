from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.hospital import RecommendationRequest, RecommendationResponse
from app.services.recommendation_service import recommend_hospitals
from app.utils.symptom_specialty_map import SPECIALTIES


router = APIRouter()


@router.get("/specialties")
def list_specialties():
    """등록 가능한 진료 전문분야 목록."""
    return {"specialties": SPECIALTIES}


@router.post("/hospitals", response_model=RecommendationResponse)
def recommend(req: RecommendationRequest, db: Session = Depends(get_db)):
    """증상 텍스트 기반 동물병원 추천."""
    return recommend_hospitals(
        db,
        symptom_text=req.symptom_text or "",
        user_lat=req.user_latitude,
        user_lng=req.user_longitude,
        max_results=req.max_results,
    )
