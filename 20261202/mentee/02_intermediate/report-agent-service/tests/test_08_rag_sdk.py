import pytest
pytest.importorskip('langchain_core')
from tests.rag_sdk_helpers import make_pipeline,answer
from langchain_core.messages import AIMessage
from app.services.metrics import Meter
from app.services.errors import ServiceError

Q='보고서 63번의 핵심 내용'

def test_actual_lcel_stub_model():
    p=make_pipeline();m=Meter(p.settings)
    out=p.run(Q,Q,None,3,m)
    assert out['status']=='found' and out['sources'][0]['source_id']=='RPT-63' and m.model_calls==1

def test_empty_skips_model():
    p=make_pipeline(empty=True);m=Meter(p.settings)
    def forbidden():raise AssertionError('LLM must not run')
    p.model_factory=forbidden
    assert p.run(Q,Q,None,3,m)['status']=='not_found' and m.model_calls==0

@pytest.mark.parametrize('content',['not-json',answer('RPT-999999')])
def test_model_output_error(content):
    p=make_pipeline([AIMessage(content=content)])
    with pytest.raises(ServiceError,match='OUTPUT_CONTRACT_ERROR'):p.run(Q,Q,None,3,Meter(p.settings))

def test_model_initialization_timeout():
    p=make_pipeline()
    def fail():raise TimeoutError('fixture secret')
    p.model_factory=fail
    with pytest.raises(ServiceError,match='LLM_TIMEOUT') as e:p.run(Q,Q,None,3,Meter(p.settings))
    assert 'fixture secret' not in str(e.value.envelope())



def test_compound_actual_sdk_shared_meter():
    pytest.importorskip('langchain');pytest.importorskip('langchain_openai')
    from tests.rag_sdk_helpers import FakeToolModel,Repo,Emb,Rank,answer
    from app.core.runtime import Runtime
    from app.core.settings import Settings
    from app.schemas.agent import AskRequest
    calls=[{'id':'r1','name':'rag_search','args':{'query':'보고서 63 핵심 내용','k':1},'type':'tool_call'},
           {'id':'s1','name':'lookup_status','args':{'report_id':63},'type':'tool_call'}]
    agent_model=FakeToolModel(responses=[AIMessage(content='',tool_calls=calls),AIMessage(content=answer())])
    rag_model=FakeToolModel(responses=[AIMessage(content=answer())]);models=iter([agent_model,rag_model])
    runtime=Runtime(Settings('','fixture','fixture'),Repo(),Emb(),Rank(),lambda:next(models))
    m=Meter(runtime.settings)
    out=runtime.agent.ask('fixture',AskRequest(question='보고서 63번의 핵심 내용과 인덱싱 상태를 알려줘.'),m)
    assert out['status']=='completed' and {x['tool'] for x in out['tool_trace']}=={'rag_search','lookup_status'}
    assert m.model_calls==3 and m.tool_calls==2 and set(m.ledger)=={'r1','s1'}
    assert 'revision=1' in out['answer'] and out['tool_results'][0]['data']['report_id']==63
