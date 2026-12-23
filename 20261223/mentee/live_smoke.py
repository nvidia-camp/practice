"""강사 PC 실환경 검증. 실제 DB/E5만 사용. 모든 TODO 완료된 프로젝트에서 실행한다."""
from pathlib import Path
import argparse,sys,subprocess,json,tempfile
from datetime import datetime,timezone
HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--level',choices=['01_basic','02_intermediate','03_advanced'],default='01_basic')
    p.add_argument('--all-levels',action='store_true')
    p.add_argument('--confirm-use-rights',action='store_true')
    p.add_argument('--full-periods',action='store_true')
    p.add_argument('--dry-bean',action='store_true',help='Dry Bean 수신과 매핑, 검토용 CSV까지 실환경에서 검증')
    a=p.parse_args()
    opts=['--config','project.drybean.json'] if a.dry_bean else []
    if not a.confirm_use_rights:p.error('실제 데이터 사용조건을 강사가 확인한 경우만 실행하세요')
    levels=['01_basic','02_intermediate','03_advanced'] if a.all_levels else [a.level]
    parent=HERE/'live_validation';parent.mkdir(exist_ok=True)
    out=Path(tempfile.mkdtemp(prefix='live_',dir=parent));report={'started_at':datetime.now(timezone.utc).isoformat(),'status':'running','full_periods':a.full_periods,'levels':levels,'commands':[],'completed_levels':[],'training_approved':False}
    def save():
        (out/'live_validation_summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    def run(args,folder,tag):
        # stdout/err는 실행 터미널에서 확인한다. 접속 암호나 환경변수는 저장하지 않는다.
        print(f'[{tag}]', ' '.join(args),flush=True)
        item={'level':folder.name,'stage':tag,'status':'running'};report['commands'].append(item);save()
        result=subprocess.run([sys.executable,*args],cwd=folder)
        item.update(returncode=result.returncode,status='pass' if result.returncode==0 else 'failed');save()
        if result.returncode:raise RuntimeError(tag+' 실패: 앞 단계의 실제 오류와 실행 폴더 확인')
    code=0
    try:
        report['dataset']='dry_bean' if a.dry_bean else 'iris'
        for name in levels:
            folder=HERE/name
            run(['../check_environment.py','--db','--model'],folder,'preflight')
            if a.dry_bean:
                run(['dry_bean.py','receive'],folder,'day21-receive')
            if a.full_periods:
                for step in ['audit','dbcheck','relational','encode-preview','embedding','search','incremental','verify','rollback']:
                    cmd=['day04_demo.py',step,'--confirm-use-rights',*opts];run(cmd,folder,step)
                    if step=='verify':run([*cmd,'--with-model'],folder,'verify-with-model')
            run(['08_etl_pipeline/main.py','--confirm-use-rights',*opts],folder,'integrated-run')
            run(['08_etl_pipeline/verify_outputs.py','--confirm-use-rights',*opts],folder,'integrated-verify')
            parent8=folder/'08_etl_pipeline/outputs';pointer=json.loads((parent8/'latest_attempt.json').read_text(encoding='utf-8'));runfolder=parent8/pointer['folder'];actual=json.loads((runfolder/'etl_report.json').read_text(encoding='utf-8'))
            if actual.get('status')!='completed' or actual.get('db_status')!='verified_review_only' or actual.get('embedding_status')!='verified_review_only' or not actual.get('quality',{}).get('technical_complete'):
                raise RuntimeError('통합 실행의 DB/모델/품질 증빙 미완료')
            if a.dry_bean and actual['verified_counts']['structured_records']!=13611:
                raise RuntimeError('Dry Bean 정형 레코드 수 확인')
            report['completed_levels'].append({'level':name,'run_id':actual['run_id'],'verified_db_counts':actual['verified_counts'],'model_key':actual['model_key'],'replay_passed':actual['replay']['passed'],'rollback':actual['transaction_test']['status']});save()
        report['status']='passed'
    except (Exception,KeyboardInterrupt) as exc:
        report.update(status='failed',error_type=type(exc).__name__);print('실환경 검증 중단:',str(exc) if type(exc) is RuntimeError else type(exc).__name__,file=sys.stderr);code=1
    finally:
        report['finished_at']=datetime.now(timezone.utc).isoformat();save();print('검증 기록:',out/'live_validation_summary.json',flush=True)
    if code==0:print('실행한 모든 레벨의 실제 DB/E5 검증 완료 · 사용 승인과 별개')
    return code

if __name__=='__main__':raise SystemExit(main())
