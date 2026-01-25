# Developer Recommendation System

FastAPI 기반 개발자 추천 시스템. JSON 형식의 개발자 보고서를 PostgreSQL(pgvector)에 저장하고, OpenAI 임베딩과 하이브리드 검색을 통해 프로젝트 요구사항에 맞는 개발자를 추천합니다.

## Features

- **하이브리드 검색**: SQL 필터링 + Vector 유사도 기반 검색
- **시맨틱 임베딩**: OpenAI API를 활용한 의미 기반 매칭
- **pgvector 활용**: PostgreSQL의 벡터 확장을 사용한 고성능 검색
- **RESTful API**: FastAPI 기반의 직관적인 API

## Architecture

### Write Path (개발자 보고서 저장)
1. JSON 파일 읽기
2. JSON → 1인칭 평서문 변환
3. OpenAI API로 임베딩 생성
4. PostgreSQL에 저장

### Read Path (프로젝트 추천)
1. 프로젝트 요구사항 수신
2. 검색 쿼리 텍스트 생성
3. OpenAI API로 임베딩 생성
4. 하이브리드 검색 실행
5. Top-K 개발자 반환

## Setup

### 1. Prerequisites

- Python 3.10+
- PostgreSQL 15+ with pgvector extension
- OpenAI API key

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Database Setup

```bash
# PostgreSQL에 데이터베이스 생성
createdb developer_recommendation

# pgvector 확장 설치 (PostgreSQL 설치 후)
# macOS: brew install pgvector
# Ubuntu: sudo apt install postgresql-15-pgvector
```

### 4. Environment Configuration

```bash
# .env 파일 생성
cp .env.example .env

# .env 파일 편집 (DATABASE_URL, OPENAI_API_KEY 설정)
```

### 5. Run Migrations

```bash
# Alembic migration 실행
alembic upgrade head
```

### 6. Start Server

```bash
# Development server
uvicorn main:app --reload

# Production server
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Endpoints

### Health Check
```bash
curl http://localhost:8000/health
```

### 1. Ingest Developer Reports
```bash
curl -X POST "http://localhost:8000/api/v1/reports/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "folder_path": "/Users/sunmin/project/LLM-RAG_test/data/developer_reports"
  }'
```

### 2. Search Developers
```bash
curl -X POST "http://localhost:8000/api/v1/recommendations/search" \
  -H "Content-Type: application/json" \
  -d '{
    "project_description": "금융 결제 시스템을 개발합니다. 외부 API 연동 경험이 필요합니다.",
    "required_languages": ["Java 17"],
    "required_frameworks": ["Spring Boot 3.2"],
    "required_databases": ["PostgreSQL"],
    "min_duration_months": 3,
    "top_k": 5
  }'
```

### 3. Get Developer Report
```bash
curl http://localhost:8000/api/v1/reports/user_001
```

### 4. List All Reports
```bash
curl "http://localhost:8000/api/v1/reports/?limit=10&offset=0"
```

## Project Structure

```
.
├── main.py                          # FastAPI application
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment template
├── alembic.ini                      # Alembic configuration
│
├── app/
│   ├── config/
│   │   ├── settings.py             # Pydantic settings
│   │   └── database.py             # SQLAlchemy setup
│   ├── models/
│   │   ├── domain.py               # Database models
│   │   └── schemas.py              # API schemas
│   ├── repositories/
│   │   └── developer_repository.py # Database queries
│   ├── services/
│   │   ├── embedding_service.py    # OpenAI client
│   │   ├── prompt_builder.py       # Text generation
│   │   ├── recommendation_service.py
│   │   └── developer_report_service.py
│   └── routers/
│       ├── reports.py              # Report endpoints
│       └── recommendations.py      # Search endpoints
│
├── data/
│   └── developer_reports/          # Sample JSON files
│
└── migrations/
    └── versions/
        └── 001_create_developer_reports.py
```

## Sample Data

5개의 샘플 개발자 보고서가 `data/developer_reports/` 디렉토리에 포함되어 있습니다:

- **user_001**: 금융/결제 시스템 (Java/Spring Boot)
- **user_002**: 교육 플랫폼 (Python/Django, 추천 시스템)
- **user_003**: IoT 시스템 (Go, 실시간 데이터 처리)
- **user_004**: 모바일 앱 (Kotlin/Android)
- **user_005**: 헬스케어 플랫폼 (Java/Spring Boot, 보안)

## Configuration

`.env` 파일에서 다음 설정을 조정할 수 있습니다:

- `DEFAULT_TOP_K`: 기본 검색 결과 개수 (기본값: 5)
- `DEFAULT_SIMILARITY_THRESHOLD`: 최소 유사도 점수 (기본값: 0.7)
- `OPENAI_MODEL`: OpenAI 임베딩 모델 (기본값: text-embedding-3-small)

## Testing

### End-to-End Test

```bash
# 1. 서버 시작
uvicorn main:app --reload

# 2. Health check
curl http://localhost:8000/health

# 3. 데이터 수집
curl -X POST "http://localhost:8000/api/v1/reports/ingest" \
  -H "Content-Type: application/json" \
  -d '{}'

# 4. 검색 테스트
curl -X POST "http://localhost:8000/api/v1/recommendations/search" \
  -H "Content-Type: application/json" \
  -d '{
    "project_description": "금융 결제 시스템 개발",
    "required_languages": ["Java 17"],
    "top_k": 5
  }'
```

## Performance

| Metric | Target |
|--------|--------|
| OpenAI Embedding API | < 500ms |
| Vector Search (1K docs) | < 50ms |
| Hybrid Search (1K docs) | < 150ms |
| End-to-end Search | < 1s |

## Troubleshooting

### pgvector extension not found
```sql
-- PostgreSQL에서 실행
CREATE EXTENSION IF NOT EXISTS vector;
```

### OpenAI API rate limit
tenacity 라이브러리를 사용하여 자동 재시도가 구현되어 있습니다.

### 검색 결과 없음
- `similarity_threshold` 값을 낮춰보세요 (예: 0.5)
- 필수 조건 필터를 완화해보세요

## Next Steps

- [ ] 캐싱 레이어 추가 (Redis)
- [ ] 배치 임베딩 최적화
- [ ] API 인증/권한 구현
- [ ] 모니터링 및 로깅 강화
- [ ] Docker 배포 설정

## License

MIT
