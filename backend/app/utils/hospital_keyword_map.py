"""
병원 소개문/리뷰에서 진료 분야를 자동 추출하기 위한 키워드 사전.

증상 사전(symptom_specialty_map)과 별개. 병원 소개에는 진료과 명칭이
직접 등장하므로(예: "안과 진료를 합니다", "고양이 전문") 그 표현을 잡는다.
"""

from __future__ import annotations

from collections import defaultdict

from app.utils.symptom_specialty_map import SPECIALTIES


# 16개 진료 분야별 키워드 (병원 소개에 나오는 표현)
HOSPITAL_KEYWORDS: dict[str, list[str]] = {
    "일반진료": ["일반진료", "내과", "건강검진", "정기검진"],
    "예방접종": ["예방접종", "백신", "구충", "예방의학", "건강검진"],
    "응급야간진료": ["24시", "응급", "야간", "365일", "야간진료", "24시간"],
    "영상진단": ["영상진단", "엑스레이", "x-ray", "초음파", "ct", "mri", "방사선", "내시경"],
    "수술": ["수술", "외과", "마취", "절제", "정형외과", "슬개골", "탈구"],
    "치아구강": ["치과", "스케일링", "치석", "발치", "구강", "치아", "치주"],
    "안구진료": ["안과", "백내장", "녹내장", "각막", "안검", "결막", "시력"],
    "피부털관리": ["피부과", "피부", "알러지", "알레르기", "탈모", "아토피", "곰팡이"],
    "심장진료": ["심장", "심장학", "심장병", "심초음파", "판막", "심부전"],
    "종양혹": ["종양", "암", "악성종양", "양성종양", "방사선종양", "항암"],
    "신경뇌": ["신경과", "신경학", "신경", "뇌", "디스크", "추간판", "발작", "전정"],
    "행동교정": ["행동교정", "행동의학", "분리불안", "공격성", "훈련", "행동치료"],
    "재활물리치료": ["재활", "물리치료", "수중운동", "레이저치료", "재활의학"],
    "한방진료": ["한방", "한약", "침", "한의", "동양의학"],
    "고양이전문": [
        "고양이전문", "고양이병원", "캣클리닉", "묘전문", "isfm",
        "cat friendly", "cat-friendly", "고양이친화", "고양이 친화",
    ],
    "특수동물": [
        "특수동물", "토끼", "햄스터", "기니피그", "페럿", "고슴도치",
        "앵무새", "조류", "파충류", "양서류", "거북", "이구아나",
    ],
}


def extract_specialties(text: str) -> tuple[list[str], dict[str, list[str]]]:
    """
    소개문 텍스트에서 매칭되는 진료 분야 목록과
    분야별 히트된 키워드를 반환.

    Returns:
        (specialty_codes, hit_keywords_by_specialty)
    """
    if not text:
        return [], {}

    lowered = text.lower()
    matched: dict[str, list[str]] = defaultdict(list)
    scores: dict[str, int] = defaultdict(int)

    for spec, keywords in HOSPITAL_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in lowered:
                matched[spec].append(kw)
                scores[spec] += 1

    # 매칭 개수 desc로 정렬
    sorted_specs = sorted(scores.keys(), key=lambda s: scores[s], reverse=True)
    # SPECIALTIES에 있는 코드만 (안전망)
    sorted_specs = [s for s in sorted_specs if s in SPECIALTIES]
    return sorted_specs, dict(matched)
