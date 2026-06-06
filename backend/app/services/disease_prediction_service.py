"""반려동물 질병 예측 서비스 (룰 기반)."""

from __future__ import annotations

from datetime import date

from sqlalchemy.orm import Session

from app.models.pet import Pet
from app.models.medical_record import MedicalRecord
from app.utils.breed_disease_map import collect_diseases


def _calculate_age_years(birth_date) -> float | None:
    if not birth_date:
        return None
    today = date.today()
    days = (today - birth_date).days
    if days < 0:
        return None
    return round(days / 365.25, 2)


def _build_record_text(records: list[MedicalRecord]) -> str:
    parts: list[str] = []
    for r in records:
        if r.diagnosis:
            parts.append(r.diagnosis)
        if r.treatment:
            parts.append(r.treatment)
        if r.note:
            parts.append(r.note)
    return " \n ".join(parts)


def predict_for_pet(db: Session, pet_id: int, record_limit: int = 30) -> dict:
    """펫 ID로 예측. Pet/MedicalRecord 자동 조회 후 룰 적용."""
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if not pet:
        return {"error": "pet not found"}

    age_years = _calculate_age_years(pet.birth_date)

    records = (
        db.query(MedicalRecord)
        .filter(MedicalRecord.pet_id == pet_id)
        .order_by(MedicalRecord.visit_date.desc())
        .limit(record_limit)
        .all()
    )
    record_text = _build_record_text(records)

    result = collect_diseases(
        species=pet.species,
        breed=pet.breed,
        age_years=age_years,
        record_text=record_text,
    )

    return {
        "pet": {
            "id": pet.id,
            "name": pet.name,
            "species": pet.species,
            "breed": pet.breed,
            "birth_date": pet.birth_date.isoformat() if pet.birth_date else None,
            "age_years": age_years,
        },
        "record_count_used": len(records),
        "prediction": result,
    }


def predict_manual(
    species: str | None,
    breed: str | None,
    age_years: float | None,
    record_text: str = "",
) -> dict:
    """펫 정보를 직접 입력해서 예측 (펫 미등록 상태에서 빠른 시험용)."""
    result = collect_diseases(
        species=species,
        breed=breed,
        age_years=age_years,
        record_text=record_text or "",
    )
    return {
        "input": {
            "species": species,
            "breed": breed,
            "age_years": age_years,
            "record_text_length": len(record_text or ""),
        },
        "prediction": result,
    }
