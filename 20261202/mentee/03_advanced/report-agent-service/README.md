# Day33 · Report Management & AI Agent Service Integration
**2026-12-02 (수) · 기술보고서 관리 및 AI 통합 서비스**

## 오늘의 목표
기존 Day32 FastAPI·PostgreSQL·pgvector·LangChain Agent를 유지하면서 보고서 관리와 인덱싱, UI를 연결한다. **Frontend는 업무 창구이다.** HTML/CSS/JS의 역할과 HTTP 연결만 이해하고, 세부 문법·화려한 디자인에 시간을 쓰지 않는다. 일반 CRUD에는 Chat LLM을 호출하지 않는다. 기존 5개 Agent Tool은 읽기 전용이다.

## 0. 먼저 확인할 것 (Windows 11 / VS Code / Git Bash)
- mentor(강사) 또는 mentee(수강생) 중 하나, 난이도 하나를 선택한다. 해당 `report-agent-service`를 VS Code로 연다. 경로가 너무 길면 `C:/workspace` 아래에 압축을 해제한다.
- Day32의 기존 CUDA 가상환경을 선택·활성화한다. 기존 `.env`의 DATABASE_URL, OPENAI_API_KEY를 복사하고 `LLM_MODEL=gpt-6-luna`를 확인한다. 실제 키는 공유·커밋하지 않는다. 기존 `report_agent_lab`을 그대로 사용하며 pgvector를 새로 설치하거나 DB를 재생성하지 않는다.
- 설치가 이미 정상이라면 아래 패키지 설치 명령을 반복하지 않는다. 필요한 경우에만 기존 torch를 보존한다.
```bash
python -m tools.preserve_torch
python -m pip install -r requirements.txt -c outputs/torch_constraints.txt
python -m pip check
```
- 환경 확인(유료 모델 호출 없음):
```bash
python -m tools.check_environment
python -m tools.check_report_db --report-id 63
```
- `eligible=True`, `embedding_fresh=True`인 기존 ID를 사용한다. 예시 ID 63, 부재 ID 999999, 검색어 RAG가 실제 DB에 맞지 않으면 `--report-id`, `--missing-id`, `--keyword`를 변경한다. 신규 실습용 보고서는 반환된 실제 ID를 사용하며 184 등 고정 ID를 가정하지 않는다.

## 서버 실행 (두 터미널)
터미널 A (프로젝트 루트, 기존 venv):
```bash
python -m app.main
```
- 접속: http://127.0.0.1:8000/ (실제 UI)
- API 확인: http://127.0.0.1:8000/docs
- DB 스키마 확인: http://127.0.0.1:8000/api/v1/reports/schema-check
- `schema-check`의 `status=ready`, `vector_dimension=384`를 확인한다. 기존 강의 HTML의 ERD에 따라 컬럼·기본값·FK CASCADE·뷰를 확인하며, 다르면 쓰기를 중지한다. **실제 DB 스키마를 임의로 변경하지 말고 강사에게 확인한다.** 이 검사는 모든 DB 제약조건의 완전한 호환성 증명은 아니다.
- Runtime은 `outputs/write_scope.txt`에 프로젝트 고유 토큰을 생성한다. 임의 삭제/변경하지 않는다. 기존 보고서는 조회만 가능하다. 신규 제목에는 `[D33-...] ` marker를 자동 추가한다. 이 프로젝트의 marker를 가진 보고서만 수정·삭제·인덱싱한다. 인증/인가 기능은 아니다. 로컬 수업용이다. 실습 전에 DB를 백업할 것을 권장한다.

터미널 B에서 동일 프로젝트 venv 활성화 후 실습 순서대로 실행한다. 서버를 종료하지 않는다. 소스코드를 수정하면 A에서 Ctrl+C 후 서버 재시작한다. `--live`는 실제 서버, 옵션 없이 실행하면 Fixture 테스트만 수행한다. Fixture 성공은 실제 DB/GPU/LLM 성공을 의미하지 않는다.

## 안전한 실행 원칙
- `--allow-db-write`는 생성·수정·삭제의 실제 실행에 동의하는 옵션이다. 자동 검증은 자신이 생성한 임시 보고서만 정리한다. 원래 보고서/다른 프로젝트의 보고서는 변경하지 않는다.
- `--allow-paid-llm`은 실제 LLM 요청 동의이다. 화면에서 AI 질문을 전송할 때도 실제 비용이 발생한다.
- 메모리 Fixture 화면은 별도 주소 http://127.0.0.1:8011/ 에서만 실행한다. `python -m tools.demo_server`로 시작한다. DB/GPU/유료 LLM이 호출되지 않으며 데이터는 서버 종료 시 사라진다. 실습 06까지 TODO를 완성한 후 사용한다. 기존 Agent 오류 사례 전용 Fixture는 `python -m tools.fixture_server`의 8010 포트에서 `/__cases`로 선택한다. (이 서버는 Agent만 제공하므로 보고서 관리/Direct RAG를 검사하지 않는다.)
- 이전 요청이 네트워크 오류로 끝났을 때 서버에 저장되지 않았다고 단정하지 말 것. 자동 재시도 대신 목록을 재조회한다.
- 보호 파일 검사는 `python -m tools.check_changes`로 수행. 허용 변경은 `app/services/report_steps.py`, `app/static/index.html`, `app/static/styles.css`, `app/static/app.js`, 학습 기록이다. `main.py`, Agent, Validator, SQL 보호 로직, tests, 기준 해시는 임의 변경하지 않는다. 강사 승인된 소스 수정만 별도로 배포한다.

## 현재 실습: 심화 · 수강생용 TODO
Python TODO 8개 + Frontend 연결 함수 3개. 강사용은 완성되어 있다. 6종 CRUD 및 Prompt 불변 버전, 동시 수정과 검증 경계를 확인한다.

## 1~8교시 실행표
| 실습 | 학습 내용 | 실행 명령 (자동 검증) |
|---|---|---|
| 01 | Service Architecture & CRUD API | `python -m tools.run_lab 01 --live --allow-db-write` |
| 02 | Document Lifecycle & Vector Indexing | `python -m tools.run_lab 02 --live --allow-db-write` |
| 03 | User Scenario & UI/UX Design | `python -m tools.run_lab 03` |
| 04 | AI-assisted Development 계획 | `python -m tools.run_lab 04` |
| 05 | Frontend & CRUD API Integration | `python -m tools.run_lab 05 --live` |
| 06 | RAG & Agent Result Visualization | `python -m tools.run_lab 06 --live --allow-paid-llm` |
| 07 | End-to-End Integration & Debugging | `python -m tools.run_lab 07 --live --allow-db-write --allow-paid-llm` |
| 08 | Testing & Project Readiness | `python -m tools.run_lab 08 --live --allow-paid-llm` |

각 단계에서 먼저 `python -m tools.run_lab NN`으로 Fixture를 실행하고 결과를 확인한다. 01~02, 07은 실제 쓰기가 명시 허가된 경우에만 실행한다. 01 Live에 --allow-db-write를 생략하면 기준선·준비 검사만 수행한다. 03~04는 계획/설계 산출물 작성이 필요하다. 05는 자동 Live가 정적 파일/목록만 검사하므로 브라우저 CRUD를 수동 확인한다. 06, 07, 08은 유료 모델 호출이 있다. 08의 전체 회귀 테스트는 비용과 시간에 유의한다.

실습별 `labs/` README와 `docs/API_CONTRACT.md`, `docs/WORKFLOW_GUIDE.md`, `docs/TROUBLESHOOTING.md`를 참고한다.

DB 구조/검수 전제: `docs/DB_CONTRACT.md`. 선택 강사용 UI 검사: Playwright와 Chromium이 이미 설치되어 있다면 `python -m tools.browser_check --chromium <실행파일경로>`를 실행할 수 있다. 실제 DB가 아닌 메모리 Fixture와 브라우저 JS 검사이다.
