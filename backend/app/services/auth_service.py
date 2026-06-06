from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.hospital import Hospital
from app.repositories.user_repository import (
    get_user_by_username,
    get_user_by_email,
    create_user,
)
from app.repositories.hospital_repository import (
    get_hospital_by_username,
    get_hospital_by_email,
    get_hospital_by_business_number,
    create_hospital,
)
from app.core.security import hash_password, verify_password, create_user_token
from app.services.hospital_analyzer import analyze_and_save


def signup_user(db: Session, data):
    if get_user_by_username(db, data.username):
        raise HTTPException(status_code=400, detail="이미 사용 중인 아이디입니다.")
    if get_user_by_email(db, data.email):
        raise HTTPException(status_code=400, detail="이미 사용 중인 이메일입니다.")

    user = User(
        name=data.name,
        email=data.email,
        username=data.username,
        password=hash_password(data.password),
        phone=data.phone,
        role="user",
    )
    create_user(db, user)
    return {"message": "개인 회원가입이 완료되었습니다."}


def login_user(db: Session, data):
    user = get_user_by_username(db, data.username)

    if not user or not verify_password(data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="아이디 또는 비밀번호가 올바르지 않습니다.",
        )

    token = create_user_token(user.username, user.role)
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role,
    }


def signup_hospital(db: Session, data):
    if get_hospital_by_username(db, data.username):
        raise HTTPException(status_code=400, detail="이미 사용 중인 병원 아이디입니다.")
    if get_hospital_by_email(db, data.email):
        raise HTTPException(status_code=400, detail="이미 사용 중인 이메일입니다.")
    if get_hospital_by_business_number(db, data.business_number):
        raise HTTPException(status_code=400, detail="이미 등록된 사업자등록번호입니다.")

    hospital = Hospital(
        hospital_name=data.hospital_name,
        business_number=data.business_number,
        manager_name=data.manager_name,
        email=data.email,
        username=data.username,
        password=hash_password(data.password),
        address=data.address,
        phone=data.phone,
        status="pending",
        specialty=getattr(data, "specialty", None),
    )
    create_hospital(db, hospital)

    # 네이버 검색 API 자동 분석 시도 (실패해도 가입은 진행)
    analyzed_specialties: list[str] = []
    try:
        result = analyze_and_save(db, hospital)
        if result.get("enabled"):
            analyzed_specialties = result.get("specialties", [])
    except Exception as e:
        print(f"[hospital_signup] 자동 분석 실패(무시): {e}")

    message = "병원 회원가입 신청이 완료되었습니다. 관리자 승인 후 로그인할 수 있습니다."
    if analyzed_specialties:
        message += f" (자동 분석된 진료분야: {', '.join(analyzed_specialties)})"
    return {"message": message}


def login_hospital(db: Session, data):
    hospital = get_hospital_by_username(db, data.username)

    if not hospital or not verify_password(data.password, hospital.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="아이디 또는 비밀번호가 올바르지 않습니다.",
        )

    if hospital.status != "approved":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="관리자 승인 후 로그인할 수 있습니다.",
        )

    token = create_user_token(hospital.username, "hospital")
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": "hospital",
    }