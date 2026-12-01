from typing import Annotated
from langchain.tools import tool
from langchain_core.tools import InjectedToolCallId
from app.schemas.agent import ReportId
from app.schemas.tools import DetailToolInput
from app.tools.sql_common import execute_sql_tool


def make_report_detail_tool(repo, scope, meter):
    @tool(args_schema=DetailToolInput)
    def get_report_detail(report_id: ReportId, tool_call_id: Annotated[str, InjectedToolCallId]) -> str:
        """사용자가 지정하거나 제목 검색 결과로 확인한 보고서 ID의 상세 정보와 본문 preview(최대 3000자)를 조회한다. 요약이 아니다."""
        return execute_sql_tool('get_report_detail', {'report_id': report_id}, tool_call_id,
                                # 해설 D32-B03-02: 상세 조회 ID를 전달하세요.
                                # 구현 이유: Tool Factory는 공통 실행 경계를 통해 검증된 요청 값을 Repository에 전달한다. 모델이 생성한 임의 SQL이 아니라 고정 SELECT와 bind parameter를 사용한다.
                                scope, meter, lambda a, cat: repo.get_report_detail(a['report_id'], cat))
    get_report_detail.handle_tool_error = True
    get_report_detail.handle_validation_error = 'invalid_input'
    return get_report_detail
