# 펫 메디 헬스케어 (Pet Medi Healthcare)

건국대 컴퓨터공학부 2026년 1학기 졸업프로젝트1 과목의 결과물임

반려동물 의료·건강 관리 통합 플랫폼. 보호자와 동물병원을 위한 진료 기록 관리,
필기 인식 기반 증상 입력, 증상 기반 병원 추천, AI 질병 예측 기능을 제공합니다.

## 주요 기능

- 보호자/병원 회원가입 및 관리자 승인 시스템
- 반려동물 등록 · 진료기록 · 예방접종 · 처방전 · 건강기록 관리
- **EasyOCR 기반 필기 증상 인식** — 손글씨 메모를 텍스트로 자동 변환
- **증상 기반 동물병원 추천** — 16개 진료 분야 매칭 + 네이버/구글 지도 검색 링크
- **네이버 검색 API 자동 병원 분석** — 가입 시 병원 리뷰/소개를 분석해 진료 분야 자동 추출
- **AI 질병 예측 (룰 기반)** — 강아지 22품종 + 고양이 13품종 × 자견/성견/노령 호발질환 사전

## 기술 스택

- **Backend**: FastAPI, SQLAlchemy, PyMySQL, EasyOCR, PyJWT
- **Frontend**: 정적 HTML/CSS/JavaScript (단일 페이지 단위)
- **Database**: MySQL 8.x

## 디렉토리 구조

```
졸프/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/     # API 라우터
│   │   ├── core/                 # 설정·DB·보안
│   │   ├── models/               # SQLAlchemy 모델
│   │   ├── repositories/         # DB 접근 계층
│   │   ├── schemas/              # Pydantic 스키마
│   │   ├── services/             # 비즈니스 로직
│   │   └── utils/                # 헬퍼, 룰 사전
│   ├── seed_hospitals.py         # 동물병원 시드 데이터
│   ├── requirements.txt
│   └── .env.example              # 환경변수 템플릿
└── frontend/                     # 정적 페이지
```

## 셋업

### 1) MySQL 준비

```sql
CREATE DATABASE petcare DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2) 백엔드

```powershell
cd backend
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# .env 만들기
copy .env.example .env
# .env 열어서 DB 비밀번호, NAVER 키 입력

# 동물병원 시드 데이터 (선택)
python seed_hospitals.py

# 실행
uvicorn app.main:app --reload --port 8001
```

브라우저: http://localhost:8001/docs (Swagger UI)

### 3) 프론트엔드

```powershell
cd frontend
python -m http.server 5500
```

브라우저: http://localhost:5500/index.html

### 4) 네이버 검색 API 키 발급 (병원 자동 분석용, 선택)

1. https://developers.naver.com/apps/#/list 접속
2. 애플리케이션 등록 → 사용 API: **검색**만 체크
3. WEB 환경 / 사용 URL `http://localhost:8001`
4. 발급된 Client ID / Secret을 `.env`에 입력

키 없어도 회원가입은 정상 동작합니다 (자동 분석만 비활성화).

## API 문서

서버 실행 후 http://localhost:8001/docs 에서 모든 엔드포인트 확인 가능.

핵심 엔드포인트:
- `POST /api/v1/ocr/recognize` — 필기 이미지 OCR
- `POST /api/v1/recommendations/hospitals` — 증상 기반 병원 추천
- `POST /api/v1/hospitals/preview-analyze` — 병원 자동 분석 미리보기
- `GET /api/v1/disease-prediction/pet/{pet_id}` — 등록된 펫 질병 예측
- `POST /api/v1/disease-prediction/manual` — 직접 입력 질병 예측
