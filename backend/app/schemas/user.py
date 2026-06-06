from pydantic import BaseModel, EmailStr


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    username: str
    phone: str | None = None
    role: str

    class Config:
        from_attributes = True