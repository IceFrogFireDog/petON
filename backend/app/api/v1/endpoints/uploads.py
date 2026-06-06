"""파일 업로드 라우트 (펫 사진 / 처방전 파일 / 검사 리포트 파일)."""

from __future__ import annotations

import os

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.config import settings
from app.utils.file_handler import ensure_directory, generate_unique_filename


router = APIRouter()


_ALLOWED_IMAGE = {"image/jpeg", "image/jpg", "image/png", "image/webp", "image/bmp"}
_ALLOWED_DOC = _ALLOWED_IMAGE | {"application/pdf"}
_MAX_BYTES = 10 * 1024 * 1024  # 10MB


def _save(file: UploadFile, contents: bytes, subdir: str) -> dict:
    target_dir = os.path.join(settings.upload_dir, subdir)
    ensure_directory(target_dir)
    filename = generate_unique_filename(file.filename or "upload")
    full_path = os.path.join(target_dir, filename)

    with open(full_path, "wb") as f:
        f.write(contents)

    # 클라이언트가 그대로 URL로 접근 가능하도록 /uploads/... 경로 반환
    relative = os.path.relpath(full_path, settings.upload_dir).replace("\\", "/")
    return {
        "file_path": f"/uploads/{relative}",
        "filename": filename,
        "size": len(contents),
    }


async def _validate(file: UploadFile, allowed: set[str]) -> bytes:
    if file.content_type and file.content_type not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"지원하지 않는 파일 형식: {file.content_type} "
                   f"(허용: {', '.join(sorted(allowed))})",
        )
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="빈 파일입니다.")
    if len(contents) > _MAX_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"파일 크기 {len(contents) / 1024 / 1024:.1f}MB가 10MB를 초과합니다.",
        )
    return contents


@router.post("/pet-photo")
async def upload_pet_photo(file: UploadFile = File(...)):
    """펫 프로필 사진 업로드. 응답의 file_path를 Pet.photo_path에 저장하면 됨."""
    contents = await _validate(file, _ALLOWED_IMAGE)
    return _save(file, contents, "pets")


@router.post("/prescription-file")
async def upload_prescription_file(file: UploadFile = File(...)):
    """처방전 PDF/이미지 업로드."""
    contents = await _validate(file, _ALLOWED_DOC)
    return _save(file, contents, "prescriptions")


@router.post("/exam-report-file")
async def upload_exam_report_file(file: UploadFile = File(...)):
    """검사 결과 리포트 PDF/이미지 업로드."""
    contents = await _validate(file, _ALLOWED_DOC)
    return _save(file, contents, "exam_reports")
