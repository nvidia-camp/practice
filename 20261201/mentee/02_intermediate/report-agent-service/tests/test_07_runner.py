"""실습 07 실행기 자체 검사: 네트워크/DB/LLM 없이 실제 분기와 HTTP 계약을 검증."""
import argparse
import pytest
import httpx
from app.services.errors import ServiceError
from app.services.task import task_spec
from app.services.validator import finalize
from tests.helpers import Repo,settings,entry,trace,answer
from tools import run_lab

@pytest.mark.parametrize('rag_ok',[True,False])
def test_stage07_checks_both_apis(monkeypatch,rag_ok):
    from app.core import settings as config
    from app.db import connection,repository
    from tools import check_report_db
    repo=Repo();cfg=settings();posted=[];saved={}
    class DB:
        def __init__(self,*_):pass
        def close(self):pass
    monkeypatch.setattr(config,'load_settings',lambda:cfg)
    monkeypatch.setattr(connection,'Database',DB)
    monkeypatch.setattr(repository,'Repository',lambda _:repo)
    monkeypatch.setattr(check_report_db,'check_ids',lambda *_:{'eligible':True,'missing_id_confirmed':True})
    monkeypatch.setattr(run_lab,'save',lambda name,value:saved.update({name:value}))
    e=entry('count_reports_by_category',{'category_code':None},repo.count_reports_by_category(None))
    raw=finalize('fixture',task_spec('보고서 유형별 등록 건수를 알려줘.'),answer(),trace([e]),[e],0,None)
    source={'source_id':'RPT-63','report_id':63,'title':'fixture','category_code':'RESEARCH_PLAN','revision':1}
    direct={'request_id':'fixture-rag','status':'completed' if rag_ok else 'insufficient_evidence',
            'answer':'근거 [RPT-63]' if rag_ok else '근거 부족','sources':[source] if rag_ok else [],'latency_ms':0.0}
    class Client:
        def __init__(self,**kwargs):pass
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def get(self,path):return httpx.Response(200,json={'info':{'title':'Day32 Report Agent Service'}} if path=='/openapi.json' else {})
        def post(self,path,json):
            posted.append(path)
            return httpx.Response(200,json=raw if path=='/api/v1/agent/ask' else direct)
    monkeypatch.setattr(httpx,'Client',Client)
    opts=argparse.Namespace(allow_paid_llm=True,report_id=63,missing_id=999999,keyword='RAG',http_timeout=10)
    if rag_ok:assert run_lab.live(7,opts)['status']=='passed'
    else:
        with pytest.raises(ServiceError):run_lab.live(7,opts)
    assert posted==['/api/v1/agent/ask','/api/v1/rag/ask']
    assert 'live_07_direct_rag.json' in saved
