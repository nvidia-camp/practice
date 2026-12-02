"""B-12: API 요청/응답 계약. 사용자가 서버 설정을 변경할 수 없다."""
from typing import Literal, Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, StrictInt
Category = Literal['EXPERIMENT','DAILY_WORK','RESEARCH_PLAN','DATA_PROCESSING','PROMPT','MEETING']
Status = Literal['completed','insufficient_evidence','incomplete']
Question = Annotated[str, StringConstraints(strict=True, strip_whitespace=True, min_length=5,max_length=1000)]
Query = Annotated[str, StringConstraints(strict=True, strip_whitespace=True,min_length=1,max_length=300)]
ReportId = Annotated[StrictInt, Field(ge=1,le=9223372036854775807)]
K = Annotated[StrictInt, Field(ge=1,le=5)]
class Contract(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
# [Request Contract] Browser의 JSON/Pydantic 경계. category_code 전체 선택은 null이다.
class AskRequest(Contract):
    question: Question
    category_code: Category | None = None
class DebugRequest(Contract):
    query: Query
    category_code: Category | None = None
    top_k: Annotated[StrictInt, Field(ge=1,le=30)] = 8
class Source(Contract):
    source_id: str
    report_id: ReportId
    title: str
    category_code: Category
    revision: Annotated[StrictInt, Field(ge=1)]
ToolName = Literal['rag_search','lookup_status','search_by_title','get_report_detail','count_reports_by_category']

class Trace(Contract):
    tool_call_id: str
    tool: ToolName
    status: Literal['found','not_found','error']
class Validation(Contract):
    citations_match_context: bool
    required_tools_observed: bool
class StatusResult(Contract):
    status: Literal['found','not_found','error']
    report_id: ReportId
    category_code: Category | None = None
    index_status: Literal['pending','ready','failed'] | None = None
    revision: Annotated[StrictInt,Field(ge=1)] | None = None
    embedding_fresh: bool | None = None
class RagResult(Contract):
    status: Literal['found','not_found','error']
    query: Query
    answer: str
    sources: list[Source]
class ModelAnswer(Contract):
    status: Status
    answer: Annotated[str,StringConstraints(strip_whitespace=True,min_length=1,max_length=12000)]
    source_ids: list[str]

# SQL 결과는 RAG Source와 다른 데이터 계약이다.
class TitleRow(Contract):
    report_id: ReportId
    title: str
    category_code: Category

class TitleResult(Contract):
    status: Literal['found','not_found']
    keyword: Query
    rows: list[TitleRow]

class DetailRow(TitleRow):
    revision: Annotated[StrictInt, Field(ge=1)]
    content_preview: Annotated[str, StringConstraints(max_length=3000)]
    truncated: bool

class DetailResult(Contract):
    status: Literal['found','not_found']
    report_id: ReportId
    row: DetailRow | None = None

class CountRow(Contract):
    category_code: Category
    report_count: Annotated[StrictInt, Field(ge=0)]

class CountResult(Contract):
    status: Literal['found']  # 0건도 정상 집계
    rows: list[CountRow]

# Discriminated union: tool 이름에 따라 data의 구조가 달라진다.
class StatusEvidence(Contract):
    tool: Literal['lookup_status']
    tool_call_id: str
    data: StatusResult

class TitleEvidence(Contract):
    tool: Literal['search_by_title']
    tool_call_id: str
    data: TitleResult

class DetailEvidence(Contract):
    tool: Literal['get_report_detail']
    tool_call_id: str
    data: DetailResult

class CountEvidence(Contract):
    tool: Literal['count_reports_by_category']
    tool_call_id: str
    data: CountResult

SqlEvidence = Annotated[StatusEvidence | TitleEvidence | DetailEvidence | CountEvidence,
                        Field(discriminator='tool')]

# [Response Contract] app.js의 checkResponse/renderResult는 이 구조를 읽는다. UI 검사는 업무 검증을 대체하지 않는다.
class AskResponse(Contract):
    request_id: str
    status: Status
    answer: str
    sources: list[Source]
    tool_trace: list[Trace]
    tool_results: list[SqlEvidence] = Field(default_factory=list)
    validation: Validation
    latency_ms: float
