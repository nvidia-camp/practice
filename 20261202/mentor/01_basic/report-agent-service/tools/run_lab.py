"""Day33: AI 생성 결과는 정답 AST로 채점하지 않는다. 자동 검사/사람의 관찰/Live를 분리."""
import argparse,json,sys,subprocess,tempfile,re
from pathlib import Path
from xml.etree import ElementTree as ET
from tools.common import ROOT,OUTPUT,save,failure,print_failure
from tools.check_changes import inspect

REPORT_TEST='test_d33_reports.py'
CRUD_TESTS=['test_d33_reports.py::test_category_contract','test_d33_reports.py::test_invalid_input','test_d33_reports.py::test_dates','test_d33_reports.py::test_common_values','test_d33_reports.py::test_next_revision','test_d33_reports.py::test_page_offset','test_d33_reports.py::test_prompt_version','test_d33_reports.py::test_crud_roundtrip','test_d33_reports.py::test_write_scope','test_d33_reports.py::test_category_immutable','test_d33_reports.py::test_prompt_history','test_d33_reports.py::test_schema_failure_prevents_write','test_d33_reports.py::test_summary_and_zero']
STAGES={
  1:['test_02_schema.py','test_04_task.py','test_07_http.py','test_d33_reports.py::test_api_routes_without_runtime','test_d33_reports.py::test_scope_persistent']+CRUD_TESTS,
  2:[REPORT_TEST,'test_d33_sql_write.py'],
  3:['test_d33_contract.py','test_d33_reports.py::test_api_routes_without_runtime'],
  4:['test_d33_contract.py','test_d33_reports.py::test_api_routes_without_runtime'],
  5:['test_d33_static.py','test_d33_reports.py::test_crud_roundtrip'],
  6:['test_d33_contract.py','test_d33_fixture.py','test_07_rag_regression.py'],
  7:[REPORT_TEST,'test_d33_sql_write.py','test_07_http.py','test_08_verification.py'],
  8:None}

def tests(lab):
    files=STAGES[lab]
    with tempfile.TemporaryDirectory() as tmp:
        xml=Path(tmp)/'result.xml';cmd=[sys.executable,'-m','pytest','-q','-ra','--junitxml',str(xml)]
        if files:cmd+=['tests/'+x for x in files]
        code=subprocess.run(cmd,cwd=ROOT).returncode
        if not xml.is_file():return {'status':'failed','reason':'pytest_no_report','pytest_exit_code':code,'hint':'pytest 실행 또는 XML 결과 생성 실패. 위의 pytest 출력을 확인하세요.'}
        root=ET.parse(xml).getroot();suites=[root] if root.tag=='testsuite' else root.findall('testsuite')
        stats={k:sum(int(s.get(k,0)) for s in suites) for k in ['tests','failures','errors','skipped']}
        passed=stats['tests']-stats['failures']-stats['errors']-stats['skipped']
        problems=[]
        for case in root.iter('testcase'):
            for outcome in ('failure','error','skipped'):
                if case.find(outcome) is not None:
                    # 매개변수 repr 및 예외 메시지는 저장하지 않고 테스트 함수와 결과만 기록한다.
                    module=case.get('classname','').split('.')
                    name=case.get('name','').split('[',1)[0]
                    problems.append({'test':'.'.join(x for x in module if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',x))+'::'+(name if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',name) else '(test)'), 'outcome':outcome})
        return {'status':'passed' if code==0 and passed and not stats['skipped'] else 'incomplete' if code in (0,5) and not stats['errors'] and not stats['failures'] else 'failed','passed':passed,**stats,'pytest_exit_code':code,'test_issues':problems}


def main(argv=None):
    p=argparse.ArgumentParser();p.add_argument('lab',type=int,choices=range(1,9));p.add_argument('--live',action='store_true');p.add_argument('--allow-paid-llm',action='store_true');p.add_argument('--allow-db-write',action='store_true');p.add_argument('--report-id',type=int,default=63);p.add_argument('--missing-id',type=int,default=999999);p.add_argument('--keyword',default='RAG');p.add_argument('--http-timeout',type=float,default=180);a=p.parse_args(argv)
    stage='source_review'
    try:
        print(f'\n[D33-{a.lab:02d}] 보호 파일 검사', flush=True)
        changes=inspect(baseline=a.lab<=4)
        if changes['status']!='passed':r={'mode':'source_review','status':'failed','changes':changes}
        else:
            # 05에서는 API 연동 TODO 2개, 06부터 3개 모두 완료해야 한다.
            if a.lab>=5:
                js=(ROOT/'app/static/app.js').read_text(encoding='utf-8')
                todo=[x for x in ('D33-UI-01','D33-UI-02','D33-UI-03')[:2 if a.lab==5 else 3] if 'TODO '+x in js]
                if todo:
                    r={'mode':'source_review','status':'failed','reason':'ui_todo','remaining':todo}
                    save(f'lab_{a.lab:02d}_checks.json',r);print(json.dumps(r,ensure_ascii=False,indent=2))
                    if a.live:save(f'lab_{a.lab:02d}_live.json',{'mode':'live_not_run','status':'failed','reason':'ui_todo','remaining':todo})
                    return 1
            stage='automated_fixture_checks' 
            print(f'[D33-{a.lab:02d}] Fixture 테스트', flush=True)
            r={'mode':'automated_fixture_checks',**tests(a.lab),'manual_acceptance':'not_automatically_verified','live':'not_run'}
        save(f'lab_{a.lab:02d}_checks.json',r);print(json.dumps(r,ensure_ascii=False,indent=2))
        if r['status']!='passed':
            if a.live:save(f'lab_{a.lab:02d}_live.json',{'mode':'live_not_run','status':'incomplete' if r['status']=='incomplete' else 'failed','reason':'fixture_or_source_gate','failed_stage':stage,'checks_file':f'outputs/lab_{a.lab:02d}_checks.json'})
            print('Live 미실행: 보호 파일 또는 Fixture 검사 실패/미검증. 위 검사 결과를 확인하세요.')
            return 1
        if a.live:
            if a.lab not in (1,2,5,6,7,8):print('03~04는 시나리오/AI 설계 실습입니다. --live 없이 실행하세요.');return 1
            stage='live_verification'
            from tools.live_check import main as live
            args=[str(a.lab),'--report-id',str(a.report_id),'--missing-id',str(a.missing_id),'--keyword',a.keyword,'--http-timeout',str(a.http_timeout)]
            if a.allow_paid_llm:args+=['--allow-paid-llm']
            if a.allow_db_write:args+=['--allow-db-write']
            return live(args)
        print('자동 검사 통과. 실제 UI/Live 성공을 의미하지 않습니다. labs의 수동 완료 기준도 확인하세요.');return 0
    except Exception as exc:
        r={'status':'failed',**failure(exc,lab=a.lab,phase=stage)}
        suffix='live' if stage=='live_verification' else 'checks'
        save(f'lab_{a.lab:02d}_{suffix}.json',r);print_failure(r);return 1
if __name__=='__main__':raise SystemExit(main())
