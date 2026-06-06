from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.hospital import HospitalResponse
from app.services.hospital_analyzer import (
    analyze_hospital,
    analyze_and_save_by_id,
)
from app.repositories.hospital_repository import get_hospital_by_id


router = APIRouter()


@router.get("/{hospital_id}", response_model=HospitalResponse)
def read_hospital(hospital_id: int, db: Session = Depends(get_db)):
    h = get_hospital_by_id(db, hospital_id)
    if not h:
        raise HTTPException(status_code=404, detail="병원을 찾을 수 없습니다.")
    return h


@router.post("/{hospital_id}/analyze")
def reanalyze_hospital(hospital_id: int, db: Session = Depends(get_db)):
    """네이버 검색 API를 이용해 진료 분야를 재분석하고 specialty에 저장."""
    result = analyze_and_save_by_id(db, hospital_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.post("/preview-analyze")
def preview_analyze(payload: dict, db: Session = Depends(get_db)):
    """
    가입 전 미리보기용. payload = {"hospital_name": str, "address": str | None}
    DB에 저장하지 않고 분석 결과만 반환한다.
    """
    name = (payload.get("hospital_name") or "").strip()
    address = (payload.get("address") or "").strip() or None
    if not name:
        raise HTTPException(status_code=400, detail="hospital_name이 필요합니다.")
    return analyze_hospital(name, address)
