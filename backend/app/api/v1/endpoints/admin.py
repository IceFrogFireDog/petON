from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.hospital import HospitalApproveRequest, HospitalResponse
from app.schemas.common import MessageResponse
from app.services.hospital_service import (
    get_pending_hospital_list,
    approve_hospital,
    reject_hospital,
)

router = APIRouter()


@router.get("/hospitals/pending", response_model=list[HospitalResponse])
def get_pending_hospitals(db: Session = Depends(get_db)):
    return get_pending_hospital_list(db)


@router.patch("/hospitals/approve", response_model=MessageResponse)
def approve(data: HospitalApproveRequest, db: Session = Depends(get_db)):
    approve_hospital(db, data.hospital_id)
    return {"message": "병원 계정이 승인되었습니다."}


@router.patch("/hospitals/reject", response_model=MessageResponse)
def reject(data: HospitalApproveRequest, db: Session = Depends(get_db)):
    reject_hospital(db, data.hospital_id)
    return {"message": "병원 계정이 반려되었습니다."}