from typing import Annotated
from langchain.tools import tool
from langchain_core.tools import InjectedToolCallId
from app.schemas.agent import Category
from app.schemas.tools import CountToolInput
from app.tools.sql_common import execute_sql_tool


# [Agent → SQL] DB 집계 수치를 반환. 0도 정상 수치이며 GPU/LLM을 Tool 내부에서 호출하지 않는다.
def make_category_count_tool(repo, scope, meter):
    @tool(args_schema=CountToolInput)
    def count_reports_by_category(tool_call_id: Annotated[str, InjectedToolCallId],
                                  category_code: Category | None = None) -> str:
        """등록 보고서의 Category별 건수를 집계한다. 0건인 유형도 포함한다. API Category 범위를 따른다. Vector 수가 아니다."""
        return execute_sql_tool('count_reports_by_category', {'category_code': category_code},
                                tool_call_id, scope, meter,
                                lambda a, cat: repo.count_reports_by_category(cat))
    count_reports_by_category.handle_tool_error = True
    count_reports_by_category.handle_validation_error = 'invalid_input'
    return count_reports_by_category
