from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.notification import Notification
from app.schemas.notification import NotificationCreateRequest, NotificationResponse
from app.services.notification_service import (
    create_user_notification,
    get_user_notifications,
)

router = APIRouter()


@router.post("/", response_model=NotificationResponse)
def create_notification(data: NotificationCreateRequest, db: Session = Depends(get_db)):
    return create_user_notification(db, data)


@router.get("/user/{user_id}", response_model=list[NotificationResponse])
def get_notifications(user_id: int, db: Session = Depends(get_db)):
    return get_user_notifications(db, user_id)


@router.get("/user/{user_id}/unread-count")
def get_unread_count(user_id: int, db: Session = Depends(get_db)):
    count = (
        db.query(Notification)
        .filter(Notification.user_id == user_id, Notification.is_read == "N")
        .count()
    )
    return {"unread": count}


@router.patch("/{notification_id}/read")
def mark_as_read(notification_id: int, db: Session = Depends(get_db)):
    n = db.query(Notification).filter(Notification.id == notification_id).first()
    if not n:
        raise HTTPException(status_code=404, detail="알림을 찾을 수 없습니다.")
    n.is_read = "Y"
    db.commit()
    db.refresh(n)
    return {"message": "읽음 처리되었습니다."}
