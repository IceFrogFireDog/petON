from datetime import date
from pydantic import BaseModel


class VaccinationCreateRequest(BaseModel):
    pet_id: int
    hospital_id: int
    vaccine_name: str
    vaccination_date: date
    next_due_date: date | None = None
    note: str | None = None


class VaccinationResponse(BaseModel):
    id: int
    pet_id: int
    hospital_id: int
    vaccine_name: str
    vaccination_date: date
    next_due_date: date | None = None
    note: str | None = None

    class Config:
        from_attributes = True