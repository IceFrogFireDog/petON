from pydantic import BaseModel


class NotificationCreateRequest(BaseModel):
    user_id: int
    title: str
    content: str
    type: str


class NotificationResponse(BaseModel):
    id: int
    user_id: int
    title: str
    content: str
    type: str
    is_read: str

    class Config:
        from_attributes = True