"""브라우저에서 저장한 실제 응답과 현재 UI 버전의 로컬 기록을 연결한다.
응답의 진위를 인증하거나 화면을 자동 검사하지 않는다. Network/DOM을 사람이 확인한 뒤 실행한다.
이 모듈은 GET 정적 파일만 확인하며 LLM/DB 업무 호출을 하지 않는다.
"""
import argparse, hashlib, json
from pathlib import Path
from datetime import datetime, timezone
from uuid import UUID
import httpx
from tools.common import ROOT, OUTPUT, require, save, failure, print_failure, expect_http, check_response_error
from tools.check_changes import inspect, digest
from tools.live_contract import scenarios
from tools.verify import verify_answer

FILES={'/':'app/static/index.html','/static/styles.css':'app/static/styles.css','/static/app.js':'app/static/app.js'}

def ui_version(root=ROOT):
    return {name:digest(Path(root)/name) for name in ['app/main.py',*FILES.values()]}

def check_served_ui(client, root=ROOT):
    for url,name in FILES.items():
        r=client.get(url,headers={'Cache-Control':'no-cache'})
        expect_http(r,200,'static_live')
        require(r.headers.get('X-Day33-Mode')!='fixture','static_live')
        require(r.content==(Path(root)/name).read_bytes(),'server_ui_version_mismatch')

def case_contract(case,rid,keyword):
    cases={cid:(q,sorted(tools)) for cid,q,tools in scenarios(rid,keyword,999999)[:7]}
    require(case in cases,'invalid_case')
    q,tools=cases[case]
    return {'case':case,'question':q,'category_code':None,'report_id':rid,'keyword':keyword,'required_tools':tools}

def payload_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def record(case,rid,keyword,output=OUTPUT,root=ROOT,client=None):
    require(inspect(root)['status']=='passed','change_scope')
    contract=case_contract(case,rid,keyword)
    path=Path(output)/'live'/f'{case}.json'
    require(path.is_file(),'missing_capture_'+case)
    raw=json.loads(path.read_text(encoding='utf-8-sig'))
    check_response_error(raw)
    UUID(raw['request_id'])
    verify_answer(raw,set(contract['required_tools']),rid)
    if client is None:
        with httpx.Client(base_url='http://127.0.0.1:8000',timeout=5,trust_env=False) as c:check_served_ui(c,root)
    else:check_served_ui(client,root)
    meta={'mode':'manual_network_evidence','contract':contract,'request_id':raw['request_id'],
          'response_sha256':payload_hash(path),'ui_version':ui_version(root),
          'recorded_at':datetime.now(timezone.utc).isoformat(),
          'note':'Network/DOM 대조는 사람의 확인. 이 기록은 응답의 출처를 인증하지 않는다.'}
    path.with_suffix('.meta.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    return meta

def check_record(case,rid,keyword,output=OUTPUT,root=ROOT):
    path=Path(output)/'live'/f'{case}.json'; mp=path.with_suffix('.meta.json')
    require(path.is_file() and mp.is_file(),'missing_capture_record_'+case)
    meta=json.loads(mp.read_text(encoding='utf-8'))
    raw=json.loads(path.read_text(encoding='utf-8-sig'))
    check_response_error(raw)
    require(meta.get('mode')=='manual_network_evidence' and meta.get('contract')==case_contract(case,rid,keyword),'capture_task_changed_'+case)
    require(meta.get('response_sha256')==payload_hash(path) and meta.get('request_id')==raw.get('request_id'),'capture_modified_'+case)
    require(meta.get('ui_version')==ui_version(root),'capture_ui_changed_'+case)
    return raw

def main():
    p=argparse.ArgumentParser();p.add_argument('case',choices=[f'T{i:02d}' for i in range(1,8)])
    p.add_argument('--report-id',type=int,default=63);p.add_argument('--keyword',default='RAG');a=p.parse_args()
    try:
        require(1<=a.report_id<=9007199254740991,'browser_safe_report_id')
        require(1<=len(a.keyword)<=100 and a.keyword==a.keyword.strip() and not any(x in a.keyword for x in ('"','\n','\r')),'keyword_invalid')
        meta=record(a.case,a.report_id,a.keyword)
        print('저장: outputs/live/'+a.case+'.meta.json · Network/DOM 수동 확인 증거 기록');return 0
    except Exception as exc:
        print_failure(failure(exc,phase='record_capture',case=a.case));return 1
if __name__=='__main__':raise SystemExit(main())
