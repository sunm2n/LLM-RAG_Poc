# 벡터 검색 메커니즘 완벽 가이드

**Developer Recommendation System의 검색 원리를 쉽게 이해하기**

---

## 📚 목차

1. [기본 개념](#기본-개념)
2. [임베딩이란?](#임베딩이란)
3. [Write Path: 데이터 저장 과정](#write-path-데이터-저장-과정)
4. [Read Path: 검색 과정](#read-path-검색-과정)
5. [pgvector의 역할](#pgvector의-역할)
6. [하이브리드 검색 전략](#하이브리드-검색-전략)
7. [실제 예시로 이해하기](#실제-예시로-이해하기)
8. [왜 이 방식이 좋은가?](#왜-이-방식이-좋은가)

---

## 기본 개념

### 전통적인 검색 vs 벡터 검색

**전통적인 키워드 검색**:
```
사용자: "금융 결제 시스템"
컴퓨터: "금융", "결제", "시스템" 단어가 있는 문서 찾기
결과: 정확히 그 단어가 있는 문서만 반환
```

**문제점**:
- ❌ "토스뱅크 API"는 못 찾음 (단어가 다름)
- ❌ "재정 관리"는 못 찾음 (금융과 비슷한데 단어가 다름)
- ❌ "페이먼트 게이트웨이"는 못 찾음 (영어와 한글 차이)

**벡터 검색 (시맨틱 검색)**:
```
사용자: "금융 결제 시스템"
컴퓨터: 이 문장의 "의미"를 숫자로 변환
        → [0.52, -0.13, 0.78, ..., -0.42] (1536개 숫자)

        저장된 문서들도 같은 방식으로 숫자 변환
        → 숫자가 비슷한 것 = 의미가 비슷한 것

결과: 의미적으로 유사한 모든 문서 반환
```

**장점**:
- ✅ "토스뱅크 API" 찾음 (금융 관련이라는 의미가 비슷)
- ✅ "재정 관리" 찾음 (금융과 의미가 유사)
- ✅ "페이먼트 게이트웨이" 찾음 (결제 시스템과 의미 유사)

---

## 임베딩이란?

### 쉬운 비유: 단어를 좌표로 표현하기

**2차원 좌표계로 생각해보기**:

```
긍정적
  ↑
  |    행복(0.8, 0.9)
  |           기쁨(0.7, 0.8)
  |
--|---------------→ 강도
  |
  |    슬픔(-0.6, -0.8)
  |         우울(-0.7, -0.9)
  ↓
부정적
```

- "행복"과 "기쁨"은 좌표가 가까움 → 의미가 비슷
- "행복"과 "슬픔"은 좌표가 멈 → 의미가 다름

**실제 임베딩은 1536차원**:
```
"금융" → [0.52, -0.13, 0.78, ..., -0.42]  (1536개 숫자)
"재정" → [0.51, -0.14, 0.76, ..., -0.40]  (1536개 숫자, 금융과 비슷)
"음악" → [-0.23, 0.87, -0.45, ..., 0.62]  (1536개 숫자, 금융과 다름)
```

### 임베딩의 마법

**같은 의미의 다른 표현도 비슷한 벡터를 가짐**:

```
문장 A: "금융 결제 시스템을 개발합니다"
벡터 A: [0.05, -0.02, 0.03, 0.01, -0.04, ...]

문장 B: "토스뱅크 API와 연동하여 거래 내역을 조회합니다"
벡터 B: [0.04, -0.02, 0.03, 0.02, -0.03, ...]
       ↑ A와 비슷한 숫자들

문장 C: "고양이 사진을 수집합니다"
벡터 C: [-0.15, 0.32, -0.18, 0.45, 0.27, ...]
       ↑ A와 완전히 다른 숫자들
```

**중요**: 이 숫자 변환은 OpenAI 같은 회사가 수십억 개의 문장으로 학습한 AI 모델이 해줍니다.

---

## Write Path: 데이터 저장 과정

개발자 프로필을 데이터베이스에 저장하는 과정입니다.

### 전체 흐름

```
┌─────────────────┐
│ JSON 파일       │  user_001.json
│ (개발자 정보)   │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│ 1. JSON 파싱    │  Python으로 JSON 읽기
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│ 2. 텍스트 변환  │  Prompt Builder
│                 │  JSON → 자연스러운 문장
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│ 3. 임베딩 생성  │  OpenAI API 호출
│                 │  텍스트 → [1536개 숫자]
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│ 4. DB 저장      │  PostgreSQL + pgvector
│                 │  원본 JSON + 임베딩 벡터
└─────────────────┘
```

### Step 1: JSON 파일 읽기

**입력 파일** (`user_001.json`):
```json
{
  "project_info": {
    "name": "투명지",
    "role": "Backend Developer",
    "duration_months": 3
  },
  "tech_stack": {
    "languages": ["Java 17"],
    "frameworks": ["Spring Boot 3.2"]
  },
  "key_implementations": [
    {
      "title": "토스뱅크 API 자동 검증",
      "description": "토스뱅크 API와 연동하여 거래 내역을 자동으로 조회..."
    }
  ]
}
```

### Step 2: 자연스러운 문장으로 변환

**Prompt Builder가 변환** (`app/services/prompt_builder.py`):

```python
def build_developer_profile_text(report):
    """JSON을 1인칭 평서문으로 변환"""

    text = f"저는 {report.project_info.name} 프로젝트에서 "
    text += f"{report.project_info.role}로 "
    text += f"{report.project_info.duration_months}개월간 참여했습니다. "

    for impl in report.key_implementations:
        text += f"{impl.title}: {impl.description} "

    text += f"프로그래밍 언어로 {', '.join(report.tech_stack.languages)}를 "
    text += f"사용했습니다."

    return text
```

**변환 결과**:
```
저는 투명지 프로젝트에서 Backend Developer로 3개월간 참여했습니다.
토스뱅크 API 자동 검증: 토스뱅크 API와 연동하여 거래 내역을 자동으로 조회하고,
수기 입력된 지출 내역과 매칭하여 검증하는 로직을 구현했습니다.
프로그래밍 언어로 Java 17를 사용했습니다.
```

**왜 이렇게 변환하나?**
- ✅ JSON 구조보다 자연스러운 문장이 임베딩 품질이 더 좋음
- ✅ 1인칭 서술이 검색 시 매칭률이 높음
- ✅ 핵심 정보(구현 내용, 기술)를 강조

### Step 3: OpenAI API로 임베딩 생성

**API 호출** (`app/services/embedding_service.py`):

```python
def generate_embedding(text: str):
    """OpenAI API로 텍스트를 벡터로 변환"""

    response = openai.embeddings.create(
        input=text,
        model="text-embedding-3-small"  # OpenAI 임베딩 모델
    )

    embedding = response.data[0].embedding
    # 결과: [1536개의 실수]
    return embedding
```

**입력**:
```
"저는 투명지 프로젝트에서 Backend Developer로 3개월간 참여했습니다..."
```

**출력**:
```python
[
    -0.021065324544906616,
    -0.009449758566915989,
     0.020301591604948044,
    -0.01755443774163723,
     0.02988813817501068,
    ...  # 1536개 숫자
    -0.0065259188413619995
]
```

**이 숫자들의 의미**:
- 각 차원은 특정 "의미적 특성"을 나타냄
- 예: 1번 차원 = "기술적인 정도"
- 예: 50번 차원 = "금융 관련도"
- 예: 100번 차원 = "백엔드 관련도"
- (실제로는 사람이 해석 불가능, AI만 이해)

### Step 4: PostgreSQL에 저장

**데이터베이스 테이블** (`developer_reports`):

```sql
CREATE TABLE developer_reports (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100),
    raw_data JSONB,                    -- 원본 JSON
    embedding vector(1536),            -- 임베딩 벡터 (1536차원)
    created_at TIMESTAMP
);
```

**저장되는 데이터**:

| id | user_id | raw_data | embedding | created_at |
|----|---------|----------|-----------|------------|
| 1 | user_001 | {JSON 전체} | [-0.021, -0.009, 0.020, ...] | 2026-01-25 20:13:22 |

**중요**:
- `raw_data`: 원본 JSON을 그대로 저장 (나중에 보여주기 위해)
- `embedding`: 벡터만 저장 (검색에 사용)

---

## Read Path: 검색 과정

사용자가 "금융 결제 시스템 개발자"를 검색할 때 일어나는 일입니다.

### 전체 흐름

```
┌─────────────────────────┐
│ 사용자 검색 요청        │  "금융 결제 시스템 개발"
└────────┬────────────────┘
         │
         ↓
┌─────────────────────────┐
│ 1. 검색 쿼리 텍스트 생성│  Query Builder
│                         │  + 필수 조건 추가
└────────┬────────────────┘
         │
         ↓
┌─────────────────────────┐
│ 2. 쿼리 임베딩 생성     │  OpenAI API 호출
│                         │  쿼리 → [1536개 숫자]
└────────┬────────────────┘
         │
         ↓
┌─────────────────────────┐
│ 3. 하이브리드 검색      │  PostgreSQL + pgvector
│                         │
│  3-1. SQL 필터링        │  필수 조건 (Java 17)
│  3-2. 벡터 유사도 계산  │  코사인 거리
│  3-3. 정렬 및 Top-K     │  유사도 순으로 상위 5개
└────────┬────────────────┘
         │
         ↓
┌─────────────────────────┐
│ 4. 결과 반환            │  매칭된 개발자 목록
│                         │  + 유사도 점수
└─────────────────────────┘
```

### Step 1: 검색 쿼리 텍스트 생성

**사용자 입력**:
```json
{
  "project_description": "금융 결제 시스템 개발",
  "required_languages": ["Java 17"],
  "top_k": 5,
  "similarity_threshold": 0.3
}
```

**Query Builder가 텍스트 생성** (`app/services/prompt_builder.py`):

```python
def build_search_query_text(
    project_description,
    required_languages
):
    query = project_description

    if required_languages:
        query += f" {', '.join(required_languages)} 개발 경험이 필요합니다."

    return query
```

**생성된 쿼리 텍스트**:
```
"금융 결제 시스템 개발 Java 17 개발 경험이 필요합니다."
```

### Step 2: 쿼리를 벡터로 변환

**OpenAI API 호출** (저장할 때와 동일한 모델 사용):

```python
query_text = "금융 결제 시스템 개발 Java 17 개발 경험이 필요합니다."

query_embedding = openai.embeddings.create(
    input=query_text,
    model="text-embedding-3-small"
).data[0].embedding
```

**결과**:
```python
query_embedding = [
    -0.052485980093479156,
     0.029966657981276512,
     0.029612023383378983,
    ...  # 1536개 숫자
    -0.03741399571299553
]
```

### Step 3: 하이브리드 검색 실행

**PostgreSQL 쿼리** (`app/repositories/developer_repository.py`):

```sql
SELECT
    id,
    user_id,
    raw_data,
    created_at,
    updated_at,
    1 - (embedding <=> CAST(:query_embedding AS vector)) AS similarity_score
FROM developer_reports
WHERE
    -- 3-1. SQL 필터링 (하드 조건)
    raw_data->'tech_stack'->'languages' ?| ARRAY['Java 17']

    -- 3-2. 유사도 임계값 필터
    AND (1 - (embedding <=> CAST(:query_embedding AS vector))) >= 0.3

-- 3-3. 벡터 유사도로 정렬
ORDER BY embedding <=> CAST(:query_embedding AS vector)
LIMIT 5;
```

**쿼리 분해 설명**:

#### 3-1. SQL 필터링
```sql
raw_data->'tech_stack'->'languages' ?| ARRAY['Java 17']
```
- `?|` 연산자: "배열에 이 중 하나라도 포함되어 있는가?"
- Java 17이 없는 개발자는 **즉시 제외**
- Python, Go, Kotlin 개발자는 검색 대상에서 제외

#### 3-2. 벡터 유사도 계산
```sql
1 - (embedding <=> CAST(:query_embedding AS vector))
```
- `<=>` 연산자: **코사인 거리** (pgvector 전용)
- 코사인 거리: 0에 가까울수록 유사 (최소 0, 최대 2)
- `1 - 거리` = 유사도 점수 (0~1, 높을수록 유사)

**코사인 유사도 계산 원리**:

```
두 벡터 A, B가 있을 때:

A = [0.5, 0.3, 0.8]
B = [0.4, 0.2, 0.9]

코사인 유사도 = (A · B) / (|A| × |B|)

A · B = 0.5×0.4 + 0.3×0.2 + 0.8×0.9 = 0.2 + 0.06 + 0.72 = 0.98
|A| = √(0.5² + 0.3² + 0.8²) = 0.98
|B| = √(0.4² + 0.2² + 0.9²) = 0.99

코사인 유사도 = 0.98 / (0.98 × 0.99) = 1.01 ≈ 1.0 (매우 유사!)
```

**실제 1536차원에서**:
```
쿼리 벡터:     [-0.052, 0.029, 0.029, ..., -0.037]
user_001 벡터: [-0.021, -0.009, 0.020, ..., -0.006]
user_005 벡터: [-0.033, -0.015, 0.010, ..., -0.029]

유사도 계산:
쿼리 vs user_001 = 0.3510 (35.1% 유사)
쿼리 vs user_005 = 0.3521 (35.2% 유사)
```

#### 3-3. 정렬 및 제한
```sql
ORDER BY embedding <=> query_embedding  -- 거리 오름차순 (가까운 순)
LIMIT 5                                  -- 상위 5개만
```

### Step 4: 결과 반환

**SQL 쿼리 실행 결과**:

| user_id | similarity_score | raw_data |
|---------|------------------|----------|
| user_005 | 0.352 | {JSON} |
| user_001 | 0.351 | {JSON} |

**API 응답 형식으로 변환**:
```json
{
  "total_results": 2,
  "results": [
    {
      "user_id": "user_005",
      "similarity_score": 0.352,
      "raw_data": { /* 전체 JSON */ },
      "matched_skills": ["Language: Java 17"]
    },
    {
      "user_id": "user_001",
      "similarity_score": 0.351,
      "raw_data": { /* 전체 JSON */ },
      "matched_skills": ["Language: Java 17"]
    }
  ]
}
```

---

## pgvector의 역할

### pgvector란?

**PostgreSQL의 벡터 검색 확장 프로그램**

```
일반 PostgreSQL:
- 숫자 비교: 5 > 3 ✅
- 문자열 비교: "apple" = "apple" ✅
- 벡터 비교: ❌ 못함

PostgreSQL + pgvector:
- 벡터 저장: vector(1536) ✅
- 벡터 비교: embedding <=> query ✅
- 고속 검색: HNSW 인덱스 ✅
```

### pgvector가 제공하는 기능

#### 1. 벡터 데이터 타입
```sql
-- 1536차원 벡터 저장 가능
CREATE TABLE items (
    id SERIAL,
    embedding vector(1536)
);

INSERT INTO items (embedding)
VALUES ('[0.1, 0.2, 0.3, ...]');
```

#### 2. 벡터 거리 연산자

| 연산자 | 이름 | 설명 |
|--------|------|------|
| `<->` | 유클리드 거리 | 두 점 사이의 직선 거리 |
| `<=>` | 코사인 거리 | 두 벡터의 방향 차이 |
| `<#>` | 내적 | 벡터 곱셈 |

**우리는 `<=>`(코사인 거리) 사용**:
```sql
SELECT
    1 - (embedding <=> query) AS similarity
FROM developer_reports;
```

#### 3. HNSW 인덱스

**HNSW** (Hierarchical Navigable Small World):
- 벡터 검색을 빠르게 해주는 특수 인덱스
- 1000개 문서에서 검색 시간: ~50ms

**인덱스 없이**:
```
모든 개발자 벡터와 하나하나 비교
1,000명 × 1536차원 = 1,536,000번 계산
시간: ~500ms
```

**HNSW 인덱스 사용**:
```
그래프 구조로 빠르게 탐색
계산: ~50번만 비교
시간: ~50ms (10배 빠름!)
```

**인덱스 생성**:
```sql
CREATE INDEX idx_embedding
ON developer_reports
USING hnsw (embedding vector_cosine_ops);
```

**HNSW 작동 원리 (간단히)**:

```
레벨 3: [A]────────────────────[Z]  (대략적인 길찾기)
          │                     │
레벨 2: [A]──[F]──[M]──[S]────[Z]  (중간 정도 정밀도)
          │   │   │   │       │
레벨 1: [A][B][C][D]...[X][Y][Z]  (정밀 검색)
```

1. 쿼리가 들어오면 레벨 3에서 대략적으로 찾기
2. 레벨 2로 내려가서 더 정밀하게
3. 레벨 1에서 최종 정밀 검색
4. 모든 벡터를 비교하지 않아도 됨!

---

## 하이브리드 검색 전략

### 왜 "하이브리드"인가?

**단순 벡터 검색의 문제**:
```
쿼리: "금융 시스템 개발, Java 필수"

결과:
1. user_002 (Python 개발자, 유사도 0.45) ← Java 안 씀!
2. user_001 (Java 개발자, 유사도 0.35)
```
→ 필수 조건(Java)을 무시하고 유사도만 봄

**하이브리드 검색**:
```
1단계: SQL 필터링 (하드 조건)
   → Java 없는 개발자 제외

2단계: 벡터 랭킹 (소프트 조건)
   → 남은 개발자 중 유사도 순으로 정렬
```

### 2단계 검색 프로세스

```
┌─────────────────────────────────────┐
│ 전체 개발자 (5명)                   │
├─────────────────────────────────────┤
│ user_001: Java 17     (금융/결제)   │
│ user_002: Python      (교육)        │
│ user_003: Go          (IoT)         │
│ user_004: Kotlin      (모바일)      │
│ user_005: Java 17     (헬스케어)    │
└─────────────────────────────────────┘
              │
              ↓ SQL 필터링 (Java 17 필수)
              │
┌─────────────────────────────────────┐
│ SQL 필터 통과 (2명)                 │
├─────────────────────────────────────┤
│ user_001: Java 17     (금융/결제)   │
│ user_005: Java 17     (헬스케어)    │
└─────────────────────────────────────┘
              │
              ↓ 벡터 유사도 계산
              │
┌─────────────────────────────────────┐
│ 유사도 점수                          │
├─────────────────────────────────────┤
│ user_005: 0.352 (35.2%)             │
│ user_001: 0.351 (35.1%)             │
└─────────────────────────────────────┘
              │
              ↓ 유사도 임계값 적용 (0.3)
              │
┌─────────────────────────────────────┐
│ 최종 결과 (2명, 임계값 통과)        │
├─────────────────────────────────────┤
│ 1위: user_005 (0.352)               │
│ 2위: user_001 (0.351)               │
└─────────────────────────────────────┘
```

### SQL 필터 조건 예시

```sql
WHERE
    -- 언어 필터 (하나라도 포함)
    raw_data->'tech_stack'->'languages' ?| ARRAY['Java 17', 'Java 11']

    -- 프레임워크 필터
    AND raw_data->'tech_stack'->'frameworks' ?| ARRAY['Spring Boot 3.2']

    -- 데이터베이스 필터
    AND raw_data->'tech_stack'->'databases' ?| ARRAY['PostgreSQL']

    -- 경험 기간 필터
    AND (raw_data->'project_info'->>'duration_months')::int >= 3

    -- 유사도 임계값
    AND (1 - (embedding <=> query)) >= 0.3
```

**JSONB 연산자**:
- `->`: JSON 객체 접근
- `->>`: JSON 값을 텍스트로 추출
- `?|`: 배열에 하나라도 포함되어 있는가

---

## 실제 예시로 이해하기

### 시나리오: "금융 결제 개발자 찾기"

**1. 사용자 요청**:
```json
{
  "project_description": "금융 결제 시스템 개발",
  "required_languages": ["Java 17"],
  "similarity_threshold": 0.3,
  "top_k": 5
}
```

**2. 시스템 처리**:

#### Step 1: 쿼리 텍스트 생성
```
"금융 결제 시스템 개발 Java 17 개발 경험이 필요합니다."
```

#### Step 2: OpenAI로 벡터 변환
```
쿼리 텍스트 → OpenAI API
            ↓
[-0.052, 0.029, 0.029, ..., -0.037]  (1536개 숫자)
```

#### Step 3: DB에서 검색

**저장된 개발자들**:

```
user_001 (투명지 - Java 17):
  텍스트: "저는 투명지 프로젝트에서... 토스뱅크 API..."
  벡터: [-0.021, -0.009, 0.020, ..., -0.006]

user_002 (클래스메이트 - Python):
  텍스트: "저는 클래스메이트 프로젝트에서... Django..."
  벡터: [-0.064, 0.000, 0.009, ..., -0.036]

user_003 (SmartFarm - Go):
  텍스트: "저는 SmartFarm IoT 시스템 프로젝트에서... gRPC..."
  벡터: [-0.025, 0.025, -0.001, ..., -0.018]

user_005 (MediConnect - Java 17):
  텍스트: "저는 MediConnect 프로젝트에서... Spring Boot..."
  벡터: [-0.033, -0.015, 0.010, ..., -0.029]
```

**SQL 필터링 (Java 17 체크)**:
```
user_001: ✅ Java 17 있음 → 통과
user_002: ❌ Python만 있음 → 제외
user_003: ❌ Go만 있음 → 제외
user_005: ✅ Java 17 있음 → 통과
```

**벡터 유사도 계산**:
```
쿼리 벡터: [-0.052, 0.029, 0.029, ..., -0.037]

user_001 벡터와 비교:
  코사인 유사도 = 0.351 (35.1% 유사)

user_005 벡터와 비교:
  코사인 유사도 = 0.352 (35.2% 유사)
```

**유사도 임계값 체크 (0.3)**:
```
user_001: 0.351 >= 0.3 ✅ 통과
user_005: 0.352 >= 0.3 ✅ 통과
```

**정렬 및 반환**:
```
1위: user_005 (0.352) - MediConnect, 헬스케어
2위: user_001 (0.351) - 투명지, 금융/결제
```

#### Step 4: 결과 반환

```json
{
  "total_results": 2,
  "results": [
    {
      "user_id": "user_005",
      "similarity_score": 0.352,
      "matched_skills": ["Language: Java 17"],
      "raw_data": {
        "project_info": {
          "name": "MediConnect"
        }
      }
    },
    {
      "user_id": "user_001",
      "similarity_score": 0.351,
      "matched_skills": ["Language: Java 17"],
      "raw_data": {
        "project_info": {
          "name": "투명지"
        }
      }
    }
  ]
}
```

### 왜 user_001이 더 적합한데 2위인가?

**유사도 점수**:
- user_005: 0.352
- user_001: 0.351
- 차이: 0.001 (0.1%p)

**의미적 내용**:
- user_001: "금융/결제 서비스", "토스뱅크 API"
- user_005: "헬스케어 플랫폼", "보안 중심"

**분석**:
1. 벡터 유사도는 **전체 텍스트의 의미적 거리**만 측정
2. user_001의 "금융/결제" 키워드가 쿼리와 정확히 일치하지만
3. user_005의 전체 텍스트가 **기술적 복잡도**에서 쿼리와 더 유사
4. 실제 도메인 적합도는 user_001이 더 높음

**개선 방향**:
- AI 평가 필드에 가중치 부여
- "금융", "결제" 키워드 별도 점수
- BM25 키워드 검색 추가

---

## 왜 이 방식이 좋은가?

### 1. 키워드 검색의 한계 극복

**전통적 키워드 검색**:
```sql
SELECT * FROM developers
WHERE description LIKE '%금융%'
   OR description LIKE '%결제%';
```

**문제점**:
- ❌ "토스뱅크 API" 못 찾음 (금융이라는 단어 없음)
- ❌ "재정 관리" 못 찾음 (금융과 다른 단어)
- ❌ "payment gateway" 못 찾음 (영어)
- ❌ 오타나 동의어 처리 불가

**벡터 검색**:
```sql
SELECT * FROM developers
ORDER BY embedding <=> query_embedding
LIMIT 5;
```

**장점**:
- ✅ "토스뱅크 API" 찾음 (의미적으로 금융 관련)
- ✅ "재정 관리" 찾음 (금융과 유사한 의미)
- ✅ "payment gateway" 찾음 (결제의 영어 표현)
- ✅ 오타도 어느 정도 허용

### 2. 확장 가능한 아키텍처

**벡터 검색의 장점**:

```
새로운 개발자 추가:
1. JSON 파일 생성
2. 임베딩 생성 (자동)
3. DB 저장 (자동)
→ 검색에 즉시 반영

새로운 검색 조건 추가:
1. 쿼리 텍스트에 조건 추가
2. 임베딩 자동 생성
3. 자동으로 의미 파악
→ 코드 수정 불필요
```

**전통적 검색**:
```
새로운 조건 추가:
1. SQL 쿼리 수정
2. 인덱스 재생성
3. 검색 로직 수정
→ 개발자가 직접 작업 필요
```

### 3. 성능과 정확도의 균형

| 항목 | 키워드 검색 | 벡터 검색 | 하이브리드 |
|------|-------------|-----------|------------|
| 정확한 매칭 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 의미적 매칭 | ⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 검색 속도 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| 확장성 | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

**하이브리드 검색의 장점**:
- SQL 필터: 필수 조건 100% 보장
- 벡터 검색: 의미적 유사도 파악
- 두 가지 장점 결합

### 4. 실시간 학습 가능

```
사용자 피드백:
"user_001이 더 적합했어요" (클릭 로그)
         ↓
피드백 데이터 수집
         ↓
임베딩 모델 재학습 또는 가중치 조정
         ↓
검색 품질 개선
```

### 5. 다국어 지원

**벡터 공간에서는 언어가 중요하지 않음**:

```
한국어: "금융 결제 시스템"
  → [0.05, -0.02, 0.03, ...]

영어: "financial payment system"
  → [0.04, -0.02, 0.03, ...]  (비슷한 벡터!)

일본어: "金融決済システム"
  → [0.05, -0.02, 0.03, ...]  (비슷한 벡터!)
```

→ 번역 없이도 다국어 검색 가능

---

## 요약: 전체 프로세스 한눈에

```
┌─────────────────────────────────────────────────────────────┐
│                    WRITE PATH (저장)                          │
└─────────────────────────────────────────────────────────────┘

[JSON 파일]
    ↓
[Prompt Builder] "저는 투명지 프로젝트에서..."
    ↓
[OpenAI API] [-0.021, -0.009, 0.020, ...]
    ↓
[PostgreSQL] 저장 완료!


┌─────────────────────────────────────────────────────────────┐
│                    READ PATH (검색)                           │
└─────────────────────────────────────────────────────────────┘

[사용자 쿼리] "금융 결제 시스템"
    ↓
[Query Builder] "금융 결제 시스템 개발 Java 17..."
    ↓
[OpenAI API] [-0.052, 0.029, 0.029, ...]
    ↓
[PostgreSQL + pgvector]
    │
    ├─ SQL 필터: Java 17 체크
    │       ↓
    │   user_001 ✅
    │   user_002 ❌
    │   user_005 ✅
    │
    └─ 벡터 유사도 계산
            ↓
        user_001: 0.351
        user_005: 0.352
            ↓
        [정렬 및 반환]


┌─────────────────────────────────────────────────────────────┐
│                       핵심 개념                               │
└─────────────────────────────────────────────────────────────┘

1. 임베딩 = 텍스트를 숫자 벡터로 변환
   "금융" → [0.52, -0.13, 0.78, ...]

2. 유사도 = 두 벡터의 거리 측정
   가까우면 = 의미가 비슷함

3. pgvector = PostgreSQL에서 벡터 검색
   HNSW 인덱스로 고속 검색

4. 하이브리드 = SQL 필터 + 벡터 랭킹
   필수 조건 보장 + 의미적 매칭
```

---

## 추가 학습 자료

### 더 알아보기

1. **임베딩에 대해 더 배우기**:
   - OpenAI Embeddings Guide: https://platform.openai.com/docs/guides/embeddings
   - What are embeddings?: https://www.youtube.com/watch?v=wjZofJX0v4M

2. **pgvector 공식 문서**:
   - GitHub: https://github.com/pgvector/pgvector
   - Performance tuning: https://github.com/pgvector/pgvector#performance

3. **벡터 검색 이론**:
   - HNSW 알고리즘: https://arxiv.org/abs/1603.09320
   - Cosine similarity: https://en.wikipedia.org/wiki/Cosine_similarity

4. **실전 응용**:
   - RAG (Retrieval Augmented Generation)
   - Semantic search
   - Recommendation systems

---

**작성일**: 2026년 1월 25일
**작성자**: sunm2n
**문의**: 이 문서에 대한 질문이 있다면 이슈를 열어주세요!
