import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import Base, engine
from app.api.v1.api import api_router
from app.utils.file_handler import ensure_directory


app = FastAPI(
    title="Pet Medi Healthcare API",
    description="반려동물 의료 · 건강 관리 시스템 백엔드 API",
    version="1.0.0",
)

# DB 테이블 생성
Base.metadata.create_all(bind=engine)

# 업로드 폴더 보장 (펫 사진/처방전/검사 리포트)
ensure_directory(settings.upload_dir)
for sub in ("pets", "prescriptions", "exam_reports"):
    ensure_directory(os.path.join(settings.upload_dir, sub))

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 개발 단계에서는 전체 허용
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 업로드된 파일 정적 서빙 (/uploads/pets/xxx.jpg 등)
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")

# API 라우터 등록
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "message": "Pet Medi Healthcare FastAPI Server Running",
        "docs_url": "/docs",
    }
