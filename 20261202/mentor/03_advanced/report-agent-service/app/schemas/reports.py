"""D33-02: 일반 REST API의 입력/출력 계약. Agent의 계약과 별개다."""
from datetime import date, datetime
from typing import Annotated, Literal
from pydantic import Field, StringConstraints, StrictInt, model_validator
from app.schemas.agent import Contract, Category, ReportId

# HTML 강의자료의 기존 ERD에 근거한 고정 테이블/필드 매핑.
# 값만 사용자 입력으로 받는다. SQL 식별자는 이 상수에서만 선택한다.
DETAILS = {
    'EXPERIMENT': ('experiment_reports', ('experiment_date', 'hypothesis', 'result_summary')),
    'DAILY_WORK': ('daily_work_reports', ('work_date', 'progress', 'blockers')),
    'RESEARCH_PLAN': ('research_plans', ('research_goal', 'methodology', 'target_date')),
    'DATA_PROCESSING': ('data_processing_reports', ('dataset_name', 'processing_steps', 'quality_notes')),
    'PROMPT': ('prompt_reports', ('purpose', 'prompt_text')),
    'MEETING': ('meeting_minutes', ('meeting_at', 'attendees', 'decisions')),
}
DATE_FIELDS = {'experiment_date', 'work_date', 'target_date'}
OPTIONAL_TEXT = {'blockers', 'quality_notes'}
Revision = Annotated[StrictInt, Field(ge=1, le=2147483647)]

class ReportDraft(Contract):
    category_code: Category
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=170)]
    author: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    content: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20000)]
    overview: Annotated[str, StringConstraints(strip_whitespace=True, min_length=10, max_length=1000)]
    details: dict[str, str]

    @model_validator(mode='after')
    def check_details(self):
        expected = set(DETAILS[self.category_code][1])
        if set(self.details) != expected:
            raise ValueError('category detail fields mismatch')
        for key, value in self.details.items():
            value = value.strip()
            if len(value) > 20000 or (not value and key not in OPTIONAL_TEXT):
                raise ValueError('category detail length')
            if key in DATE_FIELDS:
                # YYYY-MM-DD만 받는다. 실제 날짜인지도 검사한다.
                if date.fromisoformat(value).isoformat() != value:
                    raise ValueError('date format')
            if key == 'meeting_at':
                parsed = datetime.fromisoformat(value)
                if parsed.tzinfo is None or parsed.utcoffset() is None:
                    raise ValueError('meeting_at timezone required')
            self.details[key] = value
        return self

class ReportUpdate(ReportDraft):
    revision: Revision  # 사용자가 읽었던 버전. 다른 수정과 충돌하면 409.

class IndexRequest(Contract):
    revision: Revision

class ReportRow(Contract):
    report_id: ReportId
    title: str
    category_code: Category
    revision: Revision
    index_status: Literal['pending','ready','failed']
    embedding_fresh: bool
    editable: bool

class ReportDetail(ReportRow):
    author: str
    content: str
    overview: str
    details: dict[str, str]
    active_version_no: Revision | None = None

class ReportList(Contract):
    rows: list[ReportRow]
    total: Annotated[StrictInt, Field(ge=0)]
    page: Annotated[StrictInt, Field(ge=1)]
    page_size: Annotated[StrictInt, Field(ge=1, le=100)]

class CategorySummary(Contract):
    category_code: Category
    report_count: Annotated[StrictInt, Field(ge=0)]
    fresh_count: Annotated[StrictInt, Field(ge=0)]

class ReportSummary(Contract):
    rows: list[CategorySummary]

class Deleted(Contract):
    report_id: ReportId
    deleted: Literal[True]

class SchemaCheck(Contract):
    status: Literal['ready']
    database: Literal['report_agent_lab']
    checked_tables: list[str]
    vector_dimension: Literal[384]
    write_scope: str
