"""Day34 Frontend 복습용 CRUD API 전체 입력 자료.
Day33_20261202_v2.html에 내장된 app/api/reports.py와 app/schemas/reports.py의
CRUD 라우트·스키마를 한 파일로 재구성했다. 실제 실행되는 라우터다.
AI Tool에 이 파일 전체를 복사하면 요청·응답 계약까지 전달할 수 있다.

Frontend 파일: ../frontend_method01/ 또는 ../frontend_method02/의 index.html,
styles.css, app.js (backend 폴더와 나란히 위치). 브라우저는 같은 FastAPI
서버의 상대 URL /api/v1/reports를 fetch한다. API Key 불필요.
목록/상세/등록/수정/삭제만 실습한다. RAG·Agent·Indexing은 범위 밖이다.
"""
from datetime import date, datetime
from typing import Annotated, Literal
from fastapi import APIRouter, Request, Path, Query
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, StrictInt, model_validator
from app.services.errors import ServiceError

# Day33 실제 입력·출력 계약 (관련 스키마를 같은 파일에 배치)
Category = Literal['EXPERIMENT','DAILY_WORK','RESEARCH_PLAN','DATA_PROCESSING','PROMPT','MEETING']
ReportId = Annotated[StrictInt, Field(ge=1,le=9223372036854775807)]
Revision = Annotated[StrictInt, Field(ge=1,le=2147483647)]
class Contract(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)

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
                # YYYY-MM-DD 및 실제 날짜를 검증한다.
                if date.fromisoformat(value).isoformat() != value:
                    raise ValueError('date format')
            if key == 'meeting_at':
                parsed = datetime.fromisoformat(value)
                if parsed.tzinfo is None or parsed.utcoffset() is None:
                    raise ValueError('meeting_at timezone required')
            self.details[key] = value
        return self

class ReportUpdate(ReportDraft):
    revision: Revision  # GET에서 받은 버전이 현재 버전과 다르면 409.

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
    page_size: Annotated[StrictInt, Field(ge=1,le=100)]

class CategorySummary(Contract):
    category_code: Category
    report_count: Annotated[StrictInt, Field(ge=0)]
    fresh_count: Annotated[StrictInt, Field(ge=0)]

class ReportSummary(Contract):
    rows: list[CategorySummary]

class Deleted(Contract):
    report_id: ReportId
    deleted: Literal[True]

# 아래 라우트는 Day33의 동일한 CRUD 진입점이다.
# 오류 응답: {"error":{"code":"REPORT_CONFLICT","message":"...","details":{"reason":"revision_conflict","retryable":false}}}
# 422 입력 오류, 403 쓰기 범위/Origin, 404 미존재, 409 오래된 revision/유형 변경.
# 신규 등록과 PUT은 title의 실습용 prefix를 서버에서 관리한다.
# 등록 이후 category_code는 변경하지 않는다. editable=false인 기존 보고서는 조회만 한다.
def guard_origin(request: Request):
    origin=request.headers.get('origin')
    if origin is not None and origin != f'{request.url.scheme}://{request.url.netloc}':
        raise ServiceError('WRITE_SCOPE_DENIED','origin_mismatch')

router=APIRouter(prefix='/api/v1/reports',tags=['reports'])
Rid=Annotated[int,Path(ge=1,le=9007199254740991)]

def service(request):
    # CRUD는 GPU/LLM을 불필요하게 요구하지 않는다.
    return request.app.state.get_runtime().reports

@router.get('/summary',response_model=ReportSummary)
def summary(request:Request):
    return service(request).summary()

@router.get('',response_model=ReportList)
def list_reports(request:Request,category_code:Category|None=None,
                 keyword:Annotated[str|None,Query(max_length=100)]=None,
                 page:Annotated[int,Query(ge=1,le=100000)]=1,
                 page_size:Annotated[int,Query(ge=1,le=100)]=20):
    return service(request).list(category_code,keyword.strip() or None if keyword else None,page,page_size)

@router.get('/{report_id}',response_model=ReportDetail)
def get_report(report_id:Rid,request:Request):
    return service(request).get(report_id)

@router.post('',response_model=ReportDetail,status_code=201)
def create_report(body:ReportDraft,request:Request):
    guard_origin(request)
    return service(request).create(body)

@router.put('/{report_id}',response_model=ReportDetail)
def update_report(report_id:Rid,body:ReportUpdate,request:Request):
    guard_origin(request)
    return service(request).update(report_id,body)

@router.delete('/{report_id}',response_model=Deleted)
def delete_report(report_id:Rid,request:Request,
                  revision:Annotated[int,Query(ge=1,le=2147483647)]):
    guard_origin(request)
    return service(request).delete(report_id,revision)
