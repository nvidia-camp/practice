from typing import Annotated
from langchain.tools import tool
from langchain_core.tools import InjectedToolCallId
from app.schemas.agent import ReportId
from app.schemas.tools import DetailToolInput
from app.tools.sql_common import execute_sql_tool


# [Agent → SQL] 명시 ID 또는 앞선 검색에서 검증된 ID로 상세 조회. 전체 본문이 아닌 Preview 계약.
def make_report_detail_tool(repo, scope, meter):
    @tool(args_schema=DetailToolInput)
    def get_report_detail(report_id: ReportId, tool_call_id: Annotated[str, InjectedToolCallId]) -> str:
        """사용자가 지정하거나 제목 검색 결과로 확인한 보고서 ID의 상세 정보와 본문 preview(최대 3000자)를 조회한다. 요약이 아니다."""
        return execute_sql_tool('get_report_detail', {'report_id': report_id}, tool_call_id,
                                scope, meter, lambda a, cat: repo.get_report_detail(a['report_id'], cat))
    get_report_detail.handle_tool_error = True
    get_report_detail.handle_validation_error = 'invalid_input'
    return get_report_detail
