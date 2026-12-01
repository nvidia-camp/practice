from types import SimpleNamespace
from fastapi.testclient import TestClient
from app.main import create_app
from app.services.task import task_spec
from app.services.validator import finalize
from app.services.errors import ServiceError
from tests.helpers import Repo,settings,entry,trace,answer

class Runtime:
    def __init__(self):self.settings=settings();self.agent=self;self.rag_service=self;self.closed=False;self.calls=[]
    def health(self):return {'db':'fixture','llm_live_verified':False}
    def close(self):self.closed=True
    def ask(self,*args):
        if len(args)==1:
            return {'request_id':'r','status':'insufficient_evidence','answer':'근거 없음','sources':[],'latency_ms':0.0}
        rid,body,meter=args;self.calls.append(meter);spec=task_spec(body.question)
        e=entry('count_reports_by_category',{'category_code':None},Repo().count_reports_by_category(None));return finalize(rid,spec,answer(),trace([e]),[e],0,None)

def test_http_and_di():
    r=Runtime()
    with TestClient(create_app(lambda:r)) as c:
        for _ in range(2):
            response=c.post('/api/v1/agent/ask',json={'question':'보고서 유형별 등록 건수를 알려줘.'});assert response.status_code==200
            assert response.json()['tool_results'][0]['data']['rows']
        assert r.calls[0] is not r.calls[1]
        assert c.post('/api/v1/rag/ask',json={'question':'보고서 내용을 알려줘.'}).json()['status']=='insufficient_evidence'
    assert r.closed

def test_422_before_runtime():
    def bad():raise AssertionError('runtime should not run')
    with TestClient(create_app(bad)) as c:
        assert c.post('/api/v1/agent/ask',json={'question':''}).status_code==422
        assert c.post('/api/v1/agent/ask',json={'question':'보고서 0번의 상세 정보를 알려줘.'}).status_code==422

def test_safe_failure():
    r=Runtime()
    def bad(*args):raise RuntimeError('SECRET_TEST')
    r.ask=bad
    with TestClient(create_app(lambda:r)) as c:
        x=c.post('/api/v1/agent/ask',json={'question':'보고서 유형별 등록 건수를 알려줘.'})
        assert x.status_code==500 and 'SECRET_TEST' not in x.text


def test_timeout_actual_http_contract():
    from fastapi.testclient import TestClient
    from app.main import create_app
    from app.services.errors import llm_error
    class Runtime:
        def __init__(self): self.settings=settings();self.agent=self
        def health(self):return {'mode':'fixture'}
        def close(self):pass
        def ask(self,*args):raise llm_error(TimeoutError('fixture-secret'))
    with TestClient(create_app(Runtime)) as client:
        out=client.post('/api/v1/agent/ask',json={'question':'보고서 유형별 등록 건수를 알려줘.'})
    assert out.status_code==504 and out.json()['error']['code']=='LLM_TIMEOUT'
    assert 'fixture-secret' not in out.text
