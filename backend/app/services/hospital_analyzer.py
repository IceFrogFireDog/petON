"""
병원명+주소로 네이버 검색 API를 호출해 진료 분야를 자동 추출하는 서비스.

가입 직후 자동 트리거 + 관리자/병원 수동 재분석 두 곳에서 사용한다.
키가 미설정이면 조용히 패스해 가입 흐름에 영향을 주지 않는다.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.hospital import Hospital
from app.utils import naver_search
from app.utils.hospital_keyword_map import extract_specialties


def analyze_hospital(name: str, address: str | None) -> dict:
    """병원 자동 분석. dict로 결과 반환 (DB에는 저장하지 않음)."""
    if not naver_search.is_enabled():
        return {
            "enabled": False,
            "reason": "naver api key not configured",
            "specialties": [],
            "matched_keywords": {},
            "aggregated_text_length": 0,
        }

    text = naver_search.aggregate_text(name, address)
    specialties, matched = extract_specialties(text)
    return {
        "enabled": True,
        "specialties": specialties,
        "matched_keywords": matched,
        "aggregated_text_length": len(text),
    }


def analyze_and_save(db: Session, hospital: Hospital) -> dict:
    """분석 결과를 hospital.specialty 필드에 저장하고 결과 dict 반환."""
    result = analyze_hospital(hospital.hospital_name, hospital.address)

    if not result["enabled"]:
        return result

    new_specs = result["specialties"]
    if not new_specs:
        return result

    # 기존 specialty와 합치되, 중복 제거. 새로 발견된 것이 더 우선순위.
    existing = []
    if hospital.specialty:
        existing = [s.strip() for s in hospital.specialty.split(",") if s.strip()]

    merged: list[str] = []
    seen: set[str] = set()
    for s in new_specs + existing:
        if s not in seen:
            seen.add(s)
            merged.append(s)

    hospital.specialty = ",".join(merged)
    db.commit()
    db.refresh(hospital)

    result["saved_specialty"] = hospital.specialty
    return result


def analyze_and_save_by_id(db: Session, hospital_id: int) -> dict:
    hospital = db.query(Hospital).filter(Hospital.id == hospital_id).first()
    if not hospital:
        return {"error": "hospital not found"}
    return analyze_and_save(db, hospital)
