from tools.todo import todo as __todo__
from typing import Annotated
from langchain.tools import tool
from langchain_core.tools import InjectedToolCallId
from app.schemas.agent import Category, K
from app.schemas.tools import Keyword, TitleToolInput
from app.tools.sql_common import execute_sql_tool


def make_title_search_tool(repo, scope, meter):
    @tool(args_schema=TitleToolInput)
    def search_by_title(keyword: Keyword, tool_call_id: Annotated[str, InjectedToolCallId],
                        category_code: Category | None = None, limit: K = 5) -> str:
        """사용자가 명시한 제목 포함 문자열을 검색한다. 최대 5건, report_id 오름차순. 의미 검색이나 본문 요약용이 아니다."""
        return execute_sql_tool('search_by_title', {'keyword': keyword,
            'category_code': category_code, 'limit': limit}, tool_call_id, scope, meter,
            # TODO D32-B03-01: 제목 검색의 조회 상한을 전달하세요.
            lambda a, cat: repo.search_by_title(a['keyword'], cat, __todo__("UNIMPLEMENTED_D32-B03-01")))
    search_by_title.handle_tool_error = True
    search_by_title.handle_validation_error = 'invalid_input'
    return search_by_title
