"""Day31 lookup_status를 Category 및 Task 검증에 연결한다."""
from typing import Annotated
from langchain.tools import tool
from langchain_core.tools import InjectedToolCallId
from app.schemas.agent import ReportId
from app.schemas.tools import LookupToolInput
from app.tools.sql_common import execute_sql_tool


def make_db_tool(repo, scope, meter):
    @tool(args_schema=LookupToolInput)
    def lookup_status(report_id: ReportId, tool_call_id: Annotated[str, InjectedToolCallId]) -> str:
        """특정 보고서의 현재 index_status, revision, embedding_fresh 조회. 문서 내용 분석에는 사용하지 않는다."""
        return execute_sql_tool('lookup_status', {'report_id': report_id}, tool_call_id,
                                scope, meter, lambda a, cat: repo.lookup(a['report_id'], cat))
    lookup_status.handle_tool_error = True
    lookup_status.handle_validation_error = 'invalid_input'
    return lookup_status
