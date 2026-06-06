from datetime import date
from pydantic import BaseModel


class MedicalRecordCreateRequest(BaseModel):
    pet_id: int
    hospital_id: int
    visit_date: date
    diagnosis: str
    treatment: str | None = None
    note: str | None = None


class MedicalRecordResponse(BaseModel):
    id: int
    pet_id: int
    hospital_id: int
    visit_date: date
    diagnosis: str
    treatment: str | None = None
    note: str | None = None

    class Config:
        from_attributes = True