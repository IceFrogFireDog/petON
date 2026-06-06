from sqlalchemy import Column, Integer, String, Text, ForeignKey, Date, DateTime
from sqlalchemy.sql import func

from app.core.database import Base


class ExamReport(Base):
    """검사 결과 리포트. 진료 외 정밀 검사(혈액·영상 등)의 보고서 파일을 보관."""
    __tablename__ = "exam_reports"

    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id"), nullable=False)
    hospital_id = Column(Integer, ForeignKey("hospitals.id"), nullable=True)
    exam_date = Column(Date, nullable=False)
    title = Column(String(150), nullable=False)
    summary = Column(Text, nullable=True)
    file_path = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
