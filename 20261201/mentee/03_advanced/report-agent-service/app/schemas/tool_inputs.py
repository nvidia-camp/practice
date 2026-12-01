"""모델에 노출되는 업무 인수와 서버가 주입하는 호출 ID를 분리한다."""
from tools.todo import todo as __todo__
from typing import Annotated
from pydantic import Field, StrictInt, StringConstraints
from app.schemas.agent import Contract, Category, Query, ReportId, K

Keyword = Annotated[str, StringConstraints(strict=True, strip_whitespace=True,
                                          # TODO D32-A02-04: 검색어 최대 길이를 지정하세요.
                                          min_length=1, max_length=__todo__("UNIMPLEMENTED_D32-A02-04"))]

class RagInput(Contract):
    query: Query
    category_code: Category | None = None
    k: K = 3

class LookupInput(Contract):
    report_id: ReportId

class TitleSearchInput(Contract):
    # TODO D32-A02-01: 제목 검색어의 제한 타입을 지정하세요.
    keyword: __todo__("UNIMPLEMENTED_D32-A02-01")
    category_code: Category | None = None
    # TODO D32-A02-03: 제목 조회 최대 건수를 제한하세요.
    limit: Annotated[StrictInt, Field(ge=1, le=__todo__("UNIMPLEMENTED_D32-A02-03"))] = 5

class DetailInput(Contract):
    # TODO D32-A02-02: 상세 조회 ID 타입을 지정하세요.
    report_id: __todo__("UNIMPLEMENTED_D32-A02-02")

class CountInput(Contract):
    category_code: Category | None = None

INPUTS = {'rag_search': RagInput, 'lookup_status': LookupInput,
          'search_by_title': TitleSearchInput, 'get_report_detail': DetailInput,
          'count_reports_by_category': CountInput}
