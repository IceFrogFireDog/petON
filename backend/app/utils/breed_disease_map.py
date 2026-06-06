"""
강아지/고양이 품종별 + 나이대별 호발 질환 사전.

수의학 일반 지식 기반의 룰. 모든 정보는 참고용이며 실제 진단은 수의사 진료로 갈음.
"""

from __future__ import annotations

from collections import defaultdict


# 나이대 코드
AGE_JUVENILE = "juvenile"   # ~1세
AGE_ADULT = "adult"         # 1~7세
AGE_SENIOR = "senior"       # 7세~

AGE_GROUP_LABELS = {
    AGE_JUVENILE: "어린 시기 (~1세)",
    AGE_ADULT: "성년기 (1~7세)",
    AGE_SENIOR: "노령기 (7세 이상)",
}


def classify_age(age_years: float | None) -> str | None:
    if age_years is None:
        return None
    if age_years < 1:
        return AGE_JUVENILE
    if age_years < 7:
        return AGE_ADULT
    return AGE_SENIOR


# 표준화된 종(species) 키
SPECIES_DOG = "dog"
SPECIES_CAT = "cat"


def normalize_species(species: str | None) -> str | None:
    if not species:
        return None
    s = species.strip().lower()
    if s in {"개", "강아지", "dog", "puppy"}:
        return SPECIES_DOG
    if s in {"고양이", "냥이", "cat", "kitten"}:
        return SPECIES_CAT
    return None


# 품종 키워드 -> 표준 코드. 검색은 lowercase 부분일치.
BREED_ALIASES: dict[str, list[str]] = {
    # 강아지
    "말티즈": ["말티즈", "maltese"],
    "푸들": ["푸들", "토이푸들", "poodle"],
    "포메라니안": ["포메", "포메라니안", "pomeranian"],
    "치와와": ["치와와", "chihuahua"],
    "시츄": ["시츄", "시추", "shih tzu", "shihtzu"],
    "닥스훈트": ["닥스훈트", "닥스", "소시지", "dachshund"],
    "비숑프리제": ["비숑", "bichon"],
    "요크셔테리어": ["요크셔", "요크", "yorkshire"],
    "웰시코기": ["웰시코기", "코기", "corgi"],
    "골든리트리버": ["골든리트리버", "골든", "golden"],
    "래브라도리트리버": ["래브라도", "라브라도", "labrador"],
    "비글": ["비글", "beagle"],
    "보더콜리": ["보더콜리", "border collie"],
    "진돗개": ["진돗개", "진도", "진도견", "jindo"],
    "프렌치불독": ["프렌치불독", "프렌치", "french bulldog"],
    "퍼그": ["퍼그", "pug"],
    "도베르만": ["도베르만", "doberman"],
    "허스키": ["허스키", "husky"],
    "사모예드": ["사모예드", "samoyed"],
    "말라뮤트": ["말라뮤트", "malamute"],
    # 고양이
    "페르시안": ["페르시안", "persian"],
    "스코티시폴드": ["스코티시폴드", "스코티쉬폴드", "스코티시", "scottish fold"],
    "브리티시숏헤어": ["브리티시", "british shorthair"],
    "메인쿤": ["메인쿤", "maine coon"],
    "러시안블루": ["러시안블루", "russian blue"],
    "샴": ["샴", "siamese"],
    "랙돌": ["랙돌", "랙도르", "ragdoll"],
    "노르웨이숲": ["노르웨이숲", "norwegian forest"],
    "아메리칸숏헤어": ["아메리칸숏", "아메숏", "american shorthair"],
    "터키시앙고라": ["앙고라", "터키시앙고라", "turkish angora"],
    "코리안숏헤어": ["코숏", "코리안숏헤어"],
    "벵갈": ["벵갈", "bengal"],
    "스핑크스": ["스핑크스", "sphynx"],
}


def detect_breed(breed_text: str | None) -> str | None:
    """입력 텍스트에서 표준 품종 키를 추출."""
    if not breed_text:
        return None
    lowered = breed_text.lower()
    for standard, aliases in BREED_ALIASES.items():
        for a in aliases:
            if a.lower() in lowered:
                return standard
    return None


# (품종, 나이대) -> 호발질환 리스트
# 나이대가 None이면 전 연령 공통
BREED_DISEASES: dict[tuple[str, str | None], list[str]] = {
    # ─── 강아지: 소형 ───
    ("말티즈", None): ["슬개골 탈구", "기관허탈", "심장판막질환(MVD)", "유루증(눈물자국)"],
    ("말티즈", AGE_SENIOR): ["승모판폐쇄부전증", "백내장"],
    ("푸들", None): ["슬개골 탈구", "진행성 망막위축(PRA)"],
    ("푸들", AGE_SENIOR): ["쿠싱증후군", "백내장"],
    ("포메라니안", None): ["슬개골 탈구", "기관허탈", "탈모증(Alopecia X)"],
    ("치와와", None): ["슬개골 탈구", "수두증", "기관허탈", "심장병"],
    ("시츄", None): ["안구돌출", "체리아이", "각막궤양", "피부 알레르기"],
    ("시츄", AGE_SENIOR): ["신장병", "녹내장"],
    ("닥스훈트", None): ["추간판탈출증(IVDD/디스크)", "비만", "켐포넨트(귀 감염)"],
    ("닥스훈트", AGE_SENIOR): ["당뇨", "쿠싱증후군"],
    ("비숑프리제", None): ["슬개골 탈구", "백내장", "방광결석", "유루증"],
    ("요크셔테리어", None): ["기관허탈", "슬개골 탈구", "문맥혈관기형(PSS)"],
    ("프렌치불독", None): ["단두종증후군(BAS)", "피부주름염증", "추간판질환"],
    ("퍼그", None): ["단두종증후군", "각막궤양", "안구돌출", "비만"],

    # ─── 강아지: 중대형 ───
    ("웰시코기", None): ["추간판질환(IVDD)", "퇴행성척수증(DM)", "고관절 이형성"],
    ("골든리트리버", None): ["고관절 이형성", "주관절 이형성", "아토피"],
    ("골든리트리버", AGE_SENIOR): ["림프종", "혈관육종", "비장종양"],
    ("래브라도리트리버", None): ["고관절 이형성", "비만", "외이도염", "주관절 이형성"],
    ("래브라도리트리버", AGE_SENIOR): ["관절염", "당뇨", "갑상선기능저하"],
    ("비글", None): ["외이도염", "간질(특발성 발작)", "비만", "추간판질환"],
    ("보더콜리", None): ["고관절 이형성", "콜리아이증후군", "간질"],
    ("진돗개", None): ["피부 알레르기", "갑상선기능저하"],
    ("도베르만", None): ["확장성심근병증(DCM)", "갑상선기능저하", "윌리암씨병"],
    ("허스키", None): ["청동안과질환(포도막피부염)", "고관절 이형성"],
    ("사모예드", None): ["당뇨", "고관절 이형성", "사모예드 신장병"],
    ("말라뮤트", None): ["고관절 이형성", "갑상선기능저하"],

    # ─── 고양이 ───
    ("페르시안", None): ["다낭성신장병(PKD)", "안구돌출/유루증", "코납작 호흡곤란"],
    ("페르시안", AGE_SENIOR): ["만성신부전(CKD)", "비후성 심근증(HCM)"],
    ("스코티시폴드", None): ["골연골이형성증(관절 통증)", "비후성 심근증(HCM)"],
    ("브리티시숏헤어", None): ["비후성 심근증(HCM)", "다낭성신장병"],
    ("메인쿤", None): ["비후성 심근증(HCM)", "척수성근위축(SMA)", "고관절 이형성"],
    ("러시안블루", None): ["요로결석", "비만"],
    ("샴", None): ["천식", "치주염", "사시"],
    ("랙돌", None): ["비후성 심근증(HCM)", "요로결석"],
    ("노르웨이숲", None): ["글리코겐축적병(GSD-IV)", "비후성 심근증"],
    ("아메리칸숏헤어", None): ["비후성 심근증", "치주염"],
    ("벵갈", None): ["피루베이트키나아제 결핍(PK-Def)", "비후성 심근증"],
    ("스핑크스", None): ["비후성 심근증", "피부 트러블(피지 과다)"],
    ("코리안숏헤어", None): ["하부요로질환(FLUTD)", "치주염"],
}


# 종 공통 + 나이대 공통 질환
SPECIES_AGE_DISEASES: dict[tuple[str, str], list[str]] = {
    (SPECIES_DOG, AGE_JUVENILE): [
        "파보바이러스 장염", "디스템퍼(홍역)", "켄넬코프(전염성 기관지염)",
        "내부기생충(회충/구충)", "외이도염",
    ],
    (SPECIES_DOG, AGE_ADULT): [
        "치주염", "외이도염", "피부 알레르기", "비만",
    ],
    (SPECIES_DOG, AGE_SENIOR): [
        "관절염", "백내장", "심장판막질환", "만성신장병",
        "쿠싱증후군", "갑상선기능저하", "유선종양(미중성화 암컷)", "치주염 악화",
    ],
    (SPECIES_CAT, AGE_JUVENILE): [
        "고양이 허피스/칼리시 바이러스 감기", "범백혈구감소증",
        "외부기생충(귀진드기)", "곰팡이성 피부염(링웜)",
    ],
    (SPECIES_CAT, AGE_ADULT): [
        "하부요로질환(FLUTD)", "비만", "치주염", "구내염",
    ],
    (SPECIES_CAT, AGE_SENIOR): [
        "만성신부전(CKD)", "갑상선기능항진증", "당뇨병",
        "비후성 심근증(HCM)", "구강 종양", "고혈압",
    ],
}


# 진료기록 키워드 -> 추가 의심 질환 (증상 사전과 별도로, 진단명 단서)
RECORD_KEYWORDS: list[tuple[list[str], list[str]]] = [
    (["슬개골", "탈구"], ["슬개골 탈구 진행도 재평가"]),
    (["디스크", "ivdd", "추간판"], ["추간판질환 재발/악화"]),
    (["심장", "잡음", "판막"], ["심장판막질환 진행 평가 필요"]),
    (["신장", "ckd", "bun", "크레아티닌"], ["만성신장병 진행 모니터링"]),
    (["당뇨", "혈당", "인슐린"], ["당뇨 합병증(백내장, 케토산증) 주의"]),
    (["발작", "경련", "간질"], ["특발성 간질 재발 가능성"]),
    (["치주", "치석", "발치"], ["치주염 재발, 정기 스케일링 권장"]),
    (["아토피", "알러지", "알레르기", "피부염"], ["만성 아토피 악화 가능"]),
    (["갑상선"], ["갑상선기능 이상(고양이 항진/강아지 저하) 추적"]),
    (["방광", "결석", "요로", "flutd"], ["하부요로질환 재발"]),
    (["종양", "암", "혹", "멍울"], ["원발/전이 종양 정기 추적"]),
    (["고관절", "관절염"], ["관절염 진행, 체중관리·재활 필요"]),
    (["외이", "귀", "이염"], ["만성 외이도염 재발"]),
]


def collect_diseases(
    species: str | None,
    breed: str | None,
    age_years: float | None,
    record_text: str = "",
) -> dict:
    """
    모든 룰을 합쳐 점수 가중 질환 후보를 반환한다.

    Returns:
        {
            "species_code": str | None,
            "breed_standard": str | None,
            "age_group": str | None,
            "age_group_label": str | None,
            "diseases": [{"name": str, "score": int, "reasons": [...]}],
            "advice": [...],
        }
    """
    species_code = normalize_species(species)
    breed_std = detect_breed(breed)
    age_group = classify_age(age_years)

    scores: dict[str, int] = defaultdict(int)
    reasons: dict[str, list[str]] = defaultdict(list)

    # 1) 품종 기반
    if breed_std:
        # 전 연령 공통
        for d in BREED_DISEASES.get((breed_std, None), []):
            scores[d] += 3
            reasons[d].append(f"{breed_std} 호발")
        # 나이대 매칭
        if age_group:
            for d in BREED_DISEASES.get((breed_std, age_group), []):
                scores[d] += 4
                reasons[d].append(f"{breed_std} {AGE_GROUP_LABELS[age_group]} 호발")

    # 2) 종 + 나이대 공통
    if species_code and age_group:
        for d in SPECIES_AGE_DISEASES.get((species_code, age_group), []):
            scores[d] += 2
            reasons[d].append(f"{AGE_GROUP_LABELS[age_group]} 일반 호발")

    # 3) 진료기록 키워드 매칭
    if record_text:
        lowered = record_text.lower()
        for kws, diseases in RECORD_KEYWORDS:
            if any(k.lower() in lowered for k in kws):
                for d in diseases:
                    scores[d] += 5
                    reasons[d].append(f"진료기록에 {', '.join(kws[:2])} 등 기록 있음")

    # 정렬
    ranked = sorted(scores.keys(), key=lambda d: scores[d], reverse=True)
    diseases = [
        {"name": d, "score": scores[d], "reasons": reasons[d]} for d in ranked
    ]

    advice: list[str] = []
    if age_group == AGE_SENIOR:
        advice.append("노령기에 진입했으니 연 2회 종합 건강검진을 권장합니다.")
    if species_code == SPECIES_DOG and age_group == AGE_JUVENILE:
        advice.append("예방접종(5종/광견병) 일정을 빠뜨리지 않도록 주의하세요.")
    if species_code == SPECIES_CAT and age_group == AGE_SENIOR:
        advice.append("매년 신장 수치(BUN/CREA)와 갑상선 검사를 권장합니다.")
    if not breed_std and breed:
        advice.append(f"품종 '{breed}'을 사전에서 매칭하지 못했습니다. 일반 룰만 적용됩니다.")
    if not age_group:
        advice.append("출생일을 등록하면 나이 기반 예측이 더 정확해집니다.")

    return {
        "species_code": species_code,
        "breed_standard": breed_std,
        "age_group": age_group,
        "age_group_label": AGE_GROUP_LABELS.get(age_group) if age_group else None,
        "diseases": diseases,
        "advice": advice,
    }
