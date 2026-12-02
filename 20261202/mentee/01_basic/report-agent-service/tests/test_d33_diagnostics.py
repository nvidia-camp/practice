"""진단 출력 회귀 검사. DB/GPU/유료 LLM을 호출하지 않는다."""
import json
import httpx
import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app.services.errors import ServiceError, safe_diagnostic
from app.services.validator import parse_answer, citation_ids, citation_diagnostic
from app.schemas.agent import ModelAnswer
from tools.common import expect_http, failure, check_response_error, response_summary
from tools.live_check import direct, begin
from tests.helpers import settings

SECRET = 'SECRET_TEST_DO_NOT_PRINT'

def test_server_reason_preserved():
    raw={'error': {'code':'OUTPUT_CONTRACT_ERROR','message':SECRET,
                   'details':{'reason':'agent_citation','retryable':False,'raw':SECRET}}}
    with pytest.raises(ServiceError) as e:
        expect_http(httpx.Response(500,json=raw),200,'baseline_http')
    d=failure(e.value,lab=1,case='T05',phase='baseline_agent_http')
    assert d['error']['details']['reason']=='agent_citation'
    assert d['diagnostic']['http']['actual']==500
    assert d['diagnostic']['case']=='T05'
    assert d['diagnostic']['location']['function']=='test_server_reason_preserved'
    assert SECRET not in json.dumps(d,ensure_ascii=False)

def test_non_json_http_error():
    with pytest.raises(ServiceError) as e:
        expect_http(httpx.Response(502,text=SECRET),200,'direct_http')
    d=failure(e.value)
    assert d['error']['details']['reason']=='direct_http'
    assert d['diagnostic']['http']['actual']==502
    assert SECRET not in str(d)

def test_unknown_remote_reason_not_copied():
    raw={'error':{'code':'LLM_UNAVAILABLE','message':SECRET,'details':{'reason':SECRET}}}
    with pytest.raises(ServiceError) as e:check_response_error(raw)
    assert SECRET not in str(failure(e.value))
    assert e.value.code=='LLM_UNAVAILABLE'

def test_expected_422_is_not_failure():
    expect_http(httpx.Response(422,json={'error':{'code':'VALIDATION_ERROR'}}),422,'invalid_http')

def test_citation_diagnostic_no_original_content():
    answer=ModelAnswer(status='completed',answer=SECRET,source_ids=['RPT-63'])
    assert not citation_ids(answer,{'RPT-63':{}})
    observed=citation_diagnostic(answer,{'RPT-63':{}})
    assert observed['inline_count']==0 and observed['declared_count']==1
    assert observed['inline_matches_declared'] is False
    assert observed['declared_subset_of_allowed'] is True
    assert SECRET not in str(observed)

def test_parser_reason_and_fields():
    with pytest.raises(ServiceError) as e:parse_answer(json.dumps({'status':'completed','answer':SECRET}))
    d=safe_diagnostic(e.value)
    assert d['reason']=='invalid_model_json' and d['observed']['content_type']=='str'
    assert {'field':'source_ids','type':'missing'} in d['validation_fields']
    assert SECRET not in str(d)

def test_partial_response_summary():
    raw={'status':'incomplete','answer':SECRET,'sources':[],
         'validation':{'required_tools_observed':False,'citations_match_context':True},
         'tool_trace':[{'tool':'lookup_status','status':'found','tool_call_id':SECRET}]}
    with pytest.raises(ServiceError) as e:raise ServiceError('OUTPUT_CONTRACT_ERROR','validation_flags')
    d=failure(e.value,required_tools=['lookup_status','rag_search'],response=response_summary(raw))
    assert d['diagnostic']['required_tools_not_found']==['rag_search']
    assert SECRET not in str(d)

def test_direct_http_failure_keeps_context():
    transport=httpx.MockTransport(lambda r:httpx.Response(500,json=ServiceError('OUTPUT_CONTRACT_ERROR','rag_status_rule').envelope()))
    progress={}
    with httpx.Client(base_url='http://test',transport=transport) as client:
        with pytest.raises(ServiceError) as e:direct(client,63,progress)
    d=failure(e.value,**progress)
    assert d['diagnostic']['phase']=='direct_rag' and d['diagnostic']['endpoint']=='/api/v1/rag/ask'
    assert d['error']['details']['reason']=='rag_status_rule'

def test_server_log_keeps_location_and_contract(caplog):
    class Runtime:
        def __init__(self):self.settings=settings();self.agent=self
        def health(self):return {'mode':'fixture'}
        def close(self):pass
        def ask(self,*args):
            raise ServiceError('OUTPUT_CONTRACT_ERROR','agent_citation',diagnostic={'inline_count':0,'declared_count':1}) from None
    with TestClient(create_app(Runtime)) as client:
        response=client.post('/api/v1/agent/ask',json={'question':'보고서 유형별 등록 건수를 알려줘.'})
    assert response.status_code==500
    assert response.json()==ServiceError('OUTPUT_CONTRACT_ERROR','agent_citation').envelope()
    assert 'D33 HTTP 오류' in caplog.text and 'agent_citation' in caplog.text
    assert 'inline_count' in caplog.text and 'test_d33_diagnostics.py' in caplog.text
    assert 'inline_count' not in response.text

def test_server_unexpected_secret_not_logged(caplog):
    class Runtime:
        def health(self):raise RuntimeError(SECRET)
        def close(self):pass
    with TestClient(create_app(Runtime)) as client:response=client.get('/health')
    assert response.status_code==500 and response.json()['error']['code']=='INTERNAL_ERROR'
    assert 'RuntimeError' in caplog.text and 'test_d33_diagnostics.py' in caplog.text
    assert SECRET not in caplog.text and SECRET not in response.text

def test_validation_unknown_field_not_logged(caplog):
    with TestClient(create_app(lambda:None)) as client:
        response=client.post('/api/v1/agent/ask',json={'question':'보고서 유형별 등록 건수를 알려줘.',SECRET:SECRET})
    assert response.status_code==422
    assert SECRET not in caplog.text and SECRET not in response.text
    assert 'extra_forbidden' in caplog.text


def test_live_runner_persists_failure(monkeypatch, tmp_path, capsys):
    from tools import live_check, common
    monkeypatch.setattr(common,'OUTPUT',tmp_path)
    monkeypatch.setattr(common,'ROOT',tmp_path)
    def fail(a,progress):
        begin(progress,'baseline_agent_http','T05',{'count_reports_by_category'},'/api/v1/agent/ask')
        expect_http(httpx.Response(500,json=ServiceError('OUTPUT_CONTRACT_ERROR','agent_citation').envelope()),200,'baseline_http')
    monkeypatch.setattr(live_check,'execute',fail)
    assert live_check.main(['1','--allow-paid-llm'])==1
    saved=json.loads((tmp_path/'lab_01_live.json').read_text(encoding='utf-8'))
    assert saved['status']=='failed' and saved['diagnostic']['case']=='T05'
    assert saved['error']['details']['reason']=='agent_citation'
    assert 'D33 오류 진단' in capsys.readouterr().out
