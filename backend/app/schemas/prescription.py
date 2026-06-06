from datetime import date
from pydantic import BaseModel


class PrescriptionCreateRequest(BaseModel):
    pet_id: int
    hospital_id: int
    prescribed_date: date
    medicine_name: str
    dosage: str | None = None
    frequency: str | None = None
    duration: str | None = None
    instruction: str | None = None
    file_path: str | None = None


class PrescriptionResponse(BaseModel):
    id: int
    pet_id: int
    hospital_id: int
    prescribed_date: date
    medicine_name: str
    dosage: str | None = None
    frequency: str | None = None
    duration: str | None = None
    instruction: str | None = None
    file_path: str | None = None

    class Config:
        from_attributes = True