import json
from types import SimpleNamespace as M
import pytest
from app.services.task import RequestScope
from app.services.validator import trace_from_messages,finalize
from app.schemas.agent import AskResponse
from app.services.errors import ServiceError
from tools.verify import sequential
from tests.helpers import title_detail,trace,answer

def test_before_and_after_refresh():
    spec,entries=title_detail();scope=RequestScope(spec,None)
    assert not scope.allows('get_report_detail',{'report_id':63})
    scope.refresh(entries[:1]);assert scope.allows('get_report_detail',{'report_id':63})
    assert not scope.allows('get_report_detail',{'report_id':64})

def test_changed_target():
    spec,entries=title_detail();scope=RequestScope(spec,None);scope.refresh(entries[:1]);entries[0]['result']['rows'][0]['report_id']=64
    with pytest.raises(ServiceError):scope.refresh(entries[:1])

def test_finalize_and_student_verifier():
    spec,entries=title_detail();out=AskResponse.model_validate(finalize('test',spec,answer(),trace(entries),entries,0,None))
    assert out.status=='completed' and sequential(out)==63

def test_same_round_rejected():
    spec,entries=title_detail();entries[1]['round']=1
    with pytest.raises(ServiceError):finalize('test',spec,answer(),trace(entries),entries,0,None)

def test_message_ledger():
    spec,entries=title_detail();e=entries[0];call={'id':'c1','name':e['name'],'args':e['args']['requested']}
    a=M(type='ai',tool_calls=[call],invalid_tool_calls=[]);b=M(type='tool',tool_call_id='c1',name=e['name'],status='success',content=json.dumps(e['result']))
    ledger={'c1':{k:e[k] for k in ('name','result','args')}}
    t,o=trace_from_messages([a,b],ledger);assert t[0]['status']=='found' and o[0]['round']==1
    with pytest.raises(ServiceError):trace_from_messages([a],ledger)
    b.content='{}'
    with pytest.raises(ServiceError):trace_from_messages([a,b],ledger)
