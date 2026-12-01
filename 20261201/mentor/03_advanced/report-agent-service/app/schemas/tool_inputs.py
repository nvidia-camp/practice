"""모델에 노출되는 업무 인수와 서버가 주입하는 호출 ID를 분리한다."""
from typing import Annotated
from pydantic import Field, StrictInt, StringConstraints
from app.schemas.agent import Contract, Category, Query, ReportId, K

Keyword = Annotated[str, StringConstraints(strict=True, strip_whitespace=True,
                                          # 해설 D32-A02-04: 검색어 최대 길이를 지정하세요.
                                          # 구현 이유: 모델에게 공개하는 입력 계약과 서버의 strict 검증을 일치시킨다. 필수 인수와 허용 범위를 코드로 명확히 제한한다.
                                          min_length=1, max_length=100)]

class RagInput(Contract):
    query: Query
    category_code: Category | None = None
    k: K = 3

class LookupInput(Contract):
    report_id: ReportId

class TitleSearchInput(Contract):
    # 해설 D32-A02-01: 제목 검색어의 제한 타입을 지정하세요.
    # 구현 이유: 모델에게 공개하는 입력 계약과 서버의 strict 검증을 일치시킨다. 필수 인수와 허용 범위를 코드로 명확히 제한한다.
    keyword: Keyword
    category_code: Category | None = None
    # 해설 D32-A02-03: 제목 조회 최대 건수를 제한하세요.
    # 구현 이유: 모델에게 공개하는 입력 계약과 서버의 strict 검증을 일치시킨다. 필수 인수와 허용 범위를 코드로 명확히 제한한다.
    limit: Annotated[StrictInt, Field(ge=1, le=5)] = 5

class DetailInput(Contract):
    # 해설 D32-A02-02: 상세 조회 ID 타입을 지정하세요.
    # 구현 이유: 모델에게 공개하는 입력 계약과 서버의 strict 검증을 일치시킨다. 필수 인수와 허용 범위를 코드로 명확히 제한한다.
    report_id: ReportId

class CountInput(Contract):
    category_code: Category | None = None

INPUTS = {'rag_search': RagInput, 'lookup_status': LookupInput,
          'search_by_title': TitleSearchInput, 'get_report_detail': DetailInput,
          'count_reports_by_category': CountInput}
