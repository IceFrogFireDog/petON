from datetime import date
from pydantic import BaseModel


class HealthLogCreateRequest(BaseModel):
    pet_id: int
    log_date: date
    weight: str | None = None
    walk_time: str | None = None
    food_amount: str | None = None
    memo: str | None = None


class HealthLogResponse(BaseModel):
    id: int
    pet_id: int
    log_date: date
    weight: str | None = None
    walk_time: str | None = None
    food_amount: str | None = None
    memo: str | None = None

    class Config:
        from_attributes = True