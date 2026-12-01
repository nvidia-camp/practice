"""Day32 단계별 검증. 서버의 필수 안전 정책과 별도로 결과를 검사한다."""
from tools.todo import todo as __todo__
from app.schemas.agent import AskResponse, RagResult, ModelAnswer
from app.services.validator import citation_ids
from tools.common import require

def sequential(out):
    # title 결과와 detail 결과의 호출 ID를 Trace에 연결한다.
    titles = [x for x in out.tool_results if x.tool == 'search_by_title' and x.data.status == 'found']
    details = [x for x in out.tool_results if x.tool == 'get_report_detail' and x.data.status == 'found']
    require(bool(titles) and bool(details), 'missing_dependency')
    # TODO D32-A05-01: 선행 검색 첫 ID를 추출하세요.
    first_id = __todo__("UNIMPLEMENTED_D32-A05-01")
    # TODO D32-A05-03: 반복 검색 대상 변경을 검사하세요.
    require(all(__todo__("UNIMPLEMENTED_D32-A05-03") for x in titles), 'changed_target')
    # TODO D32-A05-02: 후속 상세 조회의 ID를 대조하세요.
    require(all(__todo__("UNIMPLEMENTED_D32-A05-02") for x in details), 'wrong_detail_id')
    positions = {t.tool_call_id:i for i,t in enumerate(out.tool_trace)}
    # TODO D32-A05-04: 응답 Trace에서 선행 결과 순서를 검사하세요. 서버는 Model 라운드도 별도로 검사합니다.
    require(__todo__("UNIMPLEMENTED_D32-A05-04"), 'trace_order')
    return first_id

def execution_budget(meter, settings):
    summary = meter.summary()
    # TODO D32-A06-01: Tool 호출 예약 수와 상한을 비교하세요.
    require(__todo__("UNIMPLEMENTED_D32-A06-01"), 'tool_budget')
    # TODO D32-A06-02: Model 호출 예약 수와 상한을 비교하세요.
    require(__todo__("UNIMPLEMENTED_D32-A06-02"), 'model_budget')
    # TODO D32-A06-03: 사용량 보고 수와 Model 예약 수를 비교하세요.
    require(__todo__("UNIMPLEMENTED_D32-A06-03"), 'usage_contract')
    # TODO D32-A06-04: 경과 시간의 유효성을 검사하세요.
    require(__todo__("UNIMPLEMENTED_D32-A06-04"), 'latency_contract')
    return summary

def verify_answer(raw, required, rid=None):
    out = AskResponse.model_validate(raw)
    # TODO D32-A08-01: HTTP 200과 별도로 업무 완료 상태를 검사하세요.
    require(__todo__("UNIMPLEMENTED_D32-A08-01"), 'not_completed')
    found = {x.tool for x in out.tool_trace if x.status == 'found'}
    # TODO D32-A08-02: 필요한 Tool 실행을 검사하세요.
    require(__todo__("UNIMPLEMENTED_D32-A08-02"), 'required_tools')
    require({x.tool for x in out.tool_trace} <= required, 'unexpected_tool')
    ids = [x.source_id for x in out.sources]
    require(citation_ids(ModelAnswer(status=out.status, answer=out.answer, source_ids=ids), set(ids)), 'citation')
    require(all(x.source_id == f'RPT-{x.report_id}' for x in out.sources), 'source_identity')
    if 'rag_search' in required:
        # TODO D32-A08-03: 실제 인용 보고서 ID를 검사하세요.
        require(__todo__("UNIMPLEMENTED_D32-A08-03"), 'source_id')
    else:
        require(not out.sources, 'sql_sources')
    calls = {x.tool_call_id:(x.tool,x.status) for x in out.tool_trace}
    # TODO D32-A08-04: Tool Call ID 중복 여부를 검사하세요.
    require(__todo__("UNIMPLEMENTED_D32-A08-04"), 'duplicate_trace')
    require({x.tool_call_id for x in out.tool_results} == {t.tool_call_id for t in out.tool_trace if t.tool != 'rag_search'}, 'sql_trace_coverage')
    require(out.validation.citations_match_context, 'citation_flag')
    require(len({x.tool_call_id for x in out.tool_results}) == len(out.tool_results), 'duplicate_sql_result')
    for item in out.tool_results:
        require(calls.get(item.tool_call_id)==(item.tool,item.data.status), 'sql_trace')
    if required == {'search_by_title','get_report_detail'}:
        sequential(out)
    return out
