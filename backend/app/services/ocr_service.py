"""EasyOCR을 사용한 한국어/영어 필기 인식 서비스 + 이미지 전처리."""

from __future__ import annotations

import io
import threading
import time
from typing import Optional

# EasyOCR은 import 시점 비용이 크므로 모듈 최상단에서 import하지 않고 lazy load 한다.
_reader_lock = threading.Lock()
_reader_instance: Optional[object] = None


def _get_reader():
    """EasyOCR Reader 싱글톤."""
    global _reader_instance
    if _reader_instance is None:
        with _reader_lock:
            if _reader_instance is None:
                import easyocr  # 지연 import
                # gpu=False: CPU 모드
                _reader_instance = easyocr.Reader(["ko", "en"], gpu=False)
    return _reader_instance


def is_reader_loaded() -> bool:
    return _reader_instance is not None


# ─────────────────────────────────────────────────────────────
# 이미지 전처리
# ─────────────────────────────────────────────────────────────

# 너무 큰 이미지는 추론이 느려서 긴 변 기준 최대치로 축소
MAX_LONGEST_SIDE = 2000
# 너무 작은 이미지는 손글씨 디테일 손실, 최소 보장 (1.2배 업스케일)
MIN_LONGEST_SIDE = 600


def _preprocess(image_bytes: bytes):
    """
    이미지 바이트 -> numpy RGB 배열 (전처리 적용).
    EXIF 회전 보정, 적정 크기 리사이즈, 대비 자동 보정.
    """
    import numpy as np
    from PIL import Image, ImageOps

    image = Image.open(io.BytesIO(image_bytes))
    # EXIF 회전 보정 (휴대폰 사진 세로/가로 자동)
    image = ImageOps.exif_transpose(image)
    image = image.convert("RGB")

    # 리사이즈
    w, h = image.size
    longest = max(w, h)
    if longest > MAX_LONGEST_SIDE:
        ratio = MAX_LONGEST_SIDE / longest
        image = image.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)
    elif longest < MIN_LONGEST_SIDE:
        ratio = MIN_LONGEST_SIDE / longest
        image = image.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)

    # 자동 대비 보정 (손글씨에 효과적)
    image = ImageOps.autocontrast(image, cutoff=2)

    return np.array(image), image.size


def recognize_image_bytes(image_bytes: bytes, debug: bool = False) -> dict:
    """
    이미지 바이트 배열 -> OCR 결과.

    Returns:
        {
            "text": "줄단위 합쳐진 텍스트",
            "lines": [{"text": str, "confidence": float}, ...],
            "debug": {  (debug=True인 경우)
                "preprocess_size": [w, h],
                "preprocess_ms": float,
                "ocr_ms": float,
                "reader_was_cached": bool,
            }
        }
    """
    t0 = time.time()
    np_image, size = _preprocess(image_bytes)
    t1 = time.time()

    reader_was_cached = is_reader_loaded()
    reader = _get_reader()
    t2 = time.time()

    # detail=1 -> (bbox, text, confidence)
    raw_results = reader.readtext(np_image, detail=1, paragraph=False)
    t3 = time.time()

    lines = []
    for item in raw_results:
        if len(item) < 3:
            continue
        _, text, conf = item[0], item[1], item[2]
        text = (text or "").strip()
        if not text:
            continue
        lines.append({"text": text, "confidence": float(conf)})

    full_text = "\n".join(line["text"] for line in lines)

    result = {"text": full_text, "lines": lines}
    if debug:
        result["debug"] = {
            "preprocess_size": list(size),
            "preprocess_ms": round((t1 - t0) * 1000, 1),
            "reader_load_ms": round((t2 - t1) * 1000, 1),
            "ocr_ms": round((t3 - t2) * 1000, 1),
            "reader_was_cached": reader_was_cached,
            "line_count": len(lines),
        }
    return result


def warmup() -> dict:
    """모델만 미리 로드. 첫 OCR 호출 지연을 사전 제거."""
    t0 = time.time()
    _get_reader()
    return {"loaded": True, "load_ms": round((time.time() - t0) * 1000, 1)}
