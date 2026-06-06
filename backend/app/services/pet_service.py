from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.pet import Pet
from app.repositories.pet_repository import (
    create_pet,
    get_pets_by_owner_id,
    get_pet_by_id,
    update_pet,
    delete_pet,
)


def register_pet(db: Session, data):
    pet = Pet(
        owner_id=data.owner_id,
        name=data.name,
        species=data.species,
        breed=data.breed,
        birth_date=data.birth_date,
        gender=data.gender,
        weight=data.weight,
        photo_path=data.photo_path,
    )
    return create_pet(db, pet)


def get_owner_pets(db: Session, owner_id: int):
    return get_pets_by_owner_id(db, owner_id)


def modify_pet(db: Session, pet_id: int, data):
    pet = get_pet_by_id(db, pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="반려동물을 찾을 수 없습니다.")

    update_data = data.model_dump(exclude_unset=True)
    return update_pet(db, pet, update_data)


def remove_pet(db: Session, pet_id: int):
    pet = get_pet_by_id(db, pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="반려동물을 찾을 수 없습니다.")

    delete_pet(db, pet)
    return {"message": "반려동물 정보가 삭제되었습니다."}