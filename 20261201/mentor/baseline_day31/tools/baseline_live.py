"""전날 비교 프로젝트를 별도 프로세스에서 실행. 현재 환경변수는 부모에서 상속."""
import argparse,json
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import create_app
from app.core.runtime import Runtime
from tools.common import require,safe_error

def main():
    p=argparse.ArgumentParser();p.add_argument('--report-id',type=int,required=True);p.add_argument('--output',required=True);a=p.parse_args();rid=a.report_id
    try:
        with TestClient(create_app(),raise_server_exceptions=False) as c:
            h=c.get('/health');require(h.status_code==200,'baseline_health')
            q=f'보고서 {rid}번의 핵심 내용을 알려줘.'
            r=c.post('/api/v1/rag/ask',json={'question':q});require(r.status_code==200,'baseline_rag_http');d=r.json();require(d['status']=='completed' and {s['report_id'] for s in d['sources']}=={rid},'baseline_rag')
            b=c.post('/api/v1/agent/ask',json={'question':f'보고서 {rid}번의 핵심 내용과 현재 인덱싱 상태를 알려줘.'});require(b.status_code==200,'baseline_agent_http');v=b.json();require(v['status']=='completed' and {'rag_search','lookup_status'}<={t['tool'] for t in v['tool_trace'] if t['status']=='found'},'baseline_agent')
            require({s['report_id'] for s in v['sources']}=={rid},'baseline_agent_source')
        path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps({'mode':'actual_day31_testclient','status':'passed','rag':d,'agent':v},ensure_ascii=False,indent=2),encoding='utf-8');return 0
    except Exception as exc: print(safe_error(exc));return 1
if __name__=='__main__':raise SystemExit(main())
