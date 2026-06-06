from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.repositories.medical_repository import (
    create_notification,
    get_notifications_by_user_id,
)


def create_user_notification(db: Session, data):
    notification = Notification(
        user_id=data.user_id,
        title=data.title,
        content=data.content,
        type=data.type,
        is_read="N",
    )
    return create_notification(db, notification)


def get_user_notifications(db: Session, user_id: int):
    return get_notifications_by_user_id(db, user_id)