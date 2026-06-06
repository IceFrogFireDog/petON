from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.repositories.hospital_repository import (
    get_pending_hospitals,
    get_hospital_by_id,
    update_hospital_status,
)


def get_pending_hospital_list(db: Session):
    return get_pending_hospitals(db)


def approve_hospital(db: Session, hospital_id: int):
    hospital = get_hospital_by_id(db, hospital_id)
    if not hospital:
        raise HTTPException(status_code=404, detail="병원 정보를 찾을 수 없습니다.")
    return update_hospital_status(db, hospital, "approved")


def reject_hospital(db: Session, hospital_id: int):
    hospital = get_hospital_by_id(db, hospital_id)
    if not hospital:
        raise HTTPException(status_code=404, detail="병원 정보를 찾을 수 없습니다.")
    return update_hospital_status(db, hospital, "rejected")