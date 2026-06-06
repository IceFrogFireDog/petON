from fastapi import APIRouter, File, HTTPException, Query, UploadFile

from app.services.ocr_service import (
    is_reader_loaded,
    recognize_image_bytes,
    warmup,
)


router = APIRouter()

ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/jpg",
    "image/png",
    "image/webp",
    "image/bmp",
}
MAX_BYTES = 10 * 1024 * 1024  # 10MB


@router.get("/status")
def ocr_status():
    """모델 로딩 상태 확인 (디버깅용)."""
    return {"reader_loaded": is_reader_loaded()}


@router.post("/warmup")
def ocr_warmup():
    """모델을 미리 로드해서 첫 요청 지연을 줄임."""
    return warmup()


@router.post("/recognize")
async def recognize_handwriting(
    file: UploadFile = File(...),
    debug: bool = Query(default=False, description="처리 시간/사이즈 등 디버그 정보 포함"),
):
    """업로드된 손글씨/인쇄 이미지에서 텍스트 추출."""
    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"지원하지 않는 이미지 형식: {file.content_type} "
                   f"(허용: {', '.join(sorted(ALLOWED_CONTENT_TYPES))})",
        )

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="빈 파일입니다.")
    if len(image_bytes) > MAX_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"이미지 크기 {len(image_bytes) / 1024 / 1024:.1f}MB가 10MB를 초과합니다.",
        )

    try:
        result = recognize_image_bytes(image_bytes, debug=debug)
    except OSError as e:
        # PIL 디코딩 실패
        raise HTTPException(status_code=400, detail=f"이미지 디코딩 실패: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR 처리 중 오류: {e}")

    return result
