"""
실제 동물병원 데이터를 hospitals 테이블에 시드한다.

사용법:
    cd backend
    python seed_hospitals.py

- 이미 동일한 business_number가 있으면 건너뜀 (중복 방지)
- specialty / latitude / longitude 컬럼이 없으면 자동으로 ALTER 추가
- 모든 행 status="approved"로 들어가서 추천 페이지에서 바로 검색됨

주의: 진료 분야와 일부 주소/전화번호는 웹 공개 정보 기준이며 정확도는
완벽하지 않을 수 있다. 데모 목적의 시드 데이터.
"""

from __future__ import annotations

import sys
from sqlalchemy import text

from app.core.database import SessionLocal, engine, Base
from app.models.hospital import Hospital  # noqa: F401 (테이블 메타 등록용)


# (병원명, 주소, 전화, 진료분야)
# 진료분야는 동물병원 표준 16분류 중에서 콤마 구분으로 사용:
#   일반진료, 예방접종, 응급야간진료, 영상진단, 수술, 치아구강, 안구진료,
#   피부털관리, 심장진료, 종양혹, 신경뇌, 행동교정, 재활물리치료, 한방진료,
#   고양이전문, 특수동물
HOSPITALS_RAW = [
    # 24시 / 응급 / 종합
    ("SNC동물메디컬센터", "서울 강남구 역삼동", "02-000-0001",
     "응급야간진료,수술,치아구강,고양이전문,심장진료,일반진료"),
    ("24시 더케어 동물의료센터", "서울 강남구", "02-000-0002",
     "응급야간진료,고양이전문,심장진료,영상진단,일반진료"),
    ("24시 수동물메디컬센터", "서울 강남구", "02-000-0003",
     "응급야간진료,수술,일반진료"),
    ("24시 스탠다드동물의료센터", "서울 송파구", "02-000-0004",
     "응급야간진료,수술,치아구강,고양이전문,종양혹,일반진료"),
    ("샤인동물메디컬센터", "수도권 (서울·경기)", "02-000-0005",
     "영상진단,수술,종양혹,신경뇌,일반진료"),
    ("VIP동물의료센터", "서울", "02-000-0006",
     "응급야간진료,수술,치아구강,안구진료,심장진료,영상진단,일반진료"),
    ("동물의료센터24인치", "서울", "02-000-0007",
     "응급야간진료,일반진료,수술"),

    # 고양이 전문
    ("N동물의료센터 노원점 (N고양이병원)", "서울 노원구 노원로 408",
     "02-919-0075", "고양이전문,일반진료,예방접종"),
    ("N동물의료센터 강북점 (N고양이병원)", "서울 성북구 삼양로4길 3",
     "02-984-0075", "고양이전문,일반진료,예방접종"),
    ("아이본동물병원", "서울 광진구 자양로 65 1층",
     "02-455-5975", "고양이전문,일반진료"),
    ("SD동물의료센터 고양이센터", "서울 중구 왕십리로 407 상가 2층",
     "02-2039-0303", "고양이전문,수술,일반진료"),
    ("서울탑동물병원", "서울 양천구 신월로 326",
     "02-2601-8875", "고양이전문,일반진료"),
    ("백산동물병원", "서울 강남구 역삼동", "02-000-0008",
     "고양이전문,일반진료"),
    ("루시드동물메디컬센터 강북점", "서울 강북구 월계로 3 (미아동)",
     "02-941-7900", "고양이전문,일반진료"),
    ("루시드동물메디컬센터 동대문점", "서울 동대문구 전농로 57-1",
     "02-6217-0202", "고양이전문,일반진료"),

    # 특수동물 (토끼/햄스터/조류/파충류)
    ("에코특수동물병원", "서울", "02-000-0009",
     "특수동물,일반진료,수술"),
    ("24시 월드펫동물메디컬센터", "서울 양천구 신월동", "02-000-0010",
     "특수동물,응급야간진료,일반진료"),
    ("아크리스 동물의료센터", "서울 강남구 봉은사로104길 10 동화빌딩 3층",
     "02-583-7582", "특수동물,일반진료,수술"),
    ("에코동물병원", "서울 송파구 가락동", "02-000-0011",
     "특수동물,일반진료,수술"),
    ("서울종합동물병원", "서울 관악구", "02-888-8807",
     "특수동물,일반진료,응급야간진료"),
    ("우성동물의료센터", "서울 서초구", "02-546-9539",
     "특수동물,일반진료,수술"),
    ("한수24동물병원", "서울 은평구", "02-306-8575",
     "특수동물,응급야간진료,일반진료"),

    # 진료과 특화 (치과/안과/피부/재활)
    ("헬릭스동물메디컬센터", "서울 서초구", "02-000-0012",
     "안구진료,치아구강,영상진단,종양혹,수술,일반진료"),
    ("치료멍멍동물병원", "서울 강남구 신사동", "02-000-0013",
     "수술,안구진료,치아구강,피부털관리,일반진료"),
    ("이을동물병원", "서울", "02-000-0014",
     "피부털관리,재활물리치료,일반진료"),
    ("서울대학교 수의과대학 동물병원", "서울 관악구 관악로 1",
     "02-880-1267", "영상진단,수술,종양혹,신경뇌,심장진료,일반진료"),
]


def _generate_record(idx: int, name: str, address: str, phone: str, specialty: str) -> dict:
    """공통 더미 필드(사업자번호/이메일/아이디/비번)를 채워 dict로 반환."""
    return dict(
        hospital_name=name,
        business_number=f"100-{idx:02d}-{idx:05d}",
        manager_name="원장",
        email=f"seed{idx:03d}@petmedi.local",
        username=f"seed_hospital_{idx:03d}",
        password="seed_password_placeholder",
        address=address,
        phone=phone,
        status="approved",
        specialty=specialty,
    )


def ensure_columns(db) -> None:
    """기존 hospitals 테이블에 specialty 컬럼이 없으면 추가."""
    has_specialty = db.execute(
        text(
            """
            SELECT COUNT(*) FROM information_schema.columns
            WHERE table_schema = DATABASE()
              AND table_name = 'hospitals'
              AND column_name = 'specialty'
            """
        )
    ).scalar()
    if not has_specialty:
        print("[seed] 'specialty' 컬럼이 없어서 추가합니다.")
        db.execute(text("ALTER TABLE hospitals ADD COLUMN specialty VARCHAR(255) NULL"))
        db.commit()


def main() -> int:
    # 모델에 등록된 모든 테이블 보장
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        ensure_columns(db)

        records = [
            _generate_record(i + 1, *row) for i, row in enumerate(HOSPITALS_RAW)
        ]

        added = 0
        skipped = 0
        for rec in records:
            exists = (
                db.query(Hospital)
                .filter(Hospital.business_number == rec["business_number"])
                .first()
            )
            if exists:
                skipped += 1
                continue
            db.add(Hospital(**rec))
            added += 1

        db.commit()

        print(f"[seed] 완료: {added}개 추가, {skipped}개 중복 건너뜀.")
        total = db.query(Hospital).filter(Hospital.status == "approved").count()
        print(f"[seed] 현재 approved 상태인 병원 총 {total}개.")
        return 0
    except Exception as e:
        db.rollback()
        print(f"[seed] 실패: {e}", file=sys.stderr)
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
