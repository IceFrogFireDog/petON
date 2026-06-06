"""증상 텍스트 기반 동물병원 추천 서비스."""

from __future__ import annotations

from urllib.parse import quote_plus

from sqlalchemy.orm import Session

from app.models.hospital import Hospital
from app.schemas.hospital import (
    HospitalRecommendation,
    RecommendationResponse,
)
from app.utils.symptom_specialty_map import (
    detect_keywords,
    map_text_to_specialties,
)


def _parse_specialty(specialty: str | None) -> list[str]:
    if not specialty:
        return []
    return [s.strip() for s in specialty.split(",") if s.strip()]


def _build_map_urls(hospital_name: str, address: str | None) -> tuple[str, str]:
    """병원명+주소를 외부 지도 검색 URL로 변환."""
    query_parts = [hospital_name]
    if address:
        query_parts.append(address)
    query = quote_plus(" ".join(query_parts))
    naver = f"https://map.naver.com/p/search/{query}"
    google = f"https://www.google.com/maps/search/?api=1&query={query}"
    return naver, google


def recommend_hospitals(
    db: Session,
    symptom_text: str,
    max_results: int = 10,
) -> RecommendationResponse:
    """증상 텍스트로 진료 분야를 추정하고, 일치하는 승인 병원을 정렬해 반환."""

    keywords = detect_keywords(symptom_text)
    specialty_scores = map_text_to_specialties(symptom_text)
    detected_specialties = sorted(
        specialty_scores.keys(), key=lambda s: specialty_scores[s], reverse=True
    )

    # 증상에서 진료 분야를 하나도 못 뽑은 경우 빈 결과
    if not specialty_scores:
        return RecommendationResponse(
            detected_specialties=[],
            extracted_keywords=keywords,
            recommendations=[],
        )

    hospitals = db.query(Hospital).filter(Hospital.status == "approved").all()

    recommendations: list[HospitalRecommendation] = []
    for h in hospitals:
        hospital_specs = _parse_specialty(h.specialty)

        matched: list[str] = []
        match_score = 0.0
        for spec in hospital_specs:
            if spec in specialty_scores:
                matched.append(spec)
                match_score += specialty_scores[spec]

        if match_score <= 0:
            continue

        naver_url, google_url = _build_map_urls(h.hospital_name, h.address)

        recommendations.append(
            HospitalRecommendation(
                id=h.id,
                hospital_name=h.hospital_name,
                address=h.address,
                phone=h.phone,
                specialty=h.specialty,
                matched_specialties=matched,
                match_score=round(match_score, 3),
                naver_map_url=naver_url,
                google_map_url=google_url,
            )
        )

    recommendations.sort(key=lambda r: -r.match_score)

    return RecommendationResponse(
        detected_specialties=detected_specialties,
        extracted_keywords=keywords,
        recommendations=recommendations[:max_results],
    )
