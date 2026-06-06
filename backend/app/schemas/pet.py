from datetime import date
from pydantic import BaseModel


class PetCreateRequest(BaseModel):
    owner_id: int
    name: str
    species: str
    breed: str | None = None
    birth_date: date | None = None
    gender: str | None = None
    weight: str | None = None
    photo_path: str | None = None


class PetUpdateRequest(BaseModel):
    name: str | None = None
    species: str | None = None
    breed: str | None = None
    birth_date: date | None = None
    gender: str | None = None
    weight: str | None = None
    photo_path: str | None = None


class PetResponse(BaseModel):
    id: int
    owner_id: int
    name: str
    species: str
    breed: str | None = None
    birth_date: date | None = None
    gender: str | None = None
    weight: str | None = None
    photo_path: str | None = None

    class Config:
        from_attributes = True