"""
시연용 데모 데이터 시드.

사용법:
    cd backend
    python seed_demo_data.py

추가되는 것:
- 보호자 계정 1개 (ID/PW: demo / demo1234)
- 반려동물 2마리 (말티즈 노령견, 페르시안 성묘)
- 각 펫에 대한 진료기록 / 예방접종 / 처방전 / 건강기록 / 알림 샘플

기존 같은 username/email이 있으면 건너뜀. 멱등.
"""

from __future__ import annotations

import sys
from datetime import date, timedelta

from sqlalchemy import inspect, text

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models.user import User
from app.models.pet import Pet
from app.models.hospital import Hospital  # noqa: F401
from app.models.medical_record import MedicalRecord
from app.models.vaccination import Vaccination
from app.models.prescription import Prescription
from app.models.health_log import HealthLog
from app.models.notification import Notification


def main() -> int:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # 1) 보호자 계정
        demo_user = db.query(User).filter(User.username == "demo").first()
        if not demo_user:
            demo_user = User(
                name="박데모",
                email="demo@petmedi.local",
                username="demo",
                password=hash_password("demo1234"),
                phone="010-1234-5678",
                role="user",
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)
            print(f"[seed] 보호자 생성: {demo_user.username} (ID={demo_user.id})")
        else:
            print(f"[seed] 보호자 이미 존재: {demo_user.username} (ID={demo_user.id})")

        # 시연용 hospital은 seed_hospitals.py의 첫 번째 병원 사용
        first_hospital = db.query(Hospital).filter(Hospital.status == "approved").first()
        if not first_hospital:
            print("[seed] 경고: approved 병원이 없습니다. seed_hospitals.py를 먼저 실행하세요.")
            return 1
        hid = first_hospital.id

        # 2) 펫 2마리
        today = date.today()
        pet_defs = [
            dict(
                owner_id=demo_user.id,
                name="초코",
                species="강아지",
                breed="말티즈",
                birth_date=date(today.year - 9, 3, 15),
                gender="중성화수",
                weight="3.8",
            ),
            dict(
                owner_id=demo_user.id,
                name="냥냥",
                species="고양이",
                breed="페르시안",
                birth_date=date(today.year - 6, 7, 1),
                gender="중성화암",
                weight="4.2",
            ),
        ]
        pet_ids = []
        for pd in pet_defs:
            existing = (
                db.query(Pet)
                .filter(Pet.owner_id == demo_user.id, Pet.name == pd["name"])
                .first()
            )
            if existing:
                pet_ids.append(existing.id)
                print(f"[seed] 펫 이미 존재: {existing.name} (ID={existing.id})")
                continue
            pet = Pet(**pd)
            db.add(pet)
            db.commit()
            db.refresh(pet)
            pet_ids.append(pet.id)
            print(f"[seed] 펫 생성: {pet.name} (ID={pet.id})")

        # 3) 첫 번째 펫(초코)에 진료/예방/처방/건강기록 샘플
        choco_id = pet_ids[0]
        nyang_id = pet_ids[1]

        # 진료기록 (이미 있으면 스킵)
        if db.query(MedicalRecord).filter(MedicalRecord.pet_id == choco_id).count() == 0:
            samples = [
                (today - timedelta(days=120), "슬개골 탈구 2기", "관절보조제 처방 및 체중관리 권고", "재진 권장"),
                (today - timedelta(days=40), "외이도염", "이도 세정 및 항생제", "재발 잦음"),
                (today - timedelta(days=10), "기침 증상", "심장 청진 시 잡음 의심, 심초음파 권고", None),
            ]
            for d, diag, treat, note in samples:
                db.add(MedicalRecord(
                    pet_id=choco_id, hospital_id=hid,
                    visit_date=d, diagnosis=diag, treatment=treat, note=note,
                ))
            print(f"[seed] 진료기록 3건 생성 (pet {choco_id})")

        # 예방접종
        if db.query(Vaccination).filter(Vaccination.pet_id == choco_id).count() == 0:
            db.add(Vaccination(
                pet_id=choco_id, hospital_id=hid,
                vaccine_name="종합백신(DHPPL) 5종",
                vaccination_date=today - timedelta(days=180),
                next_due_date=today + timedelta(days=185),
                note="연 1회 추가 접종",
            ))
            db.add(Vaccination(
                pet_id=choco_id, hospital_id=hid,
                vaccine_name="광견병",
                vaccination_date=today - timedelta(days=200),
                next_due_date=today + timedelta(days=165),
            ))
            print(f"[seed] 예방접종 2건 생성 (pet {choco_id})")

        # 처방전
        if db.query(Prescription).filter(Prescription.pet_id == choco_id).count() == 0:
            db.add(Prescription(
                pet_id=choco_id, hospital_id=hid,
                prescribed_date=today - timedelta(days=10),
                medicine_name="세파드록실",
                dosage="50mg",
                frequency="하루 2회",
                duration="7일",
                instruction="식후 복용. 끝까지 복용 권장.",
            ))
            print(f"[seed] 처방전 1건 생성 (pet {choco_id})")

        # 건강기록 (최근 14일)
        if db.query(HealthLog).filter(HealthLog.pet_id == choco_id).count() == 0:
            for i in range(14, 0, -1):
                d = today - timedelta(days=i)
                weight = round(3.7 + (i % 3) * 0.1, 1)
                db.add(HealthLog(
                    pet_id=choco_id,
                    log_date=d,
                    weight=f"{weight}kg",
                    walk_time=f"{20 + (i % 4) * 5}분",
                    food_amount=f"{90 + (i % 3) * 5}g",
                    memo=("기침 약간" if i in (3, 4) else None),
                ))
            print(f"[seed] 건강기록 14일치 생성 (pet {choco_id})")

        # 냥냥에도 짧은 기록 1건씩
        if db.query(MedicalRecord).filter(MedicalRecord.pet_id == nyang_id).count() == 0:
            db.add(MedicalRecord(
                pet_id=nyang_id, hospital_id=hid,
                visit_date=today - timedelta(days=30),
                diagnosis="만성신부전(CKD) 의심",
                treatment="신장 수치 검사 및 처방식 권고",
            ))
            print(f"[seed] 진료기록 1건 생성 (pet {nyang_id})")

        # 알림 3개
        if db.query(Notification).filter(Notification.user_id == demo_user.id).count() == 0:
            db.add(Notification(
                user_id=demo_user.id, title="예방접종 알림",
                content="초코의 종합백신 다음 일정이 6개월 뒤에 도래합니다.",
                type="vaccine",
            ))
            db.add(Notification(
                user_id=demo_user.id, title="재진 알림",
                content="초코의 기침 증상 관련 심초음파 재진을 권장합니다.",
                type="checkup",
            ))
            db.add(Notification(
                user_id=demo_user.id, title="복약 알림",
                content="세파드록실 복약 마지막 날입니다.",
                type="medicine",
            ))
            print("[seed] 알림 3건 생성")

        db.commit()

        # exam_reports 테이블도 보장
        if not inspect(engine).has_table("exam_reports"):
            db.execute(text(
                "CREATE TABLE exam_reports ("
                "id INT AUTO_INCREMENT PRIMARY KEY,"
                "pet_id INT NOT NULL,"
                "hospital_id INT,"
                "exam_date DATE NOT NULL,"
                "title VARCHAR(150) NOT NULL,"
                "summary TEXT,"
                "file_path VARCHAR(255),"
                "created_at DATETIME DEFAULT CURRENT_TIMESTAMP"
                ")"
            ))
            db.commit()

        print("\n" + "=" * 50)
        print("✓ 데모 시드 완료")
        print(f"  로그인: demo / demo1234")
        print(f"  펫 ID: {pet_ids}")
        print("=" * 50)
        return 0
    except Exception as e:
        db.rollback()
        print(f"[seed] 실패: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
