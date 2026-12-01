"""Day32 순차 실행기: fixture와 실제 호출을 구분하며 skip은 미완료."""
import argparse, json, os, subprocess, sys, tempfile
from pathlib import Path
import xml.etree.ElementTree as ET
from tools.common import ROOT, OUTPUT, check_todos, save, require, safe_error
from app.services.errors import ServiceError


def offline(lab):
    files=sorted((ROOT/'tests').glob(f'test_{lab:02d}*.py'))
    require(bool(files),'missing_tests')
    with tempfile.TemporaryDirectory() as d:
        report=Path(d)/'pytest.xml'
        code=subprocess.run([sys.executable,'-m','pytest','-q','-ra','--junitxml',str(report),*map(str,files)],cwd=ROOT).returncode
        require(report.exists(),'no_pytest_report')
        root=ET.parse(report).getroot()
        suites=[root] if root.tag=='testsuite' else root.findall('testsuite')
        stats={k:sum(int(s.get(k,0)) for s in suites) for k in ('tests','errors','failures','skipped')}
        passed=stats['tests']-stats['errors']-stats['failures']-stats['skipped']
        return {'mode':'fixture_tests','status':'passed' if code==0 and passed>0 and not stats['skipped'] else 'incomplete' if code in (0,5) and not stats['errors'] and not stats['failures'] else 'failed','passed':passed,**stats}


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
    require(out.validation.citations_match_context, 'citation_flag')
    require(out.validation.required_tools_observed, 'required_tools_not_observed')
    if missing:
        require(out.status=='insufficient_evidence' and not out.sources,'missing_status')
        require(any(t.tool=='lookup_status' and t.status=='not_found' for t in out.tool_trace),'missing_trace')
    else:
        require(out.status=='completed' and required <= {t.tool for t in out.tool_trace if t.status=='found'},'task_not_completed')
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


def live(lab,a):
    require(lab!=2 and lab!=6,'fixture_only_lab')
    if lab in (1,4,5,7,8): require(a.allow_paid_llm,'paid_llm_opt_in_required')
    from dotenv import load_dotenv
    load_dotenv(ROOT/'.env',override=False)
    if lab==1:
        from tools.check_environment import inspect_environment
        from tools.check_report_db import check_ids
        from app.core.settings import load_settings
        from app.db.connection import Database
        from app.db.repository import Repository
        save('environment.json',inspect_environment())
        db=Database(load_settings())
        try:
            repo=Repository(db);checked=check_ids(repo,a.report_id,a.missing_id)
            save('report_check.json',checked)
            require(checked['eligible'] and checked['missing_id_confirmed'],'report_ids')
            # Day32 SQL TODO를 아직 완성하지 않아도 실습 01은 실행 가능하다.
            from sqlalchemy import text
            with db.read() as conn:
                exists=conn.execute(text('SELECT EXISTS (SELECT 1 FROM public.report_read_view WHERE strpos(lower(title), lower(:keyword)) > 0)'),{'keyword':a.keyword}).scalar_one()
            require(bool(exists),'keyword_no_match')
            baseline=OUTPUT/'db_before.json'
            if not baseline.exists() or a.reset_baseline: save('db_before.json',repo.snapshot())
        finally: db.close()
        base=ROOT.parents[1]/'baseline_day31'
        require((base/'tools/baseline_live.py').is_file(),'missing_baseline')
        result=subprocess.run([sys.executable,'-m','tools.baseline_live','--report-id',str(a.report_id),'--output',str(OUTPUT/'baseline_day31.json')],cwd=base)
        require(result.returncode==0,'day31_baseline_failed')
        return {'mode':'live_day31_baseline','status':'passed','file':'outputs/baseline_day31.json'}
    from app.core.settings import load_settings
    from app.db.connection import Database
    from app.db.repository import Repository
    from app.services.metrics import Meter
    from app.services.task import task_spec, RequestScope
    from app.schemas.agent import AskRequest
    settings=load_settings(); db=Database(settings);repo=Repository(db)
    rows=[]
    try:
        from tools.check_report_db import check_ids
        checked=check_ids(repo,a.report_id,a.missing_id)
        require(checked['eligible'] and checked['missing_id_confirmed'],'report_ids')
        require(bool(repo.search_by_title(a.keyword,None,5)['rows']),'keyword_no_match')
        cases=scenarios(a.report_id,a.keyword,a.missing_id)
        if lab==3:
            from app.tools.title_tool import make_title_search_tool
            from app.tools.detail_tool import make_report_detail_tool
            from app.tools.count_tool import make_category_count_tool
            from app.services.validator import check_tool_output
            # 직접 SDK ToolCall 호출: InjectedToolCallId는 모델 인수가 아닌 call ID로 주입된다.
            category=checked['lookup_status']['category_code']
            title_q=cases[2][1];detail_q=cases[3][1];count_q=cases[4][1]
            sql_cases=[
                ('title',make_title_search_tool,title_q,{'keyword':a.keyword,'limit':5},None),
                ('detail',make_report_detail_tool,detail_q,{'report_id':a.report_id},None),
                ('count',make_category_count_tool,count_q,{},None),
                ('title_category',make_title_search_tool,title_q,{'keyword':a.keyword,'limit':2},category),
                ('detail_category',make_report_detail_tool,detail_q,{'report_id':a.report_id},category),
                ('count_category',make_category_count_tool,count_q,{},category),
                ('literal_keyword',make_title_search_tool,'제목에 "%_"가 들어간 보고서를 찾아줘.',{'keyword':'%_','limit':5},None),
                ('missing_detail',make_report_detail_tool,f'보고서 {a.missing_id}번의 상세 정보를 알려줘.',{'report_id':a.missing_id},None),
            ]
            for label,factory,q,args,cat in sql_cases:
                scope=RequestScope(task_spec(q),cat);meter=Meter(settings)
                tool=factory(repo,scope,meter);cid=f'lab03-{label}'
                msg=tool.invoke({'type':'tool_call','id':cid,'name':tool.name,'args':args})
                actual=json.loads(msg.content)
                from tools.reference_db import expected_sql
                require(actual==expected_sql(repo,tool.name,args,cat),'sql_tool_result')
                require(meter.ledger[cid]['result']==actual,'sql_ledger')
                require(msg.tool_call_id==cid and msg.status=='success','sdk_tool_message')
                if label=='missing_detail': require(actual['status']=='not_found','missing_detail')
                rows.append({'case':label,'tool':tool.name,'category_code':cat,'result':actual,'metrics':meter.summary()})
        elif lab in (4,5):
            from app.core.runtime import Runtime
            from tools.verify import sequential
            r=Runtime(settings=settings,repo=repo)
            try:
                r.health()
                selection=[cases[4]] if lab==4 else cases[5:7]
                from uuid import uuid4
                from tools.schema_report import sdk_schemas
                if lab==4: save('registered_tool_schemas.json',{'mode':'sdk_factory_schema_no_execution','tools':sdk_schemas()})
                for id,q,required in selection:
                    meter=Meter(settings)
                    raw=r.agent.ask(str(uuid4()),AskRequest(question=q),meter)
                    save(f'live_{lab:02d}_{id}.json',{'response':raw,'metrics':meter.summary()})
                    out=validate_live(raw,required,a.report_id,repo,a.keyword)
                    if lab==5 and id=='T06': sequential(out)
                    require(meter.tool_calls<=settings.max_tool_calls and meter.model_calls<=settings.max_model_calls,'live_budget')
                    rows.append({'case':id,'response':out.model_dump(),'metrics':meter.summary()})
            finally:r.close()
        elif lab in (7,8):
            import httpx
            from app.schemas.rag import RagAskResponse
            from tools.verify import verify_answer
            if lab==8:
                baseline_path = OUTPUT / 'db_before.json'
                require(baseline_path.is_file(), 'missing_snapshot')
                before = json.loads(baseline_path.read_text(encoding='utf-8'))
                if before != repo.snapshot():
                    raise ServiceError('DB_SNAPSHOT_MISMATCH', 'baseline_differs_before_run')
            with httpx.Client(base_url='http://127.0.0.1:8000',timeout=a.http_timeout,trust_env=False) as client:
                h=client.get('/health');require(h.status_code==200,'health_failed')
                spec=client.get('/openapi.json');require(spec.status_code==200 and spec.json()['info']['title']=='Day32 Report Agent Service','wrong_server')
                for id,q,required in ([cases[4]] if lab==7 else cases):
                    response=client.post('/api/v1/agent/ask',json={'question':q,'category_code':None})
                    raw=response.json();save(f'live_{lab:02d}_{id}.json',raw)
                    require(response.status_code==200,'agent_http')
                    out=validate_live(raw,required,a.missing_id if id=='T08' else a.report_id,repo,a.keyword,missing=id=='T08')
                    if lab==8 and id!='T08': verify_answer(raw,required,a.report_id)
                    rows.append({'case':id,'response':out.model_dump()})
                direct=client.post('/api/v1/rag/ask',json={'question':cases[0][1]})
                direct_raw=direct.json();save(f'live_{lab:02d}_direct_rag.json',direct_raw)
                require(direct.status_code==200,'rag_http');dr=RagAskResponse.model_validate(direct_raw)
                require(dr.status=='completed' and {s.report_id for s in dr.sources}=={a.report_id},'rag_regression')
                from app.schemas.agent import ModelAnswer
                from app.services.validator import citation_ids
                source_ids=[s.source_id for s in dr.sources]
                require(citation_ids(ModelAnswer(status=dr.status,answer=dr.answer,source_ids=source_ids),source_ids),'rag_citation')
                rows.append({'case':'Direct RAG','response':dr.model_dump()})
                if lab==8:
                    bad=client.post('/api/v1/agent/ask',json={'question':''});require(bad.status_code==422,'invalid_http')
                    after = repo.snapshot()
                    save('db_after.json', after)
                    if before != after:
                        raise ServiceError('DB_SNAPSHOT_MISMATCH', 'db_changed_or_external_update')
                    rows.append({'case':'invalid_input','http':422});rows.append({'case':'DB snapshot','equal':True})
        else: raise ServiceError('VALIDATION_ERROR','unknown_lab')
    finally:db.close()
    return {'mode':'live_sql' if lab==3 else 'live_agent_service' if lab in (4,5) else 'live_http','status':'passed','results':rows}


def main(argv=None):
    p=argparse.ArgumentParser();p.add_argument('lab',type=int,choices=range(1,9));p.add_argument('--live',action='store_true');p.add_argument('--allow-paid-llm',action='store_true');p.add_argument('--report-id',type=int,default=63);p.add_argument('--missing-id',type=int,default=999999);p.add_argument('--keyword',default='RAG');p.add_argument('--reset-baseline',action='store_true');p.add_argument('--http-timeout',type=float,default=180)
    a=p.parse_args(argv)
    try:
        require(1<=len(a.keyword)<=100 and a.keyword==a.keyword.strip() and '"' not in a.keyword and '\n' not in a.keyword and '\r' not in a.keyword,'keyword_invalid')
        check_todos(a.lab)
        if a.live:
            require(a.lab not in (2,6),'fixture_only_lab')
            if a.lab in (1,4,5,7,8): require(a.allow_paid_llm,'paid_llm_opt_in_required')
        fixture=offline(a.lab)
        save(f'lab_{a.lab:02d}_fixture.json',fixture)
        if a.lab==2 and fixture['status']!='failed':
            from tools.schema_report import contract_schemas, sdk_schemas
            schemas={'mode':'pydantic_contract_no_execution','contracts':contract_schemas()}
            if fixture['status']=='passed':schemas.update({'mode':'sdk_factory_schema_no_execution','public_tools':sdk_schemas()})
            save('tool_schemas.json',schemas)
        if a.live and fixture['status']=='passed':
            result=live(a.lab,a)
        elif a.live:
            result={'mode':'live_not_run','status':fixture['status'],'reason':'fixture_gate','fixture':fixture}
        else:result=fixture
        save(f'lab_{a.lab:02d}_{"live" if a.live else "fixture"}.json',result)
        print(result['mode'],result['status']);return 0 if result['status']=='passed' else 1
    except Exception as exc:
        error=safe_error(exc);save(f'lab_{a.lab:02d}_{"live" if a.live else "fixture"}.json',{'mode':'live' if a.live else 'fixture_tests','status':'failed',**error});print(error);return 1
if __name__=='__main__':raise SystemExit(main())
