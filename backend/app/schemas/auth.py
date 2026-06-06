from pydantic import BaseModel, EmailStr


class UserSignupRequest(BaseModel):
    name: str
    email: EmailStr
    username: str
    password: str
    phone: str | None = None


class UserLoginRequest(BaseModel):
    username: str
    password: str


class HospitalSignupRequest(BaseModel):
    hospital_name: str
    business_number: str
    manager_name: str
    email: EmailStr
    username: str
    password: str
    address: str | None = None
    phone: str | None = None
    # 진료 전문분야 (수동 입력, 미입력 시 네이버 자동 분석으로 채워짐)
    specialty: str | None = None


class HospitalLoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
