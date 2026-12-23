"""강의자료의 day04_demo.py 명령과 교시별 스크립트를 하나의 실행 경로로 연결."""
import argparse,sys,tempfile
from common.config import ROOT,module,output_root,use_rights_confirmed
from common.database import *
from common.plotting import *

STEPS={'audit':1,'dbcheck':2,'relational':3,'encode-preview':4,'embedding':5,'search':5,'incremental':6,'verify':7,'rollback':7,'run':8}

def dispatch(step,config,out,report,args):
    if step=='audit':
        report['input_audit']=module(1,'extractor').audit_inputs(config,out);report['status']='completed';return
    if step=='dbcheck':
        if args.offline:
            report['status']='offline_only';write_json(out/'dbcheck.json',{'db_status':'not_run','reason':'offline'});return
        report['db']=module(2,'schema_manager').run(out);report.update(status='completed',db_status='connected');return
    if step=='run':
        module(8,'pipeline').run_pipeline(config,out,report,args.offline);return
    tr=module(3,'transformer');rows,audit=tr.prepare(config);report['input_audit']=audit;write_json(out/'input_audit.json',audit)
    if args.offline:
        if step=='incremental':
            inc=module(6,'incremental_loader');plan=inc.plan_incremental(rows);write_json(out/'incremental_plan.json',plan);plot_incremental(out/'figures/incremental_plan.png',plan)
            if config['level']=='advanced': write_json(out/'change_policy.json',inc.change_evidence(rows))
        # 3~6교시 오프라인에서는 미래 교시의 TODO를 요구하지 않는다.
        if step in ('verify','rollback'):
            q=module(7,'validator').quality_report(rows,audit);write_json(out/'quality_report.json',q);report['quality']=q
        report['status']='offline_only';report['reason']='DB/model not executed';return
    if step=='encode-preview':
        report['preview']=module(4,'embedding').preview(rows,config,out);report.update(status='completed',embedding_status='preview_only');return
    with connect() as conn:
        report['db']=check_db(conn);check_schema(conn);report['db_status']='connected'
        if step=='relational':
            r=module(3,'relational_loader').load_relational(conn,rows,config['level']);report['relational']=r;report['db_status']='loaded_review_only';write_json(out/'relational_report.json',r);plot_loading(out/'figures/load_counts.png',r['stats'])
        elif step in ('embedding','search'):
            enc=module(4,'embedding');vec=module(5,'vector_loader');model,contract,key=enc.load_model(config['batch_size']);report['model_key']=key;report['model_contract']=contract
            if step=='embedding':
                r=vec.load_embeddings(conn,rows,model,contract,key,config['batch_size']);report['embedding']=r;report['embedding_status']='loaded_review_only';write_json(out/'vector_loading_report.json',r)
            hits=vec.search(conn,rows,model,contract,key,args.query,args.top_k,args.source_file);write_json(out/'search_results.json',hits);plot_search(out/'figures/search_distance.png',hits);report['search_count']=len(hits);report['embedding_status']='verified_review_only'
            for h in hits: print(h['rank'],h['source_file'],h['page_number'],round(h['distance'],4),h['text'][:120].replace('\n',' '))
        elif step=='incremental':
            inc=module(6,'incremental_loader');plan=inc.plan_incremental(rows);write_json(out/'incremental_plan.json',plan)
            isolated=inc.isolated_incremental(conn,rows);plot_incremental(out/'figures/incremental_comparison.png',isolated,True)
            # 3교시 적재를 먼저 완료해야 재실행이라고 말할 수 있다.
            module(7,'validator').verify_db(conn,rows)
            rel=module(3,'relational_loader').load_relational(conn,rows,config['level']);inc.assert_replay(rel)
            # 5교시 실제 벡터를 저장했을 때만 동일 계약 재실행 검증.
            enc=module(4,'embedding');vec=module(5,'vector_loader');model,contract,key=enc.load_model(config['batch_size']);module(7,'validator').verify_db(conn,rows,key,contract)
            before_vectors=vec.vector_fingerprint(conn,rows,key)
            emb=vec.load_embeddings(conn,rows,model,contract,key,config['batch_size']);inc.assert_replay(rel,emb)
            require(before_vectors==vec.vector_fingerprint(conn,rows,key),'동일 모델 재실행 후 벡터 변경')
            if config['level']=='advanced': write_json(out/'change_policy.json',inc.change_evidence(rows,key))
            report['replay']={'relational':rel,'embedding':emb,'isolated':isolated,'passed':True,'vector_fingerprint':before_vectors};write_json(out/'incremental_report.json',report['replay']);report['db_status']='verified_review_only';report['embedding_status']='verified_review_only'
        elif step=='verify':
            val=module(7,'validator');key=None;contract=None
            if args.with_model:
                _,contract,key=module(4,'embedding').load_model(config['batch_size'])
            # 검증 명령은 읽기 전용이다. replay pass는 직접 재실행 증빙이 없으면 not_run.
            q=val.quality_report(rows,audit,conn,key,contract);report['quality']=q;report['db_status']=q['db_status'];report['embedding_status']=q['embedding_status'];write_json(out/'quality_report.json',q);write_csv(out/'validation_results.csv',q['checks'],['rule_id','status','evidence'])
        elif step=='rollback':
            r=module(7,'validator').rollback_probe(conn);write_json(out/'transaction_test.json',r);report['transaction_test']=r
    report['status']='completed'

def main(default_step=None,argv=None):
    parser=argparse.ArgumentParser(description='Day04 · AI Data ETL Pipeline')
    parser.add_argument('step',nargs='?',default=default_step or 'audit',choices=tuple(STEPS))
    parser.add_argument('--config',default=str(ROOT/'project.json'))
    parser.add_argument('--offline',action='store_true',help='실제 DB/E5 실행 없이 입력 검사. 완료 판정 아님.')
    # CLI 옵션이 있으면 이번 실행을 허용하고, 생략한 경우에는 환경 설정을 따릅니다.
    parser.add_argument('--confirm-use-rights', action='store_true',
                        default=use_rights_confirmed(),
                        help='이용 조건을 확인한 경우 사용합니다. F5 실행 시 .env에 CONFIRM_USE_RIGHTS=true를 설정하세요.')
    parser.add_argument('--query',default='How do I configure nginx?');parser.add_argument('--top-k',type=int,default=5);parser.add_argument('--source-file');parser.add_argument('--with-model',action='store_true',help='verify 명령에서 실제 모델 계약/벡터 검사')
    args=parser.parse_args(argv)
    target=output_root(STEPS[args.step]);target.mkdir(parents=True,exist_ok=True);out=Path(tempfile.mkdtemp(prefix='etl_',dir=target))
    report={'run_id':out.name,'step':args.step,'status':'running','quality_status':'review_required','training_approved':False,'db_status':'not_run','embedding_status':'not_run','started_at':datetime.now(timezone.utc).isoformat()}
    code=0
    try:
        config=read_config(args.config);config['query']=args.query
        if not args.offline and args.step not in ('audit','dbcheck'):
            require_rights(args.confirm_use_rights)
        dispatch(args.step,config,out,report,args)
    except Exception as exc:
        report.update(status='failed',error_type=type(exc).__name__);code=1
        state=getattr(exc,'sqlstate',None)
        if isinstance(state,str) and re.fullmatch(r'[0-9A-Z]{5}',state): report['sqlstate']=state
        if args.step=='run':
            for name in ('export_review','export_pending'):
                if (out/name).exists(): (out/name).rename(out/(name+'_blocked'))
        # 직접 작성한 ValueError/NotImplementedError는 안내만 출력. 외부 라이브러리의 원문 오류는 접속 정보/문서 포함 가능성 때문에 생략.
        message=str(exc) if type(exc) in (ValueError,NotImplementedError) else type(exc).__name__
        report['error_message']=message if type(exc) in (ValueError,NotImplementedError) else '환경/로그 확인 필요; 접속정보 보호'
        print('실행 중단:',message,('SQLSTATE='+report['sqlstate']) if 'sqlstate' in report else '',file=sys.stderr)
    finally:
        report['finished_at']=datetime.now(timezone.utc).isoformat();write_json(out/'etl_report.json',report)
        # 마지막 실행 경로만 기록한다. 실패/오프라인을 성공으로 표시하지 않는다.
        write_json(target/'latest_attempt.json',{'folder':out.name,'status':report['status'],'report_sha256':sha(out/'etl_report.json')})
        if args.step=='run' and report['status']=='completed':
            write_json(target/'latest_completed.json',{'folder':out.name,'report_sha256':sha(out/'etl_report.json')})
        print('상태:',report['status'],'| DB:',report['db_status'],'| Embedding:',report['embedding_status']);print('결과:',out)
    return code
