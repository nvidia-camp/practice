"""B-13/A-04/A-06: 모델의 자기신고가 아닌 Tool 실행 증거를 확인한다."""
import json,re
from pydantic import ValidationError
from app.schemas.agent import (ModelAnswer, RagResult, StatusResult, AskResponse,
    TitleResult, DetailResult, CountResult)
from app.schemas.tool_inputs import INPUTS
from app.db.repository import CATEGORIES
from app.services.task import RequestScope
from app.services.errors import ServiceError


def parse_answer(content):
    # JSON만 받는다. 형식이 잘못되면 성공으로 복구하지 않는다.
    try:
        if not isinstance(content,str):
            raise ValueError()
        return ModelAnswer.model_validate_json(content)
    except (ValidationError,ValueError,TypeError):
        raise ServiceError('OUTPUT_CONTRACT_ERROR','invalid_model_json',
                           diagnostic={'content_type':type(content).__name__}) from None

def citation_ids(answer, allowed):

    inline=set(re.findall(r'RPT-\d+',answer.answer))
    stated=set(answer.source_ids)
    return (len(stated)==len(answer.source_ids) and inline==stated and stated<=set(allowed)
            and all(re.fullmatch(r'RPT-[1-9][0-9]*',x) for x in stated))

def citation_diagnostic(answer, allowed):
    """출처 검사 실패 시 비교 결과만 설명한다. 원문과 출처 값은 출력하지 않는다."""
    inline = set(re.findall(r'RPT-\d+', answer.answer))
    stated = set(answer.source_ids)
    return {'model_status': answer.status, 'inline_count': len(inline),
            'declared_count': len(answer.source_ids), 'allowed_count': len(allowed),
            'inline_matches_declared': inline == stated,
            'declared_subset_of_allowed': stated <= set(allowed),
            'duplicate_free': len(stated) == len(answer.source_ids),
            'source_id_format_valid': all(re.fullmatch(r'RPT-[1-9][0-9]*', x) for x in stated)}


def check_tool_output(name,result):
    try:
        if name=='rag_search':
            obj=RagResult.model_validate(result)
            ids={s.source_id for s in obj.sources}
            if len(ids)!=len(obj.sources) or any(s.source_id!=f'RPT-{s.report_id}' for s in obj.sources):
                raise ValueError()
            if obj.status=='found' and (not ids or set(re.findall(r'RPT-\d+',obj.answer))!=ids):
                raise ValueError()
            if obj.status!='found' and (ids or re.search(r'RPT-\d+',obj.answer)):
                raise ValueError()
        elif name=='lookup_status':
            obj=StatusResult.model_validate(result)
            fields=[obj.category_code,obj.index_status,obj.revision,obj.embedding_fresh]
            if (obj.status=='found' and any(x is None for x in fields)) or (obj.status!='found' and any(x is not None for x in fields)):
                raise ValueError()
        elif name == 'search_by_title':
            obj = TitleResult.model_validate(result)
            ids = [r.report_id for r in obj.rows]
            if ((obj.status == 'found') != bool(ids) or len(ids) > 5
                    or ids != sorted(set(ids))):
                raise ValueError()
        elif name == 'get_report_detail':
            obj = DetailResult.model_validate(result)
            if (obj.status == 'found') != (obj.row is not None):
                raise ValueError()
            if obj.row is not None and obj.row.report_id != obj.report_id:
                raise ValueError()
        elif name == 'count_reports_by_category':
            obj = CountResult.model_validate(result)
            codes = [r.category_code for r in obj.rows]
            if not codes or codes != sorted(set(codes)):
                raise ValueError()
        else:
            raise ValueError()
        return obj.model_dump(exclude_none=True)
    except (ValidationError,ValueError,TypeError):
        raise ServiceError('TOOL_CONTRACT_ERROR','invalid_tool_output') from None


def check_sql_scope(name, result, args, category):
    """정형 DB 결과의 ID·Category·결과 범위가 실행 인수와 일치하는지 검사."""
    if name in ('lookup_status','get_report_detail'):
        if result['report_id'] != args['report_id']:
            raise ServiceError('TOOL_CONTRACT_ERROR','wrong_report_id')
        if result['status'] == 'found':
            row = result if name == 'lookup_status' else result['row']
            if category is not None and row['category_code'] != category:
                raise ServiceError('TOOL_CONTRACT_ERROR','category_scope')
    elif name == 'search_by_title':
        if result['keyword'] != args['keyword'] or len(result['rows']) > args['limit']:
            raise ServiceError('TOOL_CONTRACT_ERROR','title_scope')
        if category is not None and any(r['category_code'] != category for r in result['rows']):
            raise ServiceError('TOOL_CONTRACT_ERROR','category_scope')
    elif name == 'count_reports_by_category':
        expected = {category} if category is not None else CATEGORIES
        if {r['category_code'] for r in result['rows']} != expected:
            raise ServiceError('TOOL_CONTRACT_ERROR','count_scope')


def trace_from_messages(messages, ledger):
    """Tool 요청, 메시지, 서버 실행 결과를 call ID로 대조. 모델 자기신고는 증거가 아니다."""
    requested = {}; seen = set(); traces = []; observed = []; round_no = 0
    for msg in messages:
        if getattr(msg,'type',None) == 'ai':
            if set(requested) - seen:
                raise ServiceError('TOOL_CONTRACT_ERROR','unreturned_tool')
            round_no += 1
            if getattr(msg,'invalid_tool_calls',[]):
                raise ServiceError('TOOL_CONTRACT_ERROR','invalid_tool_call')
            for call in getattr(msg,'tool_calls',[]):
                cid = call.get('id')
                if not cid or cid in requested:
                    raise ServiceError('TOOL_CONTRACT_ERROR','duplicate_call_id')
                requested[cid] = (round_no, call)
        elif getattr(msg,'type',None) == 'tool':
            cid = msg.tool_call_id
            if cid in seen or cid not in requested:
                raise ServiceError('TOOL_CONTRACT_ERROR','unmatched_call_id')
            seen.add(cid)
            entry = ledger.get(cid)
            if entry is None:
                # Schema/Task 거절은 성공한 SQL 실행이 아니다.
                if getattr(msg,'status',None) == 'error':
                    continue
                raise ServiceError('TOOL_CONTRACT_ERROR','missing_execution')
            call_round, call = requested[cid]
            try:
                result = json.loads(msg.content) if isinstance(msg.content,str) else None
                args = INPUTS[entry['name']].model_validate(call['args']).model_dump()
                if (getattr(msg,'status',None) == 'error' or entry['name'] != call['name']
                        or entry['name'] != getattr(msg,'name',None) or result != entry['result']
                        or args != entry['args']['requested']):
                    raise ValueError()
            except (ValueError, TypeError, KeyError, ValidationError):
                raise ServiceError('TOOL_CONTRACT_ERROR','message_execution_mismatch') from None
            traces.append({'tool_call_id':cid,'tool':entry['name'],'status':result['status']})
            observed.append({'call_id':cid, 'round':call_round, **entry})
    if set(ledger)-seen or set(requested)-seen:
        raise ServiceError('TOOL_CONTRACT_ERROR','unreturned_tool')
    return traces, observed


# [Service → API → Browser] Ledger의 검증된 RAG와 SQL 결과를 구분하여 API 응답을 구성한다.
# incomplete/insufficient_evidence도 HTTP 200일 수 있다. SQL 정형 값은 실제 조회 결과로 서버에서 구성한다.
def finalize(request_id, spec, answer, traces, observed, latency_ms, category=None):
    # 실제 RAG 결과만 허용한다. SQL 결과는 별도 구조화 데이터로 반환한다.
    required = spec.required
    scope = RequestScope(spec, category)
    scope.refresh(observed)
    first_round = next((e['round'] for e in observed if e['name'] == 'search_by_title'
                        and e['result']['status'] == 'found'), None)
    allowed = {}; rag_answers = []; sql_results = []; found = set(); executed = set()
    status_ids = set(); detail_ids = set(); sql_lines = []
    for entry in observed:
        name, result = entry['name'], entry['result']
        args = entry['args']['requested']
        if (spec.first_detail and name == 'get_report_detail' and
                (first_round is None or entry['round'] <= first_round)):
            raise ServiceError('TOOL_CONTRACT_ERROR','dependency_order')
        if not scope.allows(name,args):
            raise ServiceError('TOOL_CONTRACT_ERROR','task_scope')
        if name == 'rag_search':
            if result['status'] == 'found':
                for s in result['sources']:
                    if ((category is not None and s['category_code'] != category)
                            or (spec.ids and s['report_id'] not in spec.ids)):
                        raise ServiceError('TOOL_CONTRACT_ERROR','source_scope')
                    # 다른 revision의 같은 ID를 하나의 증거처럼 합치지 않는다.
                    if s['source_id'] in allowed and allowed[s['source_id']] != s:
                        raise ServiceError('TOOL_CONTRACT_ERROR','source_changed')
                    allowed[s['source_id']] = s
                rag_answers.append(result['answer'])
        else:
            check_sql_scope(name,result,args,category)
            sql_results.append({'tool':name,'tool_call_id':entry['call_id'],'data':result})
            if result['status'] == 'found':
                if name == 'lookup_status':
                    status_ids.add(result['report_id'])
                    sql_lines.append(f"보고서 {result['report_id']}: index_status={result['index_status']}, "
                                     f"revision={result['revision']}, embedding_fresh={str(result['embedding_fresh']).lower()}")
                elif name == 'get_report_detail':
                    detail_ids.add(result['report_id'])
                    row = result['row']
                    sql_lines.append(f"보고서 {row['report_id']} 상세 정보: tool_results의 본문 preview 확인"
                                     + (' (잘림)' if row['truncated'] else ''))
                elif name == 'search_by_title':
                    sql_lines.append(f"제목 검색: {len(result['rows'])}건 반환 (최대 {args['limit']}건)")
                elif name == 'count_reports_by_category':
                    sql_lines.extend(f"{r['category_code']}: {r['report_count']}건" for r in result['rows'])
        if result['status'] in ('found','not_found'): executed.add(name)
        if result['status'] == 'found': found.add(name)
    if not citation_ids(answer,allowed):
        raise ServiceError('OUTPUT_CONTRACT_ERROR','agent_citation',
                           diagnostic=citation_diagnostic(answer,allowed))
    # RAG 결과가 필요할 때 모델의 최종 인용이 실제 요구 ID를 포함하는지 검사한다.
    cited_ids = {allowed[x]['report_id'] for x in answer.source_ids}
    rag_ok = ('rag_search' not in required or (bool(answer.source_ids) and spec.ids <= cited_ids))
    status_ok = 'lookup_status' not in required or spec.ids <= status_ids
    detail_ok = ('get_report_detail' not in required or
                 (scope.first_id in detail_ids if spec.first_detail else spec.ids <= detail_ids))
    tools_ok = required <= executed
    complete = required <= found and rag_ok and status_ok and detail_ok
    if any(e['result']['status'] == 'error' for e in observed):
        state = 'incomplete'
    elif answer.status == 'completed' and complete:
        state = 'completed'
    elif tools_ok and not (found & required):
        state = 'insufficient_evidence'
    elif (spec.first_detail and 'search_by_title' in executed and 'search_by_title' not in found):
        # 첫 번째 ID 자체가 없으므로 상세 조회할 수 없다.
        state = 'insufficient_evidence'
    else:
        state = 'incomplete'
    # 답변의 정형 사실값은 서버가 구성한다. 최종 LLM의 수치/원문 주장을 복사하지 않는다.
    text = '\n\n'.join(dict.fromkeys(rag_answers + sql_lines))
    if state != 'completed':
        text = ('조건에 맞는 조회 결과 또는 근거가 없습니다.' if state == 'insufficient_evidence'
                else '필요한 Tool 결과 또는 근거가 충분히 확인되지 않았습니다.')
    # 반환하는 RAG 답변 자체의 인용을 Source 목록과 일치시킨다.
    if state == 'completed' and set(re.findall(r'RPT-\d+',text)) != set(allowed):
        raise ServiceError('OUTPUT_CONTRACT_ERROR','returned_citation')
    # RAG의 Citation 출처만 sources로 제공. SQL의 확인된 값은 tool_results로 제공하며 UI는 부분 결과를 구분해야 한다.
    sources = [allowed[x] for x in sorted(allowed)] if state == 'completed' else []
    return AskResponse(request_id=request_id,status=state,answer=text,sources=sources,
        tool_trace=traces,tool_results=sql_results,
        validation={'citations_match_context':True,'required_tools_observed':tools_ok},
        latency_ms=float(latency_ms)).model_dump()
