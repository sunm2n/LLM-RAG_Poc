# Developer Recommendation System - 구현 및 테스트 가이드

## 📋 목차

1. [프로젝트 개요](#프로젝트-개요)
2. [구현된 기능](#구현된-기능)
3. [시스템 아키텍처](#시스템-아키텍처)
4. [파일 구조](#파일-구조)
5. [설치 및 설정](#설치-및-설정)
6. [데이터베이스 설정](#데이터베이스-설정)
7. [테스트 방법](#테스트-방법)
8. [API 사용 예제](#api-사용-예제)
9. [트러블슈팅](#트러블슈팅)
10. [성능 확인](#성능-확인)

---

## 프로젝트 개요

FastAPI 기반 개발자 추천 시스템으로, JSON 형식의 개발자 보고서를 PostgreSQL(pgvector)에 저장하고, OpenAI 임베딩과 하이브리드 검색을 통해 프로젝트 요구사항에 맞는 개발자를 추천합니다.

### 핵심 기술 스택

- **Backend**: FastAPI 0.115.6
- **Database**: PostgreSQL 15+ with pgvector extension
- **AI/ML**: OpenAI Embeddings API (text-embedding-3-small)
- **ORM**: SQLAlchemy 2.0
- **Migration**: Alembic

### 주요 특징

1. **하이브리드 검색**: SQL 필터링 + Vector 유사도 기반 2단계 검색
2. **시맨틱 매칭**: OpenAI 임베딩을 활용한 의미 기반 개발자 매칭
3. **고성능 벡터 검색**: pgvector의 HNSW 인덱스 활용
4. **자동 재시도**: OpenAI API 장애 시 tenacity를 이용한 자동 재시도

---

## 구현된 기능

### 1. Write Path (개발자 보고서 저장)

```
JSON 파일 → JSON 검증 → 시맨틱 텍스트 변환 → OpenAI 임베딩 생성 → PostgreSQL 저장
```

- `/api/v1/reports/ingest`: 폴더 내 모든 JSON 파일 일괄 저장
- 1인칭 평서문 형태로 변환하여 검색 최적화
- 배치 처리 시 실패한 파일 추적 및 리포트

### 2. Read Path (개발자 검색)

```
프로젝트 요구사항 → 검색 쿼리 생성 → 임베딩 생성 → 하이브리드 검색 → Top-K 반환
```

- `/api/v1/recommendations/search`: 프로젝트 요구사항으로 개발자 검색
- SQL 필터링: 필수 기술스택, 경험 기간 등 하드 조건
- Vector 랭킹: 코사인 유사도 기반 정렬
- 유사도 임계값 적용 (기본 0.7)

### 3. CRUD 기능

- `/api/v1/reports/{user_id}`: 특정 개발자 조회
- `/api/v1/reports/`: 전체 개발자 목록 (페이지네이션)
- `DELETE /api/v1/reports/{user_id}`: 개발자 삭제

---

## 시스템 아키텍처

### 데이터베이스 스키마

```sql
CREATE TABLE developer_reports (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100) UNIQUE NOT NULL,
    raw_data JSONB NOT NULL,
    embedding vector(1536) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 인덱스
CREATE INDEX idx_developer_reports_user_id ON developer_reports (user_id);
CREATE INDEX idx_developer_reports_raw_data ON developer_reports USING GIN (raw_data);
CREATE INDEX idx_developer_reports_embedding ON developer_reports USING hnsw (embedding vector_cosine_ops);
CREATE INDEX idx_tech_stack_languages ON developer_reports USING GIN ((raw_data->'tech_stack'->'languages'));
CREATE INDEX idx_tech_stack_frameworks ON developer_reports USING GIN ((raw_data->'tech_stack'->'frameworks'));
CREATE INDEX idx_tech_stack_databases ON developer_reports USING GIN ((raw_data->'tech_stack'->'databases'));
```

### 하이브리드 검색 전략

**2단계 검색 방식**:

1. **Stage 1 (SQL Filter)**: JSONB 연산자로 필수 조건 필터링
   - `?|` 연산자: 배열에 하나 이상 포함 (OR 조건)
   - 예: `raw_data->'tech_stack'->'languages' ?| ARRAY['Java 17', 'Python']`

2. **Stage 2 (Vector Rank)**: 코사인 유사도로 정렬
   - `<=>` 연산자: 코사인 거리 (0에 가까울수록 유사)
   - 유사도 점수: `1 - (embedding <=> query_embedding)`

---

## 파일 구조

```
/Users/sunmin/project/LLM-RAG_test/
├── main.py                                    # FastAPI 애플리케이션 엔트리포인트
├── requirements.txt                           # Python 의존성
├── .env.example                              # 환경 변수 템플릿
├── .gitignore                                # Git 제외 파일
├── alembic.ini                               # Alembic 설정
├── README.md                                 # 프로젝트 README
├── IMPLEMENTATION_GUIDE.md                   # 본 문서
│
├── app/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py                       # Pydantic Settings (환경 변수)
│   │   └── database.py                       # SQLAlchemy 엔진 및 세션
│   ├── models/
│   │   ├── __init__.py
│   │   ├── domain.py                         # DB 모델 (DeveloperReport)
│   │   └── schemas.py                        # API 요청/응답 스키마
│   ├── repositories/
│   │   ├── __init__.py
│   │   └── developer_repository.py           # DB 쿼리 로직 (하이브리드 검색)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── embedding_service.py              # OpenAI API 클라이언트
│   │   ├── prompt_builder.py                 # JSON → 시맨틱 텍스트 변환
│   │   ├── recommendation_service.py         # 추천 비즈니스 로직
│   │   └── developer_report_service.py       # CRUD 비즈니스 로직
│   └── routers/
│       ├── __init__.py
│       ├── reports.py                        # /api/v1/reports 엔드포인트
│       └── recommendations.py                # /api/v1/recommendations 엔드포인트
│
├── data/
│   └── developer_reports/                    # 샘플 JSON 파일
│       ├── user_001.json                     # 금융/결제 (Java/Spring)
│       ├── user_002.json                     # 교육 플랫폼 (Python/Django)
│       ├── user_003.json                     # IoT (Go/gRPC)
│       ├── user_004.json                     # 모바일 (Kotlin/Android)
│       └── user_005.json                     # 헬스케어 (Java/Spring)
│
└── migrations/
    ├── env.py                                # Alembic 환경 설정
    ├── script.py.mako                        # Migration 템플릿
    └── versions/
        └── 001_create_developer_reports.py   # 초기 마이그레이션
```

---

## 설치 및 설정

### Step 1: 사전 요구사항 확인

```bash
# Python 버전 확인 (3.10 이상 필요)
python --version

# PostgreSQL 버전 확인 (15 이상 권장)
psql --version
```

### Step 2: 프로젝트 클론 또는 이동

```bash
cd /Users/sunmin/project/LLM-RAG_test
```

### Step 3: Python 가상 환경 생성 (권장)

```bash
# 가상 환경 생성
python -m venv venv

# 가상 환경 활성화
# macOS/Linux:
source venv/bin/activate

# Windows:
# venv\Scripts\activate
```

### Step 4: 의존성 설치

```bash
pip install -r requirements.txt
```

**설치되는 주요 패키지**:
- fastapi==0.115.6
- uvicorn[standard]==0.34.0
- sqlalchemy==2.0.37
- psycopg2-binary==2.9.10
- pgvector==0.3.7
- openai==1.59.10
- alembic==1.14.1
- tenacity==9.0.0

### Step 5: 환경 변수 설정

```bash
# .env 파일 생성
cp .env.example .env

# .env 파일 편집
nano .env  # 또는 원하는 에디터 사용
```

**.env 파일 예시**:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/developer_recommendation
OPENAI_API_KEY=sk-your-actual-api-key-here
OPENAI_MODEL=text-embedding-3-small
OPENAI_EMBEDDING_DIMENSION=1536
DEFAULT_TOP_K=5
DEFAULT_SIMILARITY_THRESHOLD=0.7
APP_NAME=Developer Recommendation System
APP_VERSION=1.0.0
DEBUG=true
```

**중요**: `username`, `password`, `sk-your-actual-api-key-here`를 실제 값으로 변경하세요.

---

## 데이터베이스 설정

### Step 1: PostgreSQL 설치 (미설치 시)

**macOS (Homebrew)**:
```bash
brew install postgresql@15
brew services start postgresql@15
```

**Ubuntu/Debian**:
```bash
sudo apt update
sudo apt install postgresql-15 postgresql-contrib-15
sudo systemctl start postgresql
```

### Step 2: pgvector 확장 설치

**macOS (Homebrew)**:
```bash
brew install pgvector
```

**Ubuntu/Debian**:
```bash
sudo apt install postgresql-15-pgvector
```

**소스에서 빌드** (다른 OS):
```bash
git clone https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install
```

### Step 3: 데이터베이스 생성

```bash
# PostgreSQL 접속 (기본 사용자)
psql postgres

# 데이터베이스 생성
CREATE DATABASE developer_recommendation;

# 사용자 생성 및 권한 부여 (선택사항)
CREATE USER dev_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE developer_recommendation TO dev_user;

# 접속 종료
\q
```

### Step 4: pgvector 확장 활성화

```bash
# 생성한 데이터베이스에 접속
psql developer_recommendation

# pgvector 확장 활성화
CREATE EXTENSION IF NOT EXISTS vector;

# 확장 확인
\dx

# 접속 종료
\q
```

**예상 출력**:
```
                                     List of installed extensions
  Name   | Version |   Schema   |                         Description
---------+---------+------------+--------------------------------------------------------------
 plpgsql | 1.0     | pg_catalog | PL/pgSQL procedural language
 vector  | 0.5.0   | public     | vector data type and ivfflat and hnsw access methods
```

### Step 5: Alembic 마이그레이션 실행

```bash
# 현재 마이그레이션 상태 확인
alembic current

# 마이그레이션 실행 (테이블 생성)
alembic upgrade head
```

**예상 출력**:
```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> 001, Create developer_reports table with pgvector
```

### Step 6: 데이터베이스 테이블 확인

```bash
psql developer_recommendation

# 테이블 목록 확인
\dt

# developer_reports 테이블 구조 확인
\d developer_reports

# 인덱스 확인
\di

# 접속 종료
\q
```

**예상 출력 (테이블 구조)**:
```
                                            Table "public.developer_reports"
   Column    |           Type           | Collation | Nullable |                      Default
-------------+--------------------------+-----------+----------+----------------------------------------------------
 id          | integer                  |           | not null | nextval('developer_reports_id_seq'::regclass)
 user_id     | character varying(100)   |           | not null |
 raw_data    | jsonb                    |           | not null |
 embedding   | vector(1536)             |           | not null |
 created_at  | timestamp with time zone |           | not null | CURRENT_TIMESTAMP
 updated_at  | timestamp with time zone |           | not null | CURRENT_TIMESTAMP
```

---

## 테스트 방법

### 테스트 1: 서버 시작 확인

```bash
# FastAPI 서버 시작
uvicorn main:app --reload
```

**예상 출력**:
```
INFO:     Will watch for changes in these directories: ['/Users/sunmin/project/LLM-RAG_test']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Starting Developer Recommendation System v1.0.0
INFO:     Debug mode: True
INFO:     Application startup complete.
```

**브라우저에서 확인**:
- API 문서: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 테스트 2: Health Check

**새 터미널에서 실행**:

```bash
curl http://localhost:8000/health
```

**예상 응답**:
```json
{
  "status": "healthy",
  "app_name": "Developer Recommendation System",
  "version": "1.0.0",
  "timestamp": "2026-01-25T10:30:00.123456"
}
```

**상태 코드**: `200 OK`

### 테스트 3: 샘플 데이터 수집 (Ingest)

```bash
curl -X POST "http://localhost:8000/api/v1/reports/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "folder_path": "/Users/sunmin/project/LLM-RAG_test/data/developer_reports"
  }'
```

**예상 응답**:
```json
{
  "success": true,
  "ingested_count": 5,
  "failed_count": 0,
  "errors": []
}
```

**상태 코드**: `200 OK`

**서버 로그 확인**:
```
INFO:app.services.developer_report_service:Generated semantic text for user_001: 저는 투명지 프로젝트에서...
INFO:app.services.developer_report_service:Creating new report for user_001
INFO:app.services.developer_report_service:Successfully ingested user_001.json
...
```

**데이터베이스 확인**:
```bash
psql developer_recommendation -c "SELECT user_id, created_at FROM developer_reports;"
```

**예상 출력**:
```
 user_id  |          created_at
----------+-------------------------------
 user_001 | 2026-01-25 10:35:12.123456+00
 user_002 | 2026-01-25 10:35:15.789012+00
 user_003 | 2026-01-25 10:35:18.345678+00
 user_004 | 2026-01-25 10:35:20.901234+00
 user_005 | 2026-01-25 10:35:23.456789+00
(5 rows)
```

### 테스트 4: 개발자 검색 - 금융/백엔드 프로젝트

```bash
curl -X POST "http://localhost:8000/api/v1/recommendations/search" \
  -H "Content-Type: application/json" \
  -d '{
    "project_description": "금융 결제 시스템을 개발합니다. 외부 API 연동 경험이 필요하며, 보안이 중요한 프로젝트입니다.",
    "required_languages": ["Java 17"],
    "required_frameworks": ["Spring Boot 3.2"],
    "required_databases": ["PostgreSQL"],
    "min_duration_months": 3,
    "top_k": 5,
    "similarity_threshold": 0.7
  }' | jq '.'
```

**예상 응답**:
```json
{
  "total_results": 2,
  "results": [
    {
      "user_id": "user_001",
      "similarity_score": 0.89,
      "raw_data": {
        "project_info": {
          "name": "투명지",
          "summary": "동아리 재정 관리 시스템...",
          "role": "Backend Developer",
          "duration_months": 3
        },
        "tech_stack": {
          "languages": ["Java 17"],
          "frameworks": ["Spring Boot 3.2", "Spring Security", "Spring Data JPA"],
          "databases": ["PostgreSQL", "Redis"]
        },
        ...
      },
      "matched_skills": [
        "Language: Java 17",
        "Framework: Spring Boot 3.2",
        "Database: PostgreSQL"
      ]
    },
    {
      "user_id": "user_005",
      "similarity_score": 0.85,
      "raw_data": {
        "project_info": {
          "name": "MediConnect",
          ...
        },
        ...
      },
      "matched_skills": [
        "Language: Java 17",
        "Framework: Spring Boot 3.2",
        "Database: PostgreSQL"
      ]
    }
  ],
  "query_info": {
    "query_text": "금융 결제 시스템을 개발합니다. 외부 API 연동 경험이 필요하며, 보안이 중요한 프로젝트입니다. Java 17 개발 경험이 필요합니다. Spring Boot 3.2 프레임워크 경험이 필요합니다. PostgreSQL 데이터베이스 경험이 필요합니다. 최소 3개월 이상의 프로젝트 경험이 필요합니다.",
    "required_languages": ["Java 17"],
    "required_frameworks": ["Spring Boot 3.2"],
    "required_databases": ["PostgreSQL"],
    "min_duration_months": 3,
    "top_k": 5,
    "similarity_threshold": 0.7
  }
}
```

**검증 포인트**:
- ✅ `user_001` (투명지 - 금융 API 경험) 포함
- ✅ `user_005` (MediConnect - 보안 중시) 포함
- ✅ `similarity_score`가 0.7 이상
- ✅ `matched_skills`에 모든 필수 조건 포함

### 테스트 5: 개발자 검색 - IoT/데이터 처리 프로젝트

```bash
curl -X POST "http://localhost:8000/api/v1/recommendations/search" \
  -H "Content-Type: application/json" \
  -d '{
    "project_description": "IoT 센서 데이터를 실시간으로 수집하고 분석하는 시스템입니다. 대용량 시계열 데이터 처리 경험이 필요합니다.",
    "required_languages": ["Go"],
    "top_k": 3,
    "similarity_threshold": 0.6
  }' | jq '.results[] | {user_id, similarity_score}'
```

**예상 응답**:
```json
{
  "user_id": "user_003",
  "similarity_score": 0.92
}
```

**검증 포인트**:
- ✅ `user_003` (SmartFarm IoT) 최상위 랭킹
- ✅ Go 언어 사용자만 반환

### 테스트 6: 개발자 검색 - 필터 없는 시맨틱 검색

```bash
curl -X POST "http://localhost:8000/api/v1/recommendations/search" \
  -H "Content-Type: application/json" \
  -d '{
    "project_description": "추천 시스템과 자연어 처리 기술을 활용한 교육 플랫폼",
    "top_k": 3,
    "similarity_threshold": 0.5
  }' | jq '.results[] | {user_id, similarity_score, project_name: .raw_data.project_info.name}'
```

**예상 응답**:
```json
{
  "user_id": "user_002",
  "similarity_score": 0.88,
  "project_name": "클래스메이트"
}
{
  "user_id": "user_004",
  "similarity_score": 0.62,
  "project_name": "EcoTracker"
}
{
  "user_id": "user_001",
  "similarity_score": 0.55,
  "project_name": "투명지"
}
```

**검증 포인트**:
- ✅ `user_002` (NLP 및 추천 시스템 경험) 최상위
- ✅ 기술스택 필터 없이 시맨틱 유사도만으로 랭킹

### 테스트 7: 특정 개발자 조회

```bash
curl http://localhost:8000/api/v1/reports/user_001 | jq '.'
```

**예상 응답**:
```json
{
  "user_id": "user_001",
  "raw_data": {
    "project_info": {
      "name": "투명지",
      "summary": "동아리 재정 관리 시스템...",
      "role": "Backend Developer",
      "duration_months": 3
    },
    "tech_stack": { ... },
    "key_implementations": [ ... ],
    "ai_evaluation": { ... }
  },
  "created_at": "2026-01-25T10:35:12.123456+00:00",
  "updated_at": "2026-01-25T10:35:12.123456+00:00"
}
```

### 테스트 8: 전체 개발자 목록 조회

```bash
curl "http://localhost:8000/api/v1/reports/?limit=10&offset=0" | jq '.total_count, .reports[].user_id'
```

**예상 응답**:
```
5
"user_001"
"user_002"
"user_003"
"user_004"
"user_005"
```

### 테스트 9: 유사도 임계값 조정 테스트

**높은 임계값 (0.9) - 엄격한 매칭**:
```bash
curl -X POST "http://localhost:8000/api/v1/recommendations/search" \
  -H "Content-Type: application/json" \
  -d '{
    "project_description": "Spring Boot로 RESTful API 개발",
    "similarity_threshold": 0.9,
    "top_k": 10
  }' | jq '.total_results'
```

**낮은 임계값 (0.3) - 느슨한 매칭**:
```bash
curl -X POST "http://localhost:8000/api/v1/recommendations/search" \
  -H "Content-Type: application/json" \
  -d '{
    "project_description": "웹 개발 프로젝트",
    "similarity_threshold": 0.3,
    "top_k": 10
  }' | jq '.total_results'
```

**검증 포인트**:
- ✅ 높은 임계값: 결과 수 적음 (매우 유사한 개발자만)
- ✅ 낮은 임계값: 결과 수 많음 (폭넓은 매칭)

### 테스트 10: 에러 핸들링 테스트

**존재하지 않는 개발자 조회**:
```bash
curl http://localhost:8000/api/v1/reports/user_999
```

**예상 응답** (404):
```json
{
  "detail": "Developer report not found for user_id: user_999"
}
```

**잘못된 폴더 경로**:
```bash
curl -X POST "http://localhost:8000/api/v1/reports/ingest" \
  -H "Content-Type: application/json" \
  -d '{"folder_path": "/nonexistent/path"}'
```

**예상 응답** (200, but with error info):
```json
{
  "success": false,
  "ingested_count": 0,
  "failed_count": 0,
  "errors": ["Folder not found: /nonexistent/path"]
}
```

---

## API 사용 예제

### 시나리오 1: 금융 결제 시스템 백엔드 개발자 찾기

**요구사항**:
- Java 17 및 Spring Boot 3.2 필수
- PostgreSQL 경험 필요
- 외부 API 연동 경험 우대

**API 호출**:
```bash
curl -X POST "http://localhost:8000/api/v1/recommendations/search" \
  -H "Content-Type: application/json" \
  -d '{
    "project_description": "금융 결제 시스템 백엔드 개발. 토스페이먼츠 등 외부 결제 API 연동 경험이 필요합니다. 트랜잭션 처리와 데이터 무결성이 중요합니다.",
    "required_languages": ["Java 17"],
    "required_frameworks": ["Spring Boot 3.2"],
    "required_databases": ["PostgreSQL"],
    "min_duration_months": 3,
    "top_k": 3
  }' | jq '.'
```

**기대 결과**:
- `user_001` (투명지 - 토스뱅크 API 연동)
- `user_005` (MediConnect - 보안 및 트랜잭션 처리)

### 시나리오 2: 교육 플랫폼 풀스택 개발자 찾기

**요구사항**:
- Python 또는 Django 경험
- 추천 시스템 또는 데이터 분석 경험 우대

**API 호출**:
```bash
curl -X POST "http://localhost:8000/api/v1/recommendations/search" \
  -H "Content-Type: application/json" \
  -d '{
    "project_description": "온라인 교육 플랫폼 개발. 학생들에게 맞춤형 강의를 추천하는 기능이 필요합니다. 학습 데이터 분석 경험이 중요합니다.",
    "required_languages": ["Python 3.11"],
    "required_frameworks": ["Django 4.2"],
    "top_k": 3
  }' | jq '.'
```

**기대 결과**:
- `user_002` (클래스메이트 - 추천 시스템 및 NLP)

### 시나리오 3: IoT 플랫폼 백엔드 개발자 찾기

**요구사항**:
- Go 또는 고성능 언어 경험
- 실시간 데이터 처리 경험

**API 호출**:
```bash
curl -X POST "http://localhost:8000/api/v1/recommendations/search" \
  -H "Content-Type: application/json" \
  -d '{
    "project_description": "스마트시티 IoT 플랫폼. 수천 개의 센서에서 실시간으로 데이터를 수집하고 처리해야 합니다. gRPC 및 마이크로서비스 경험이 필요합니다.",
    "required_languages": ["Go"],
    "top_k": 3
  }' | jq '.'
```

**기대 결과**:
- `user_003` (SmartFarm IoT - Go, gRPC, 시계열 데이터)

---

## 트러블슈팅

### 문제 1: pgvector extension not found

**증상**:
```
sqlalchemy.exc.ProgrammingError: (psycopg2.errors.UndefinedFile) could not open extension control file
```

**해결**:
```bash
# pgvector 설치 확인
# macOS
brew install pgvector

# Ubuntu
sudo apt install postgresql-15-pgvector

# PostgreSQL에서 확장 활성화
psql developer_recommendation -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### 문제 2: OpenAI API Key 오류

**증상**:
```
openai.error.AuthenticationError: Incorrect API key provided
```

**해결**:
1. `.env` 파일에서 `OPENAI_API_KEY` 확인
2. OpenAI 대시보드에서 API 키 재생성: https://platform.openai.com/api-keys
3. 서버 재시작: `Ctrl+C` 후 `uvicorn main:app --reload`

### 문제 3: 데이터베이스 연결 실패

**증상**:
```
sqlalchemy.exc.OperationalError: (psycopg2.OperationalError) could not connect to server
```

**해결**:
```bash
# PostgreSQL 실행 확인
pg_isready

# PostgreSQL 시작
# macOS
brew services start postgresql@15

# Ubuntu
sudo systemctl start postgresql

# .env의 DATABASE_URL 확인
cat .env | grep DATABASE_URL
```

### 문제 4: 검색 결과가 없음

**증상**:
```json
{
  "total_results": 0,
  "results": []
}
```

**원인 및 해결**:

1. **데이터가 수집되지 않음**:
```bash
# 데이터 확인
psql developer_recommendation -c "SELECT COUNT(*) FROM developer_reports;"
# 0이면 ingest API 다시 호출
```

2. **similarity_threshold가 너무 높음**:
```bash
# 임계값 낮춰서 재시도
curl -X POST "..." -d '{"similarity_threshold": 0.3, ...}'
```

3. **필수 조건이 너무 엄격함**:
```bash
# 필수 조건 완화 (일부 제거)
curl -X POST "..." -d '{"required_languages": [], ...}'
```

### 문제 5: 임베딩 생성 속도 느림

**증상**:
5개 파일 수집에 10초 이상 소요

**원인**:
OpenAI API를 개별 호출 (각 파일당 1회)

**해결** (향후 개선):
`embedding_service.py`의 `generate_embeddings_batch()` 활용

### 문제 6: Alembic migration 실패

**증상**:
```
alembic.util.exc.CommandError: Target database is not up to date.
```

**해결**:
```bash
# 현재 상태 확인
alembic current

# 마이그레이션 히스토리 확인
alembic history

# 특정 버전으로 다운그레이드 후 재시도
alembic downgrade base
alembic upgrade head
```

### 문제 7: CORS 오류 (프론트엔드 연동 시)

**증상**:
브라우저 콘솔에 CORS 오류

**해결**:
`main.py`에서 CORS 설정 수정:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # 프론트엔드 URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 성능 확인

### 1. OpenAI API 응답 시간 확인

서버 로그에서 확인:
```
INFO:app.services.embedding_service:Generated embedding in 423ms
```

**목표**: < 500ms per request

### 2. 벡터 검색 성능 확인

PostgreSQL에서 EXPLAIN ANALYZE 실행:

```sql
EXPLAIN ANALYZE
SELECT
    id,
    user_id,
    raw_data,
    1 - (embedding <=> '[0.1, 0.2, ...]'::vector) AS similarity_score
FROM developer_reports
WHERE 1 - (embedding <=> '[0.1, 0.2, ...]'::vector) >= 0.7
ORDER BY embedding <=> '[0.1, 0.2, ...]'::vector
LIMIT 5;
```

**예상 출력**:
```
Index Scan using idx_developer_reports_embedding on developer_reports
  (cost=0.00..25.50 rows=5 width=XXX) (actual time=0.123..0.234 rows=5 loops=1)
  Index Cond: ((1 - (embedding <=> '...'::vector)) >= 0.7)
  Order By: (embedding <=> '...'::vector)
Planning Time: 0.234 ms
Execution Time: 0.456 ms
```

**검증 포인트**:
- ✅ "Index Scan using idx_developer_reports_embedding" 확인
- ✅ Execution Time < 100ms (5개 문서 기준)

### 3. End-to-End 응답 시간 측정

```bash
time curl -X POST "http://localhost:8000/api/v1/recommendations/search" \
  -H "Content-Type: application/json" \
  -d '{
    "project_description": "백엔드 개발자",
    "top_k": 5
  }' > /dev/null
```

**목표**:
- 5개 문서: < 1초
- 100개 문서: < 2초
- 1,000개 문서: < 3초

---

## 추가 확인사항

### API 문서 확인

브라우저에서 http://localhost:8000/docs 접속

**확인 항목**:
- ✅ `/api/v1/reports/ingest` 엔드포인트
- ✅ `/api/v1/recommendations/search` 엔드포인트
- ✅ `/api/v1/reports/{user_id}` 엔드포인트
- ✅ 각 엔드포인트의 Request/Response 스키마
- ✅ "Try it out" 기능으로 직접 테스트 가능

### 로그 레벨 조정

**DEBUG 모드 활성화** (`.env`):
```env
DEBUG=true
```

**서버 재시작 후 상세 로그 확인**:
- SQL 쿼리 출력
- OpenAI API 요청/응답
- 임베딩 생성 시간

---

## 다음 단계

### 프로덕션 배포 준비

1. **환경 변수 보안**:
   - `.env` 파일을 Git에 커밋하지 않기
   - 프로덕션 환경에서는 시크릿 관리 도구 사용

2. **성능 최적화**:
   - Redis 캐싱 레이어 추가
   - 배치 임베딩 API 활용
   - 커넥션 풀 튜닝

3. **모니터링**:
   - Prometheus + Grafana
   - 로그 수집 (ELK Stack)
   - 에러 추적 (Sentry)

4. **확장성**:
   - Docker 컨테이너화
   - Kubernetes 배포
   - Auto-scaling 설정

### 기능 확장

1. **다중 프로젝트 지원**: 개발자당 여러 프로젝트 저장
2. **스킬 가중치**: 기술별 중요도 지정
3. **피드백 루프**: 사용자 평가 반영
4. **배치 검색**: 여러 포지션 동시 검색
5. **결과 내보내기**: CSV/PDF 다운로드

---

## 요약 체크리스트

설치 및 설정:
- [ ] Python 3.10+ 설치 확인
- [ ] PostgreSQL 15+ 설치 확인
- [ ] pgvector 확장 설치
- [ ] 가상 환경 생성 및 활성화
- [ ] 의존성 설치 (`pip install -r requirements.txt`)
- [ ] `.env` 파일 생성 및 설정
- [ ] 데이터베이스 생성
- [ ] pgvector 확장 활성화
- [ ] Alembic migration 실행

테스트:
- [ ] 서버 시작 확인
- [ ] Health check API 호출
- [ ] 샘플 데이터 수집 (5개 파일)
- [ ] 금융 프로젝트 검색 테스트
- [ ] IoT 프로젝트 검색 테스트
- [ ] 필터 없는 시맨틱 검색 테스트
- [ ] 특정 개발자 조회
- [ ] 전체 목록 조회
- [ ] 에러 핸들링 확인

성능 확인:
- [ ] OpenAI API 응답 시간 < 500ms
- [ ] 벡터 검색 시간 < 100ms (5개 문서)
- [ ] End-to-end 응답 시간 < 1초
- [ ] HNSW 인덱스 사용 확인 (EXPLAIN ANALYZE)

---

**구현 완료 날짜**: 2026-01-25

**문의 및 이슈**: 문제 발생 시 서버 로그와 에러 메시지를 함께 제공해주세요.
