from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.pet import Pet
from app.models.user import User
from app.schemas.pet import PetCreateRequest, PetUpdateRequest, PetResponse
from app.schemas.common import MessageResponse
from app.services.pet_service import (
    register_pet,
    get_owner_pets,
    modify_pet,
    remove_pet,
)

router = APIRouter()


@router.post("/", response_model=PetResponse)
def create_pet(data: PetCreateRequest, db: Session = Depends(get_db)):
    return register_pet(db, data)


@router.get("/owner/{owner_id}", response_model=list[PetResponse])
def get_pets(owner_id: int, db: Session = Depends(get_db)):
    return get_owner_pets(db, owner_id)


@router.get("/{pet_id}", response_model=PetResponse)
def get_pet_detail(pet_id: int, db: Session = Depends(get_db)):
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if not pet:
        raise HTTPException(status_code=404, detail="반려동물을 찾을 수 없습니다.")
    return pet


@router.get("/search/", response_model=list[dict])
def search_pets(q: str = Query(default="", description="반려동물 이름 또는 보호자 이름"),
                db: Session = Depends(get_db)):
    """병원이 환자를 검색. 펫 이름 또는 보호자 이름으로 부분 일치."""
    q = (q or "").strip()
    if not q:
        return []
    like = f"%{q}%"
    # 펫과 보호자 정보 조인
    rows = (
        db.query(Pet, User)
        .join(User, User.id == Pet.owner_id)
        .filter((Pet.name.like(like)) | (User.name.like(like)))
        .order_by(Pet.id.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": p.id,
            "name": p.name,
            "species": p.species,
            "breed": p.breed,
            "birth_date": p.birth_date.isoformat() if p.birth_date else None,
            "owner_id": p.owner_id,
            "owner_name": u.name,
            "owner_phone": u.phone,
        }
        for p, u in rows
    ]


@router.put("/{pet_id}", response_model=PetResponse)
def update_pet(pet_id: int, data: PetUpdateRequest, db: Session = Depends(get_db)):
    return modify_pet(db, pet_id, data)


@router.delete("/{pet_id}", response_model=MessageResponse)
def delete_pet(pet_id: int, db: Session = Depends(get_db)):
    return remove_pet(db, pet_id)