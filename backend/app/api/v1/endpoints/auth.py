from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User
from app.models.hospital import Hospital
from app.schemas.auth import (
    UserSignupRequest,
    UserLoginRequest,
    HospitalSignupRequest,
    HospitalLoginRequest,
    TokenResponse,
)
from app.schemas.common import MessageResponse
from app.services.auth_service import (
    signup_user,
    login_user,
    signup_hospital,
    login_hospital,
)

router = APIRouter()


def _extract_token(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Authorization 헤더가 없습니다.")
    return authorization.split(" ", 1)[1].strip()


@router.get("/me")
def get_me(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    """현재 로그인된 사용자의 id/username/role/이름 정보를 반환."""
    token = _extract_token(authorization)
    payload = decode_access_token(token)
    username = payload.get("sub")
    role = payload.get("role")

    if role == "hospital":
        h = db.query(Hospital).filter(Hospital.username == username).first()
        if not h:
            raise HTTPException(status_code=404, detail="병원을 찾을 수 없습니다.")
        return {
            "id": h.id,
            "username": h.username,
            "role": "hospital",
            "name": h.hospital_name,
            "email": h.email,
            "status": h.status,
        }
    else:
        u = db.query(User).filter(User.username == username).first()
        if not u:
            raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")
        return {
            "id": u.id,
            "username": u.username,
            "role": u.role,
            "name": u.name,
            "email": u.email,
        }


@router.post("/user/signup", response_model=MessageResponse)
def user_signup(data: UserSignupRequest, db: Session = Depends(get_db)):
    return signup_user(db, data)


@router.post("/user/login", response_model=TokenResponse)
def user_login(data: UserLoginRequest, db: Session = Depends(get_db)):
    return login_user(db, data)


@router.post("/hospital/signup", response_model=MessageResponse)
def hospital_signup(data: HospitalSignupRequest, db: Session = Depends(get_db)):
    return signup_hospital(db, data)


@router.post("/hospital/login", response_model=TokenResponse)
def hospital_login(data: HospitalLoginRequest, db: Session = Depends(get_db)):
    return login_hospital(db, data)