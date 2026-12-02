# 기존 PostgreSQL과의 호환성 확인
이 실습은 기존 Day33 강의 HTML의 ERD와 Day32/Day33의 조회 SQL을 근거로 설계했다. 실제 설치된 DB의 DDL 덤프나 DB 접속은 제공받지 못했다. 따라서 실습 전 `/api/v1/reports/schema-check`를 반드시 호출한다. 스키마가 다르면 쓰기 작업을 중단하고 실제 DDL·권한·트리거를 강사와 확인한다. 이 프로그램은 DDL이나 자동 마이그레이션을 실행하지 않는다.

| 테이블 | 역할 |
|---|---|
| reports | report_id, category_id, overview, index_status, revision |
| 6개 유형별 상세 테이블 | 공통 title/content/author와 유형별 필수 필드 |
| prompt_versions | Prompt 원문 버전 보존 |
| report_embeddings | 384차원 벡터, model_name, overview_hash, indexed_revision |
| report_read_view | 기존 AI 조회 경로 그대로 사용 |

신규 등록/수정은 원본 저장과 임베딩 생성을 분리한다. 수정 시 revision을 증가시키고 pending으로 변경한다. E5의 `passage: ` 입력으로 새 벡터를 만들며, 저장 직전 revision과 overview를 다시 대조한다. 성공 시 벡터·hash·revision·ready를 같은 트랜잭션에 저장한다. 기존 Agent/RAG의 조회 대상 조건은 변경하지 않는다. 삭제 시 기존 ERD의 CASCADE 조건을 확인하고 연관 행이 남으면 rollback한다.

`outputs/write_scope.txt`로 현재 프로젝트의 고유 제목 prefix를 관리한다. 기존 63번 등 원본은 조회만 하고, 신규 실습용 보고서만 수정·삭제·인덱싱한다. 이 장치는 실습 범위 보호이며 사용자 인증/인가가 아니다. 실제 DB 백업을 권장한다. DB 관리자나 외부 클라이언트의 변경까지 막는 것은 아니다.

## 확인할 점
- DATABASE_URL은 기존 `report_agent_lab`을 가리켜야 한다. 새 DB 생성 금지.
- 스키마 검사 통과는 전체 DB 제약·트리거·권한 호환성을 증명하지 않는다. Live 01에서 생성한 임시 보고서로 실제 CRUD를 확인한다.
- 검수 환경에서는 실제 PostgreSQL/pgvector SQL과 CUDA/유료 LLM을 실행하지 않았다. SQL 바인딩/트랜잭션의 Fixture와 mock을 검사했다.
