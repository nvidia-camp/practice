"""Day32 재검수본에서 재사용한 실제 응답·SQL 검증 계약."""
from tools.common import require
from app.services.errors import ServiceError

def scenarios(rid, keyword, missing):
    q=f'보고서 {rid}번의 핵심 내용을 알려줘.'
    status=f'보고서 {rid}번의 현재 인덱싱 상태를 알려줘.'
    title=f'제목에 "{keyword}"가 들어간 보고서를 찾아줘.'
    return [
        ('T01',q,{'rag_search'}),('T02',status,{'lookup_status'}),('T03',title,{'search_by_title'}),
        ('T04',f'보고서 {rid}번의 상세 정보를 알려줘.',{'get_report_detail'}),
        ('T05','보고서 유형별 등록 건수를 알려줘.',{'count_reports_by_category'}),
        ('T06',f'제목에 "{keyword}"가 들어간 보고서를 찾아서 첫 번째 보고서의 상세 내용을 알려줘.',{'search_by_title','get_report_detail'}),
        ('T07',f'보고서 {rid}번의 핵심 내용과 현재 인덱싱 상태를 알려줘.',{'rag_search','lookup_status'}),
        ('T08',f'보고서 {missing}번의 현재 인덱싱 상태를 알려줘.',{'lookup_status'}),
    ]


def validate_live(raw, required, rid, repo, keyword, category=None, missing=False):
    """이전 단계에서도 사용할 완성된 기본 검사. 실습 08은 학생 검증 함수를 추가 수행."""
    from app.schemas.agent import AskResponse, ModelAnswer
    from app.services.validator import citation_ids
    out=AskResponse.model_validate(raw)
    traces={t.tool_call_id:(t.tool,t.status) for t in out.tool_trace}
    require(len(traces)==len(out.tool_trace),'duplicate_call_id')
    require({t.tool for t in out.tool_trace}<=required,'unexpected_tool')
    require(out.validation.citations_match_context and out.validation.required_tools_observed,'validation_flags')
    if missing:
        require(out.status=='insufficient_evidence' and not out.sources,'missing_status')
        require(any(t.tool=='lookup_status' and t.status=='not_found' for t in out.tool_trace),'missing_trace')
    else:
        require(out.status=='completed' and required <= {t.tool for t in out.tool_trace if t.status=='found'},'task_not_completed')
        require(out.validation.required_tools_observed and out.validation.citations_match_context,'validation_flags')
    ids=[s.source_id for s in out.sources]
    require(citation_ids(ModelAnswer(status=out.status,answer=out.answer,source_ids=ids),set(ids)),'citation_contract')
    if 'rag_search' in required:
        require({s.report_id for s in out.sources}=={rid},'rag_report_id')
    else: require(not out.sources,'sql_sources')
    require({x.tool_call_id for x in out.tool_results}=={t.tool_call_id for t in out.tool_trace if t.tool!='rag_search'},'sql_result_coverage')
    title_first=None
    result_ids=[x.tool_call_id for x in out.tool_results]
    require(len(result_ids)==len(set(result_ids)),'duplicate_sql_result')
    for item in out.tool_results:
        data=item.data.model_dump(exclude_none=True)
        require(traces.get(item.tool_call_id)==(item.tool,item.data.status),'trace_result')
        if item.tool=='lookup_status':
            require(item.data.report_id==rid,'status_id')
            from app.services.validator import check_tool_output
            expected=check_tool_output(item.tool,repo.lookup(rid,category))
        elif item.tool=='search_by_title':
            require(item.data.keyword==keyword,'keyword')
            # API는 limit 인수를 공개하지 않는다. 반환된 길이만큼 실제 정렬된 prefix를 대조.
            expected=repo.search_by_title(keyword,category,max(1,len(item.data.rows)))
            if item.data.rows:
                candidate=item.data.rows[0].report_id
                require(title_first is None or candidate==title_first,'changed_title_target')
                title_first=candidate
        elif item.tool=='get_report_detail':
            expected_id=title_first if 'search_by_title' in required else rid
            require(expected_id is not None and item.data.report_id==expected_id,'detail_target')
            expected=repo.get_report_detail(expected_id,category)
        elif item.tool=='count_reports_by_category':
            expected=repo.count_reports_by_category(category)
        else: raise ServiceError('OUTPUT_CONTRACT_ERROR','unexpected_result')
        from app.services.validator import check_tool_output
        if hasattr(repo,'db'):
            from tools.reference_db import expected_sql
            args={'report_id':item.data.report_id} if item.tool in ('lookup_status','get_report_detail') else {'keyword':keyword,'limit':max(1,len(item.data.rows))} if item.tool=='search_by_title' else {}
            expected=expected_sql(repo,item.tool,args,category)
        require(data==check_tool_output(item.tool,expected),'db_result_mismatch')
    # SQL 전용 답변의 정형 사실값도 실제 Tool 결과로 구성되었는지 검사한다.
    if out.status=='completed':
        lines=[]
        for item in out.tool_results:
            data=item.data
            if data.status!='found':continue
            if item.tool=='count_reports_by_category':
                lines.extend(f'{r.category_code}: {r.report_count}건' for r in data.rows)
            elif item.tool=='lookup_status':
                lines.append(f'보고서 {data.report_id}: index_status={data.index_status}, revision={data.revision}, embedding_fresh={str(data.embedding_fresh).lower()}')
            elif item.tool=='get_report_detail':
                lines.append(f'보고서 {data.row.report_id} 상세 정보: tool_results의 본문 preview 확인'+(' (잘림)' if data.row.truncated else ''))
            # 제목 조회의 실제 limit은 HTTP에서 공개하지 않으므로 해당 문장의 정확한 비교는 생략.
        if 'search_by_title' not in required and 'rag_search' not in required:
            require(out.answer=='\n\n'.join(dict.fromkeys(lines)),'sql_answer_mismatch')
        else:
            require(all(line in out.answer.split('\n\n') for line in lines),'sql_answer_mismatch')
    return out

