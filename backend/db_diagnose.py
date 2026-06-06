"""
DB 상태 자가진단 스크립트.

사용법:
    cd backend
    python db_diagnose.py

실제 DB의 테이블/컬럼이 현재 코드 모델과 일치하는지 확인하고,
누락된 컬럼이 있으면 자동으로 ALTER로 채워준다. 불필요한 컬럼은 그대로 둔다.
"""

from __future__ import annotations

import sys
from sqlalchemy import inspect, text

from app.core.database import SessionLocal, engine, Base
# 모델들을 import해서 Base.metadata에 등록
from app.models import hospital as _h  # noqa: F401
from app.models import user as _u  # noqa: F401
from app.models import pet as _p  # noqa: F401
from app.models import medical_record as _m  # noqa: F401
from app.models import vaccination as _v  # noqa: F401
from app.models import prescription as _pr  # noqa: F401
from app.models import health_log as _hl  # noqa: F401
from app.models import notification as _n  # noqa: F401


GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
RESET = "\033[0m"


def status(symbol: str, msg: str, color: str = "") -> None:
    print(f"  {color}{symbol}{RESET} {msg}")


def main() -> int:
    print("=" * 60)
    print("DB 자가진단 시작")
    print("=" * 60)

    # 1) 코드에 정의된 모든 테이블 자동 생성 (있으면 패스)
    print("\n[1] 누락 테이블 자동 생성")
    Base.metadata.create_all(bind=engine)
    status("✓", "Base.metadata.create_all() 완료", GREEN)

    insp = inspect(engine)
    actual_tables = set(insp.get_table_names())
    expected_tables = set(Base.metadata.tables.keys())

    missing_tables = expected_tables - actual_tables
    extra_tables = actual_tables - expected_tables

    print("\n[2] 테이블 비교")
    print(f"  코드에서 기대하는 테이블: {len(expected_tables)}개")
    print(f"  실제 DB의 테이블:         {len(actual_tables)}개")
    if missing_tables:
        for t in missing_tables:
            status("✗", f"누락 테이블: {t}", RED)
    if extra_tables:
        for t in extra_tables:
            status("!", f"코드에 없는 추가 테이블: {t} (그대로 둠)", YELLOW)
    if not missing_tables and not extra_tables:
        status("✓", "테이블 구조 일치", GREEN)

    print("\n[3] 컬럼 점검 (특히 hospitals)")
    db = SessionLocal()
    try:
        # 각 테이블별로 모델의 컬럼 vs 실제 DB 컬럼 비교
        for table_name, table_obj in Base.metadata.tables.items():
            if table_name not in actual_tables:
                continue
            actual_cols = {c["name"] for c in insp.get_columns(table_name)}
            expected_cols = {c.name for c in table_obj.columns}

            missing = expected_cols - actual_cols
            extras = actual_cols - expected_cols

            if not missing and not extras:
                status("✓", f"{table_name}: 컬럼 일치 ({len(actual_cols)}개)", GREEN)
                continue

            for c in missing:
                col_obj = table_obj.columns[c]
                ddl_type = col_obj.type.compile(dialect=engine.dialect)
                nullable = "NULL" if col_obj.nullable else "NOT NULL"
                sql = f"ALTER TABLE {table_name} ADD COLUMN {c} {ddl_type} {nullable}"
                status("⚠", f"{table_name}.{c} 누락 → 자동 ALTER 실행", YELLOW)
                try:
                    db.execute(text(sql))
                    db.commit()
                    status("  ✓", f"실행 완료: {sql}", GREEN)
                except Exception as e:
                    db.rollback()
                    status("  ✗", f"ALTER 실패: {e}", RED)

            for c in extras:
                status("!", f"{table_name}.{c} 코드에 없는 컬럼 (그대로 둠)", YELLOW)

        # 4) 데이터 통계
        print("\n[4] 데이터 통계")
        for table_name in sorted(actual_tables):
            count = db.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
            print(f"  {table_name}: {count}행")

        # 5) 병원 specialty 채워진 비율
        print("\n[5] hospitals 데이터 품질")
        approved = db.execute(
            text("SELECT COUNT(*) FROM hospitals WHERE status='approved'")
        ).scalar()
        with_spec = db.execute(
            text("SELECT COUNT(*) FROM hospitals WHERE specialty IS NOT NULL AND specialty != ''")
        ).scalar()
        print(f"  approved 상태:        {approved}개")
        print(f"  specialty 채워진 행:  {with_spec}개")
        if approved > 0 and with_spec == 0:
            status("⚠", "approved 병원은 있지만 specialty가 모두 비어있음 — 추천이 안 나옴",
                   YELLOW)

    finally:
        db.close()

    print("\n" + "=" * 60)
    print("진단 완료")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
