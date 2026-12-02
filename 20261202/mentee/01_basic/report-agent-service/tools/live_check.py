"""실제 HTTP 통합 검증. 쓰기·유료 호출은 각각 명시적으로 동의해야 한다."""
import argparse,json
from uuid import uuid4
import httpx
from tools.common import ROOT,OUTPUT,save,require,failure,print_failure,expect_http,check_response_error,response_summary
from tools.live_contract import scenarios,validate_live
from tools.verify import verify_answer
from tools.record_capture import check_served_ui
from app.schemas.reports import ReportDetail,ReportList
from app.services.errors import ServiceError
from tools.memory_reports import sample_draft  # 교육용 입력만 재사용. 실제 결과는 HTTP와 독립 SQL로 검증.


def begin(progress,phase,case=None,required=None,endpoint=None):
    progress.clear();progress['phase']=phase
    if case is not None:progress['case']=case
    if required is not None:progress['required_tools']=sorted(required)
    if endpoint is not None:progress['endpoint']=endpoint
    print('[Live]',phase,case or '',endpoint or '',flush=True)


def direct(client,rid,progress=None,revision=None,expected='completed',filename='direct_rag.json'):
    progress={} if progress is None else progress
    begin(progress,'direct_rag','Direct RAG',endpoint='/api/v1/rag/ask')
    from app.schemas.rag import RagAskResponse
    from app.schemas.agent import ModelAnswer
    from app.services.validator import citation_ids
    r=client.post('/api/v1/rag/ask',json={'question':f'보고서 {rid}번의 핵심 내용을 알려줘.'})
    expect_http(r,200,'direct_http');raw=r.json();check_response_error(raw)
    progress['response']=response_summary(raw);save(filename,raw)
    dr=RagAskResponse.model_validate(raw)
    require(dr.status==expected,'direct_rag_report')
    if expected=='completed':
        require({s.report_id for s in dr.sources}=={rid},'direct_rag_report')
        if revision is not None:require(all(s.revision==revision for s in dr.sources),'index_revision_mismatch')
    else:require(not dr.sources,'direct_rag_report')
    ids=[s.source_id for s in dr.sources]
    require(citation_ids(ModelAnswer(status=dr.status,answer=dr.answer,source_ids=ids),ids),'direct_citation')
    return {'case':'Direct RAG','request_id':dr.request_id,'status':dr.status,'revision':revision}


def agent(client,repo,case,rid,keyword,progress,filename):
    cid,q,required=case
    begin(progress,'agent_http',cid,required,'/api/v1/agent/ask')
    res=client.post('/api/v1/agent/ask',json={'question':q,'category_code':None})
    expect_http(res,200,'baseline_http');raw=res.json();check_response_error(raw);progress['response']=response_summary(raw)
    save(filename,raw);progress['phase']='agent_db_comparison'
    out=validate_live(raw,required,rid,repo,keyword,missing=cid=='T08')
    if cid!='T08':verify_answer(raw,required,rid)
    return {'case':cid,'status':out.status,'request_id':out.request_id,'tools':[t.tool for t in out.tool_trace]}


def report_http(client,method,path,progress,phase,expected,body=None):
    begin(progress,phase,endpoint=path.split('?')[0])
    response=client.request(method,path,**({'json':body} if body is not None else {}))
    expect_http(response,expected,'report_http');raw=response.json();check_response_error(raw)
    return raw


def check_db_report(db, rid, payload, result):
    """API 응답만 신뢰하지 않고 기존 DB SELECT 및 실제 상세 테이블과 대조한다."""
    from sqlalchemy import text
    from app.schemas.reports import DETAILS,DATE_FIELDS
    from app.db.repository import Repository
    from datetime import datetime
    row=ReportDetail.model_validate(result)
    with db.read() as conn:
        actual=conn.execute(text('''SELECT title,content,overview,category_code,revision FROM public.report_read_view WHERE report_id=:rid'''),{'rid':rid}).mappings().one()
        require(actual['title']==row.title and actual['title'].endswith(payload['title']) and actual['content']==payload['content'] and actual['overview']==payload['overview'] and actual['category_code']==payload['category_code'] and actual['revision']==row.revision,'crud_db_mismatch')
        table,fields=DETAILS[payload['category_code']];names=['author']+[f for f in fields if f!='prompt_text']
        extra=conn.execute(text(f"SELECT {','.join(names)} FROM public.{table} WHERE report_id=:rid"),{'rid':rid}).mappings().one()
        require(extra['author']==payload['author'],'crud_db_mismatch')
        for key in names[1:]:
            actual_value=extra[key]
            if key in DATE_FIELDS:actual_value=actual_value.isoformat()
            if key=='meeting_at':require(actual_value==datetime.fromisoformat(payload['details'][key]),'crud_db_mismatch')
            else:require(actual_value==payload['details'][key],'crud_db_mismatch')
        if payload['category_code']=='PROMPT':
            version=conn.execute(text('SELECT prompt_text FROM public.prompt_versions WHERE report_id=:rid AND version_no=:ver'),{'rid':rid,'ver':row.active_version_no}).scalar_one()
            require(version==payload['details']['prompt_text'],'crud_db_mismatch')
    status=Repository(db).lookup(rid)
    require(status['revision']==row.revision and status['index_status']==row.index_status and status['embedding_fresh']==row.embedding_fresh,'crud_db_mismatch')
    return row


def check_deleted(db,rid):
    from sqlalchemy import text
    from app.db.repository import TABLES
    with db.read() as conn:
        for table in TABLES:
            if table=='report_categories':continue
            require(conn.execute(text(f'SELECT count(*) FROM public.{table} WHERE report_id=:rid'),{'rid':rid}).scalar_one()==0,'cascade_remaining')


def lifecycle(client,db,repo,a,progress,category,index=False,ai=False):
    # 명시적 허가를 받은 명령에서만 실행. 기존 ID에 쓰기/삭제 요청을 보내지 않는다.
    prefix=f'live_{a.lab:02d}_{category.lower()}'
    draft=sample_draft(category,'D33 검증 '+uuid4().hex[:10]);rid=None;revision=None;results=[];original_error=None
    try:
        raw=report_http(client,'POST','/api/v1/reports',progress,'create_report',201,draft)
        row=ReportDetail.model_validate(raw);rid=row.report_id;revision=row.revision
        require(row.editable and row.revision==1 and row.index_status=='pending' and not row.embedding_fresh,'create_contract')
        check_db_report(db,rid,draft,raw);save(prefix+'_create.json',raw);results.append({'case':'create','report_id':rid,'revision':revision})
        url=f'/api/v1/reports/{rid}'
        raw=report_http(client,'GET',url,progress,'read_report',200);check_db_report(db,rid,draft,raw)
        listing=client.get('/api/v1/reports',params={'category_code':category,'keyword':draft['title']});expect_http(listing,200,'report_http')
        require(rid in {r.report_id for r in ReportList.model_validate(listing.json()).rows},'crud_list_missing')
        if index:
            raw=report_http(client,'POST',url+'/index',progress,'index_create',200,{'revision':revision});row=check_db_report(db,rid,draft,raw)
            require(row.embedding_fresh and row.index_status=='ready','index_not_fresh');save(prefix+'_index.json',raw);results.append({'case':'index','revision':revision})
            if ai:
                results.append(direct(client,rid,progress,revision=revision,filename=prefix+'_rag_v1.json'))
                compound=scenarios(rid,a.keyword,a.missing_id)[6]
                results.append(agent(client,repo,compound,rid,a.keyword,progress,prefix+'_T07.json'))
        updated={**draft,'title':draft['title']+' 수정','content':'수정 후 최신 데이터와 Revision의 일치를 확인합니다.','overview':'수정 후 최신 데이터를 검색할 수 있도록 새로운 임베딩을 생성하는 실습입니다.'}
        if category=='PROMPT':updated['details']={**draft['details'],'prompt_text':'수정된 근거 인용 지시'}
        previous=revision
        raw=report_http(client,'PUT',url,progress,'update_report',200,{**updated,'revision':previous})
        row=ReportDetail.model_validate(raw);revision=row.revision;check_db_report(db,rid,updated,raw)
        require(revision==previous+1 and row.index_status=='pending' and not row.embedding_fresh,'update_contract')
        save(prefix+'_update.json',raw);results.append({'case':'update','revision':revision,'embedding_fresh':False})
        # 이전 Revision을 일부러 전송한다. 새로 만든 실습용 ID에서만 검사.
        begin(progress,'stale_revision',endpoint=url)
        stale=client.put(url,json={**updated,'revision':previous});expect_http(stale,409,'revision_conflict')
        if index:
            if ai:results.append(direct(client,rid,progress,expected='insufficient_evidence',filename=prefix+'_stale_rag.json'))
            raw=report_http(client,'POST',url+'/index',progress,'reindex',200,{'revision':revision});row=check_db_report(db,rid,updated,raw)
            require(row.embedding_fresh,'index_not_fresh');save(prefix+'_reindex.json',raw);results.append({'case':'reindex','revision':revision})
            if ai:results.append(direct(client,rid,progress,revision=revision,filename=prefix+'_rag_v2.json'))
    except Exception as exc:
        original_error=exc
        # 오류 단계/예외를 먼저 보존한다. 정리 실패를 원래 원인으로 덮어쓰지 않는다.
        failed_progress=dict(progress)
        raise
    finally:
        if rid is not None:
            try:
                # 응답을 못 받은 수정 요청이 있을 수 있으므로 다시 GET하여 확인한 본 실습 ID만 정리.
                cleanup=client.get(f'/api/v1/reports/{rid}')
                if cleanup.status_code==200:
                    current=ReportDetail.model_validate(cleanup.json())
                    require(current.editable and current.title.startswith('[D33-') and draft['title'] in current.title,'cleanup_scope')
                    print('[Live] 실습용 보고서 정리:',rid,flush=True)
                    expect_http(client.delete(f'/api/v1/reports/{rid}',params={'revision':current.revision}),200,'report_http')
                else:expect_http(cleanup,404,'report_http')
                expect_http(client.get(f'/api/v1/reports/{rid}'),404,'report_http');check_deleted(db,rid)
                results.append({'case':'delete','report_id':rid,'deleted':True})
            except Exception as cleanup_error:
                save(prefix+'_cleanup_failure.json',{'report_id':rid,**failure(cleanup_error,phase='cleanup')})
                print('정리 미완료: 기존 원본이 아니라 이 실행에서 생성한 report_id만 UI에서 확인하세요:',rid)
                if original_error is None:raise
        if original_error is not None:progress.clear();progress.update(failed_progress)
    return results


def execute(a,progress=None):
    progress={} if progress is None else progress
    begin(progress,'preflight')
    from app.core.settings import load_settings
    from app.db.connection import Database
    from app.db.repository import Repository
    from app.db.report_repository import ReportRepository
    from app.services.report_service import WriteScope
    from tools.check_changes import inspect
    from tools.check_report_db import check_ids
    require(inspect(baseline=a.lab<=4)['status']=='passed','change_scope')
    require(1<=a.report_id<=9007199254740991,'browser_safe_report_id')
    require(1<=len(a.keyword)<=100 and a.keyword==a.keyword.strip() and not any(x in a.keyword for x in ('"','\n','\r')),'keyword_invalid')
    if a.lab in (2,7):require(a.allow_db_write,'db_write_opt_in_required')
    if a.lab in (6,7,8):require(a.allow_paid_llm,'paid_llm_opt_in_required')
    cfg=load_settings();db=Database(cfg);repo=Repository(db)
    try:
        with httpx.Client(base_url='http://127.0.0.1:8000',timeout=a.http_timeout,trust_env=False) as client:
            begin(progress,'server_openapi',endpoint='/openapi.json');spec=client.get('/openapi.json');expect_http(spec,200,'openapi')
            info=spec.json();require(info['info']['title']=='Day33 Report AI Management Service' and '/api/v1/reports/{report_id}/index' in info['paths'],'wrong_server')
            require(spec.headers.get('X-Day33-Mode')!='fixture','wrong_server')
            begin(progress,'report_schema_check',endpoint='/api/v1/reports/schema-check');s=client.get('/api/v1/reports/schema-check');expect_http(s,200,'report_http');save('report_schema.json',s.json())
            # Scope 파일을 서버가 이미 생성한 뒤 읽는다. 다른 프로젝트 서버이면 UI hash/scope 검사.
            require((OUTPUT/'write_scope.txt').is_file(),'wrong_server')
            scope=WriteScope.load(OUTPUT/'write_scope.txt')
            require(s.json().get('write_scope')==scope.prefix,'wrong_server')
            reports=ReportRepository(db,scope)
            check_served_ui(client)
            if a.lab in (1,6,7,8):
                begin(progress,'server_health',endpoint='/health');h=client.get('/health');expect_http(h,200,'health_failed');save('health.json',h.json())
                checked=check_ids(repo,a.report_id,a.missing_id);save('report_check.json',checked)
                require(checked['eligible'] and checked['missing_id_confirmed'],'report_ids')
            if a.lab==1:
                snap=reports.outside_snapshot();baseline=OUTPUT/'db_before.json'
                if baseline.exists():require(json.loads(baseline.read_text(encoding='utf-8'))==snap,'db_outside_changed')
                else:save('db_before.json',snap)
                result=[{'case':'schema/health','status':'passed','llm_live_verified':False}]
                if a.allow_paid_llm:
                    result.append(agent(client,repo,scenarios(a.report_id,a.keyword,a.missing_id)[4],a.report_id,a.keyword,progress,'live_01_T05.json'))
                if not a.allow_db_write:
                    return {'mode':'live_http_baseline','status':'passed','results':result,'note':'DB 쓰기 미실행. CRUD 테스트에는 --allow-db-write 추가.'}
            if a.lab in (1,2,7):
                begin(progress,'outside_snapshot_before');before=reports.outside_snapshot()
                categories=['DAILY_WORK']
                if a.lab==1 and a.level=='02_intermediate':categories+=['RESEARCH_PLAN']
                elif a.lab==1 and a.level=='03_advanced':categories=sorted(__import__('app.db.repository',fromlist=['CATEGORIES']).CATEGORIES)
                results=[]
                for category in categories:results+=lifecycle(client,db,repo,a,progress,category,index=a.lab!=1,ai=a.lab==7)
                begin(progress,'outside_snapshot_after');after=reports.outside_snapshot();save(f'outside_{a.lab:02d}_after.json',after)
                require(before==after,'db_outside_changed');results.append({'case':'기존 데이터 보존','equal':True})
                return {'mode':'live_http_lifecycle','status':'passed','results':results,'note':'실제 API/독립 SQL 검증. 브라우저 UI는 별도로 확인.'}
            if a.lab==5:
                r=client.get('/api/v1/reports');expect_http(r,200,'report_http');ReportList.model_validate(r.json())
                return {'mode':'live_http_readonly','status':'passed','results':[{'case':'static/list','status':'passed'}],'note':'등록/수정/삭제 UI는 수동으로 확인.'}
            cases=scenarios(a.report_id,a.keyword,a.missing_id)
            if a.lab==6:
                result=[direct(client,a.report_id,progress,filename='live_06_direct.json'),agent(client,repo,cases[4],a.report_id,a.keyword,progress,'live_06_T05.json')]
            else:
                require(bool(repo.search_by_title(a.keyword,None,5)['rows']),'keyword_no_match')
                # 기존 7 업무의 실제 결과와 부재 사례, Direct RAG 회귀. 호출당 비용 발생 가능.
                result=[agent(client,repo,c,a.report_id if c[0]!='T08' else a.missing_id,a.keyword,progress,'live_08_'+c[0]+'.json') for c in cases]
                result.append(direct(client,a.report_id,progress,filename='live_08_direct.json'))
                begin(progress,'database_snapshot_comparison');require((OUTPUT/'db_before.json').is_file(),'missing_db_baseline')
                before=json.loads((OUTPUT/'db_before.json').read_text(encoding='utf-8'));after=reports.outside_snapshot();save('db_after.json',after);require(before==after,'db_outside_changed')
                result.append({'case':'기존 데이터 보존','equal':True})
            return {'mode':'live_http_regression','status':'passed','results':result,'note':'UI 수동 확인 별도. 실제 모델의 응답은 달라질 수 있음.'}
    finally:db.close()


def main(argv=None):
    p=argparse.ArgumentParser();p.add_argument('lab',type=int,choices=[1,2,5,6,7,8]);p.add_argument('--allow-paid-llm',action='store_true');p.add_argument('--allow-db-write',action='store_true');p.add_argument('--report-id',type=int,default=63);p.add_argument('--missing-id',type=int,default=999999);p.add_argument('--keyword',default='RAG');p.add_argument('--http-timeout',type=float,default=180)
    a=p.parse_args(argv);progress={'phase':'level_configuration'}
    try:
        a.level=json.loads((ROOT/'docs/level.json').read_text(encoding='utf-8'))['level']
        result=execute(a,progress)
    except Exception as exc:result={'mode':'live_verification','status':'failed',**failure(exc,lab=a.lab,**progress)}
    save(f'lab_{a.lab:02d}_live.json',result);print(result['mode'],result['status'])
    if result['status']!='passed':print_failure(result)
    return int(result['status']!='passed')
if __name__=='__main__':raise SystemExit(main())
