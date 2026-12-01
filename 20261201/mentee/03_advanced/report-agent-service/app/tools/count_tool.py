from tools.todo import todo as __todo__
from typing import Annotated
from langchain.tools import tool
from langchain_core.tools import InjectedToolCallId
from app.schemas.agent import Category
from app.schemas.tools import CountToolInput
from app.tools.sql_common import execute_sql_tool


def make_category_count_tool(repo, scope, meter):
    @tool(args_schema=CountToolInput)
    def count_reports_by_category(tool_call_id: Annotated[str, InjectedToolCallId],
                                  category_code: Category | None = None) -> str:
        """등록 보고서의 Category별 건수를 집계한다. 0건인 유형도 포함한다. API Category 범위를 따른다. Vector 수가 아니다."""
        return execute_sql_tool('count_reports_by_category', {'category_code': category_code},
                                tool_call_id, scope, meter,
                                # TODO D32-A03-03: API Category를 집계 함수에 전달하세요.
                                lambda a, cat: repo.count_reports_by_category(__todo__("UNIMPLEMENTED_D32-A03-03")))
    count_reports_by_category.handle_tool_error = True
    count_reports_by_category.handle_validation_error = 'invalid_input'
    return count_reports_by_category
