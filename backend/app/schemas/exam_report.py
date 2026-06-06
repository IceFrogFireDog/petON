from datetime import date
from pydantic import BaseModel


class ExamReportCreateRequest(BaseModel):
    pet_id: int
    hospital_id: int | None = None
    exam_date: date
    title: str
    summary: str | None = None
    file_path: str | None = None


class ExamReportResponse(BaseModel):
    id: int
    pet_id: int
    hospital_id: int | None = None
    exam_date: date
    title: str
    summary: str | None = None
    file_path: str | None = None

    class Config:
        from_attributes = True
