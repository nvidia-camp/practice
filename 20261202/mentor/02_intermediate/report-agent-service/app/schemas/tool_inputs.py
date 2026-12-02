"""모델에 노출되는 업무 인수와 서버가 주입하는 호출 ID를 분리한다."""
from typing import Annotated
from pydantic import Field, StrictInt, StringConstraints
from app.schemas.agent import Contract, Category, Query, ReportId, K

Keyword = Annotated[str, StringConstraints(strict=True, strip_whitespace=True,
                                          min_length=1, max_length=100)]

class RagInput(Contract):
    query: Query
    category_code: Category | None = None
    k: K = 3

class LookupInput(Contract):
    report_id: ReportId

class TitleSearchInput(Contract):
    keyword: Keyword
    category_code: Category | None = None
    limit: Annotated[StrictInt, Field(ge=1, le=5)] = 5

class DetailInput(Contract):
    report_id: ReportId

class CountInput(Contract):
    category_code: Category | None = None

INPUTS = {'rag_search': RagInput, 'lookup_status': LookupInput,
          'search_by_title': TitleSearchInput, 'get_report_detail': DetailInput,
          'count_reports_by_category': CountInput}
