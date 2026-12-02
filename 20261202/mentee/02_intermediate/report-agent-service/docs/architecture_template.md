# 구조 설명
# 강의용 코드 연결 지도
1. 일반 REST: main.py → app/api/reports.py → ReportService → ReportRepository → Database.read()/write().
2. 신규 등록: ReportDraft → common_values → INSERT reports RETURNING report_id → 유형별 상세 INSERT → Prompt version(해당 시) → commit → ReportDetail.
3. 수정: ReportUpdate(revision) → parent FOR UPDATE → scope/revision/type 검사 → 상세 UPDATE → next_revision → pending. 기존 벡터는 FRESH에서 제외.
4. 인덱싱: 현재 row 읽기 → E5.encode_passage(passage: overview) → 모델 normalize 384 → parent lock + revision/overview 재검증 → upsert report_embeddings(model/hash/indexed_revision) → ready → FRESH 검사 → commit. 실패 시 원문 보존.
5. AI: 기존 app/api/rag.py → RagService → RagPipeline, app/api/agent.py → AgentService → 기존 5 Tool → Validator → API Response. Agent는 write()를 호출하지 않는다.
6. Frontend: index.html → app.js (requestJSON/collectDraft/askEndpoint) → HTTP → renderDetail/renderResult. CSS는 표현만 담당한다. 모든 외부 문자열은 textContent.
7. 검증: tools/run_lab.py → Fixture pytest → 명시 허가된 Live tools/live_check.py → HTTP/독립 SQL → outputs. 실제 UI/Network 증거는 수동 대조. 01 baseline + 08 외부 데이터 hash 비교.
