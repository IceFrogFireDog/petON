from pydantic import BaseModel, EmailStr


class HospitalApproveRequest(BaseModel):
    hospital_id: int


class HospitalResponse(BaseModel):
    id: int
    hospital_name: str
    business_number: str
    manager_name: str
    email: EmailStr
    username: str
    address: str | None = None
    phone: str | None = None
    status: str
    specialty: str | None = None

    class Config:
        from_attributes = True


class HospitalRecommendation(BaseModel):
    id: int
    hospital_name: str
    address: str | None = None
    phone: str | None = None
    specialty: str | None = None
    matched_specialties: list[str]
    match_score: float
    naver_map_url: str
    google_map_url: str

    class Config:
        from_attributes = True


class RecommendationRequest(BaseModel):
    symptom_text: str
    max_results: int = 10


class RecommendationResponse(BaseModel):
    detected_specialties: list[str]
    extracted_keywords: list[str]
    recommendations: list[HospitalRecommendation]
