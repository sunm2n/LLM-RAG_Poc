# Developer Recommendation System - 문서 목록

## 📚 문서 개요

이 폴더에는 Developer Recommendation System의 모든 기술 문서가 포함되어 있습니다.

---

## 🆕 V2 문서 (최신)

### 1. [V2_QUICK_REFERENCE.md](./V2_QUICK_REFERENCE.md) ⭐ **시작은 여기서!**
**빠른 참조 가이드 - 5분 안에 V2 시작하기**

- ✅ 5분 빠른 시작 가이드
- ✅ V1 vs V2 비교표
- ✅ 테스트 명령어 모음
- ✅ 트러블슈팅
- ✅ 체크리스트

**추천 대상**: 빠르게 V2를 시작하고 싶은 모든 사용자

---

### 2. [V2_MIGRATION_GUIDE.md](./V2_MIGRATION_GUIDE.md) 📖 **필독!**
**V1에서 V2로의 전체 마이그레이션 가이드**

- 개요 및 변경 배경
- 주요 변경사항 상세
- 아키텍처 변경
- API 변경 (Breaking Changes)
- 데이터베이스 변경
- 코드 변경 상세
- 마이그레이션 절차
- 테스트 방법
- 롤백 계획
- 성능 비교

**추천 대상**:
- V2로 마이그레이션하는 개발자
- 변경 내역을 상세히 이해하고 싶은 사람
- 프로젝트 매니저, 아키텍트

**분량**: ~20분 독서

---

### 3. [V2_ARCHITECTURE.md](./V2_ARCHITECTURE.md) 🏗️ **심화 학습**
**V2 아키텍처 및 설계 문서**

- 아키텍처 개요
- 핵심 설계 결정 및 트레이드오프
- 컴포넌트 상세 설명
- 데이터 흐름
- 벡터 임베딩 전략
- 검색 알고리즘 (HNSW)
- 성능 최적화
- 확장성 고려사항
- 보안 및 테스트 전략

**추천 대상**:
- 시스템 아키텍트
- 심화 학습을 원하는 개발자
- 성능 최적화를 고려하는 엔지니어

**분량**: ~30분 독서

---

## 📖 V1 문서 (레거시)

### 4. [IMPLEMENTATION_GUIDE.md](./IMPLEMENTATION_GUIDE.md)
**V1 구현 가이드**

- V1 시스템 개요
- 하이브리드 검색 전략
- 기술 스택
- 구현 상세

**상태**: V1 레퍼런스용으로 유지
**추천 대상**: V1 시스템을 이해하고 싶은 사람

---

### 5. [SEARCH_MECHANISM_GUIDE.md](./SEARCH_MECHANISM_GUIDE.md)
**V1 검색 메커니즘 가이드**

- V1 하이브리드 검색 알고리즘
- SQL 필터링 + 벡터 유사도
- 구현 예제

**상태**: V1 레퍼런스용으로 유지
**추천 대상**: V1의 검색 로직을 이해하고 싶은 사람

---

### 6. [TEST_REPORT.md](./TEST_REPORT.md)
**V1 테스트 보고서**

- V1 시스템 테스트 결과
- 성능 벤치마크
- 버그 리포트

**상태**: V1 레퍼런스용으로 유지

---

## 🎯 사용 시나리오별 추천 문서

### "V2가 뭐가 달라졌어?"
→ [V2_QUICK_REFERENCE.md](./V2_QUICK_REFERENCE.md) 의 **V1 vs V2 비교표** 참조

### "빠르게 V2 시작하고 싶어"
→ [V2_QUICK_REFERENCE.md](./V2_QUICK_REFERENCE.md) 의 **5분 만에 시작하기** 참조

### "마이그레이션 어떻게 해?"
→ [V2_MIGRATION_GUIDE.md](./V2_MIGRATION_GUIDE.md) 의 **마이그레이션 절차** 참조

### "API가 어떻게 변경됐어?"
→ [V2_MIGRATION_GUIDE.md](./V2_MIGRATION_GUIDE.md) 의 **API 변경 (Breaking Changes)** 참조

### "왜 이렇게 설계했어?"
→ [V2_ARCHITECTURE.md](./V2_ARCHITECTURE.md) 의 **핵심 설계 결정** 참조

### "성능은 얼마나 좋아졌어?"
→ [V2_MIGRATION_GUIDE.md](./V2_MIGRATION_GUIDE.md) 의 **성능 비교** 참조

### "검색이 안 돼요!"
→ [V2_QUICK_REFERENCE.md](./V2_QUICK_REFERENCE.md) 의 **트러블슈팅** 참조

### "벡터 검색 원리가 궁금해"
→ [V2_ARCHITECTURE.md](./V2_ARCHITECTURE.md) 의 **검색 알고리즘** 참조

### "확장하려면 어떻게 해?"
→ [V2_ARCHITECTURE.md](./V2_ARCHITECTURE.md) 의 **확장성 고려사항** 참조

---

## 📊 문서 매트릭스

| 문서 | 대상 | 난이도 | 분량 | 버전 |
|-----|------|-------|------|-----|
| V2_QUICK_REFERENCE.md | 모든 사용자 | ⭐ 쉬움 | 5분 | V2 |
| V2_MIGRATION_GUIDE.md | 개발자, PM | ⭐⭐ 보통 | 20분 | V2 |
| V2_ARCHITECTURE.md | 아키텍트, 개발자 | ⭐⭐⭐ 어려움 | 30분 | V2 |
| IMPLEMENTATION_GUIDE.md | 개발자 | ⭐⭐ 보통 | 15분 | V1 |
| SEARCH_MECHANISM_GUIDE.md | 개발자 | ⭐⭐ 보통 | 10분 | V1 |
| TEST_REPORT.md | QA, 개발자 | ⭐ 쉬움 | 10분 | V1 |

---

## 🔄 문서 업데이트 히스토리

### 2026-01-26 - V2 문서 추가
- ✅ V2_QUICK_REFERENCE.md 추가
- ✅ V2_MIGRATION_GUIDE.md 추가
- ✅ V2_ARCHITECTURE.md 추가
- ✅ V1 문서 레거시로 표시

### 2026-01-25 - V1 문서 작성
- ✅ IMPLEMENTATION_GUIDE.md
- ✅ SEARCH_MECHANISM_GUIDE.md
- ✅ TEST_REPORT.md

---

## 💡 추천 독서 순서

### 초급 사용자
1. [V2_QUICK_REFERENCE.md](./V2_QUICK_REFERENCE.md) - 빠른 시작
2. [V2_MIGRATION_GUIDE.md](./V2_MIGRATION_GUIDE.md) - 변경사항 이해

### 중급 개발자
1. [V2_QUICK_REFERENCE.md](./V2_QUICK_REFERENCE.md) - 빠른 시작
2. [V2_MIGRATION_GUIDE.md](./V2_MIGRATION_GUIDE.md) - 전체 변경사항
3. [V2_ARCHITECTURE.md](./V2_ARCHITECTURE.md) - 아키텍처 이해

### 고급 아키텍트
1. [V2_MIGRATION_GUIDE.md](./V2_MIGRATION_GUIDE.md) - 개요
2. [V2_ARCHITECTURE.md](./V2_ARCHITECTURE.md) - 심화 학습
3. [V2_QUICK_REFERENCE.md](./V2_QUICK_REFERENCE.md) - 빠른 참조

---

## 🔗 외부 참조

### 기술 문서
- [pgvector GitHub](https://github.com/pgvector/pgvector)
- [OpenAI Embeddings API](https://platform.openai.com/docs/guides/embeddings)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)
- [Alembic Migrations](https://alembic.sqlalchemy.org/)

### 관련 논문
- HNSW: "Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs" (Malkov & Yashunin, 2018)
- Vector Embeddings: "Attention Is All You Need" (Vaswani et al., 2017)

---

## 📝 기여 가이드

문서 개선 제안이나 오류 발견 시:
1. GitHub Issue 생성
2. 해당 문서 섹션 명시
3. 개선 제안 또는 오류 내용 설명

---

## ❓ 자주 묻는 질문 (FAQ)

### Q: V1과 V2 중 어떤 걸 써야 하나요?
**A**: V2를 사용하세요. V1은 레거시이며 V2가 모든 면에서 우수합니다.

### Q: V2로 마이그레이션하는 데 얼마나 걸리나요?
**A**:
- 코드 변경: 이미 완료됨
- 데이터베이스 마이그레이션: 5분
- 데이터 재수집: 10분 (5개 파일 기준)
- 테스트: 10분
- **총 소요 시간: 약 25-30분**

### Q: V2에서 기술 스택 매칭은 어떻게 하나요?
**A**: Python 서버는 도메인 매칭만 수행합니다. 기술 스택 매칭은 Spring 서버에서 룰베이스 로직으로 구현해야 합니다.

### Q: 검색 성능이 V1보다 빠른가요?
**A**: 네, 55% 빠릅니다 (450ms → 200ms). OpenAI API 호출과 SQL 필터링이 제거되었기 때문입니다.

### Q: V1으로 롤백할 수 있나요?
**A**: 가능합니다. [V2_MIGRATION_GUIDE.md](./V2_MIGRATION_GUIDE.md)의 "롤백 계획" 섹션을 참조하세요.

### Q: 임베딩을 재생성해야 하나요?
**A**: 네, V2에서는 기술 스택이 임베딩에서 제외되므로 모든 개발자 데이터를 재수집해야 합니다.

---

## 📞 문의

**기술 지원**: 개발팀
**문서 관련**: Tech Writer
**버그 리포트**: GitHub Issues

---

**최종 업데이트**: 2026-01-26
**문서 버전**: 2.0
**시스템 버전**: V2.0.0
