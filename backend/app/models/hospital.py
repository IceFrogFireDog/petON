from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class Hospital(Base):
    __tablename__ = "hospitals"

    id = Column(Integer, primary_key=True, index=True)
    hospital_name = Column(String(100), nullable=False)
    business_number = Column(String(50), unique=True, nullable=False)
    manager_name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    address = Column(String(255), nullable=True)
    phone = Column(String(30), nullable=True)
    status = Column(String(20), default="pending", nullable=False)
    # 진료 전문분야 (쉼표 구분: 예 "피부털관리,안구진료,고양이전문")
    specialty = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
