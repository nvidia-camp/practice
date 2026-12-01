"""Day32 단계별 검증. 서버의 필수 안전 정책과 별도로 결과를 검사한다."""
from app.schemas.agent import AskResponse, RagResult, ModelAnswer
from app.services.validator import citation_ids
from tools.common import require

def sequential(out):
    # title 결과와 detail 결과의 호출 ID를 Trace에 연결한다.
    titles = [x for x in out.tool_results if x.tool == 'search_by_title' and x.data.status == 'found']
    details = [x for x in out.tool_results if x.tool == 'get_report_detail' and x.data.status == 'found']
    require(bool(titles) and bool(details), 'missing_dependency')
    # 해설 D32-A05-01: 선행 검색 첫 ID를 추출하세요.
    # 구현 이유: 선행 검색에서 확인한 첫 ID와 후속 상세 ID를 대조한다. HTTP Trace는 응답 요약이며 서버에서 Model round 검증을 별도로 수행한다.
    first_id = titles[0].data.rows[0].report_id
    # 해설 D32-A05-03: 반복 검색 대상 변경을 검사하세요.
    # 구현 이유: 선행 검색에서 확인한 첫 ID와 후속 상세 ID를 대조한다. HTTP Trace는 응답 요약이며 서버에서 Model round 검증을 별도로 수행한다.
    require(all(x.data.rows[0].report_id == first_id for x in titles), 'changed_target')
    # 해설 D32-A05-02: 후속 상세 조회의 ID를 대조하세요.
    # 구현 이유: 선행 검색에서 확인한 첫 ID와 후속 상세 ID를 대조한다. HTTP Trace는 응답 요약이며 서버에서 Model round 검증을 별도로 수행한다.
    require(all(x.data.report_id == first_id for x in details), 'wrong_detail_id')
    positions = {t.tool_call_id:i for i,t in enumerate(out.tool_trace)}
    # 해설 D32-A05-04: 응답 Trace에서 선행 결과 순서를 검사하세요. 서버는 Model 라운드도 별도로 검사합니다.
    # 구현 이유: 선행 검색에서 확인한 첫 ID와 후속 상세 ID를 대조한다. HTTP Trace는 응답 요약이며 서버에서 Model round 검증을 별도로 수행한다.
    require(positions[titles[0].tool_call_id] < min(positions[d.tool_call_id] for d in details), 'trace_order')
    return first_id

def execution_budget(meter, settings):
    summary = meter.summary()
    # 해설 D32-A06-01: Tool 호출 예약 수와 상한을 비교하세요.
    # 구현 이유: 예약 수를 기준으로 상한을 검사한다. LLM 실제 성공 횟수, Token usage, 전체 요청 deadline은 각각 다른 지표이다.
    require(summary['tool_calls'] <= settings.max_tool_calls, 'tool_budget')
    # 해설 D32-A06-02: Model 호출 예약 수와 상한을 비교하세요.
    # 구현 이유: 예약 수를 기준으로 상한을 검사한다. LLM 실제 성공 횟수, Token usage, 전체 요청 deadline은 각각 다른 지표이다.
    require(summary['model_calls'] <= settings.max_model_calls, 'model_budget')
    # 해설 D32-A06-03: 사용량 보고 수와 Model 예약 수를 비교하세요.
    # 구현 이유: 예약 수를 기준으로 상한을 검사한다. LLM 실제 성공 횟수, Token usage, 전체 요청 deadline은 각각 다른 지표이다.
    require(summary['usage_observed_calls'] <= summary['model_calls'], 'usage_contract')
    # 해설 D32-A06-04: 경과 시간의 유효성을 검사하세요.
    # 구현 이유: 예약 수를 기준으로 상한을 검사한다. LLM 실제 성공 횟수, Token usage, 전체 요청 deadline은 각각 다른 지표이다.
    require(summary['latency_ms'] >= 0, 'latency_contract')
    return summary

def verify_answer(raw, required, rid=None):
    out = AskResponse.model_validate(raw)
    # 해설 D32-A08-01: HTTP 200과 별도로 업무 완료 상태를 검사하세요.
    # 구현 이유: HTTP 200만으로 업무 완료를 인정하지 않는다. 실제 Tool과 Source ID, 결과 및 call ID의 대응을 검사한다.
    require(out.status == 'completed', 'not_completed')
    found = {x.tool for x in out.tool_trace if x.status == 'found'}
    # 해설 D32-A08-02: 필요한 Tool 실행을 검사하세요.
    # 구현 이유: HTTP 200만으로 업무 완료를 인정하지 않는다. 실제 Tool과 Source ID, 결과 및 call ID의 대응을 검사한다.
    require(required <= found and out.validation.required_tools_observed, 'required_tools')
    require({x.tool for x in out.tool_trace} <= required, 'unexpected_tool')
    ids = [x.source_id for x in out.sources]
    require(citation_ids(ModelAnswer(status=out.status, answer=out.answer, source_ids=ids), set(ids)), 'citation')
    require(all(x.source_id == f'RPT-{x.report_id}' for x in out.sources), 'source_identity')
    if 'rag_search' in required:
        # 해설 D32-A08-03: 실제 인용 보고서 ID를 검사하세요.
        # 구현 이유: HTTP 200만으로 업무 완료를 인정하지 않는다. 실제 Tool과 Source ID, 결과 및 call ID의 대응을 검사한다.
        require({x.report_id for x in out.sources} == {rid}, 'source_id')
    else:
        require(not out.sources, 'sql_sources')
    calls = {x.tool_call_id:(x.tool,x.status) for x in out.tool_trace}
    # 해설 D32-A08-04: Tool Call ID 중복 여부를 검사하세요.
    # 구현 이유: HTTP 200만으로 업무 완료를 인정하지 않는다. 실제 Tool과 Source ID, 결과 및 call ID의 대응을 검사한다.
    require(len(calls)==len(out.tool_trace), 'duplicate_trace')
    require({x.tool_call_id for x in out.tool_results} == {t.tool_call_id for t in out.tool_trace if t.tool != 'rag_search'}, 'sql_trace_coverage')
    require(out.validation.citations_match_context, 'citation_flag')
    require(len({x.tool_call_id for x in out.tool_results}) == len(out.tool_results), 'duplicate_sql_result')
    for item in out.tool_results:
        require(calls.get(item.tool_call_id)==(item.tool,item.data.status), 'sql_trace')
    if required == {'search_by_title','get_report_detail'}:
        sequential(out)
    return out
