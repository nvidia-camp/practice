# Report Agent Service

보고서를 검색·요약하고 상세 정보, 인덱싱 상태, 유형별 건수를 조회하는 FastAPI 서비스입니다.

## 핵심 파일 구조

```text
report-agent-service/
├── app/
│   ├── main.py                 # FastAPI 앱 시작점
│   ├── api/
│   │   ├── agent.py            # POST /api/v1/agent/ask
│   │   └── rag.py              # POST /api/v1/rag/ask
│   ├── agent.py                # 모델에 도구를 등록하고 호출 흐름을 실행
│   ├── core/
│   │   └── runtime.py          # DB, RAG, Agent 연결
│   ├── services/
│   │   ├── task.py             # 요청에 필요한 도구와 허용 범위 판별
│   │   └── validator.py        # 도구 실행 결과·순서를 검증하고 응답 구성
│   ├── tools/
│   │   ├── title_tool.py       # 제목 검색
│   │   ├── detail_tool.py      # 보고서 상세 조회
│   │   └── rag_tool.py         # Agent에서 RAG 실행
│   ├── db/
│   │   └── repository.py       # 보고서를 조회하는 SQL
│   └── rag/
│       └── pipeline.py         # 문서 검색 → 재정렬 → 답변 생성
└── tests/
    └── test_05_sequence.py     # 제목 검색 결과가 상세 조회에 쓰이는지 검증
```

`labs/`는 이 서비스의 기능을 단계별로 연습하는 실습 폴더입니다. 각 단계에 실습 안내, 실행 코드, 예상 결과가 들어 있습니다. 서비스 실행에는 `labs/`가 필요하지 않습니다. [실습과 코드 대응표](docs/LECTURE_CODE_MAP.md)

## Agent 요청이 처리되는 흐름

```mermaid
flowchart TD
    startup["`create_app()
    app/main.py`"] -.->|"시작 시 라우터 등록"| route
    request(["POST /api/v1/agent/ask"]) --> route["`ask()
    app/api/agent.py`"]
    route -->|"요청과 Meter 전달"| agent["`AgentService.ask()
    app/agent.py`"]
    agent -->|"필요한 도구 판별"| task["`task_spec()
    app/services/task.py`"]
    task -->|"도구 등록 후 모델 호출"| model{"모델의 다음 응답"}
    model -->|"도구 호출 요청"| tool["`도구 진입 · SQL은 execute_sql_tool()
    app/tools/sql_common.py`"]
    tool --> scope{"`호출을 허용할까?
    RequestScope.allows() · app/services/task.py`"}
    scope -->|"허용"| lookup["SQL 조회 또는 RAG 실행"]
    lookup -->|"결과를 기록하고 다음 호출 범위 갱신"| refresh["`trace_from_messages() · app/services/validator.py
    RequestScope.refresh() · app/services/task.py`"]
    refresh -->|"도구 결과를 모델에 전달"| model
    scope -->|"거절"| toolError["도구 호출 오류"]
    toolError --> model
    model -->|"최종 답변"| trace["`trace_from_messages()
    app/services/validator.py`"]
    trace -->|"실행 순서와 근거 검증"| finalize["`finalize()
    app/services/validator.py`"]
    finalize --> response(["JSON 응답"])
```

“제목에 RAG가 들어간 보고서를 찾아서 첫 번째 보고서의 상세 내용을 알려줘”라는 요청의 정상 흐름에서 모델은 `search_by_title`을 먼저 요청합니다. 서버가 첫 번째 검색 결과의 ID를 확인하면, 다음 모델 호출부터 그 ID의 `get_report_detail` 호출을 허용합니다. [호출 순서 테스트](tests/test_05_sequence.py)

## 기능별 도구와 처리 함수

네 SQL 도구는 공통 함수 `execute_sql_tool()`을 거쳐 그림에 표시된 Repository 메서드를 호출합니다. RAG는 Agent 도구와 Direct RAG API가 같은 서비스로 연결됩니다.

```mermaid
flowchart LR
    titleTool["`제목 검색
    search_by_title() · app/tools/title_tool.py`"] --> titleQuery["`Repository.search_by_title()
    app/db/repository.py`"]
    detailTool["`상세 조회
    get_report_detail() · app/tools/detail_tool.py`"] --> detailQuery["`Repository.get_report_detail()
    app/db/repository.py`"]
    statusTool["`인덱싱 상태 확인
    lookup_status() · app/tools/db_tool.py`"] --> statusQuery["`Repository.lookup()
    app/db/repository.py`"]
    countTool["`유형별 집계
    count_reports_by_category() · app/tools/count_tool.py`"] --> countQuery["`Repository.count_reports_by_category()
    app/db/repository.py`"]
    ragTool["`의미 검색·요약
    rag_search() · app/tools/rag_tool.py`"] --> ragService["`RagService.run()
    app/services/rag_service.py`"]
    directRag["`POST /api/v1/rag/ask
    ask() · app/api/rag.py
    RagService.ask() · app/services/rag_service.py`"] --> ragService
    ragService --> ragPipeline["`RagPipeline.run() · app/rag/pipeline.py
    검색 → 재정렬 → 답변 생성`"]
```
