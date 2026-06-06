from sqlalchemy.orm import Session

from app.models.pet import Pet


def create_pet(db: Session, pet: Pet):
    db.add(pet)
    db.commit()
    db.refresh(pet)
    return pet


def get_pets_by_owner_id(db: Session, owner_id: int):
    return db.query(Pet).filter(Pet.owner_id == owner_id).all()


def get_pet_by_id(db: Session, pet_id: int):
    return db.query(Pet).filter(Pet.id == pet_id).first()


def update_pet(db: Session, pet: Pet, update_data: dict):
    for key, value in update_data.items():
        setattr(pet, key, value)

    db.commit()
    db.refresh(pet)
    return pet


def delete_pet(db: Session, pet: Pet):
    db.delete(pet)
    db.commit()