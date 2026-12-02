"""실습 06: 실제 SDK Loop에서 제한·실패를 ScriptedModel로 재현(유료 호출 없음)."""
import pytest
pytest.importorskip('langchain');pytest.importorskip('langchain_core');pytest.importorskip('langchain_openai')
from app.agent import AgentService
from app.schemas.agent import AskRequest
from app.services.errors import ServiceError
from app.services.metrics import Meter
from tests.helpers import Repo,settings
from tests.test_04_sdk import ScriptedModel,call,end
from langchain_core.messages import AIMessage

Q='보고서 유형별 등록 건수를 알려줘.'


def test_sdk_model_call_limit():
    cfg=settings();cfg.max_model_calls=1;repo=Repo();meter=Meter(cfg)
    model=ScriptedModel(responses=[call('count_reports_by_category',{},'c1'),end()])
    with pytest.raises(ServiceError,match='EXECUTION_LIMIT'):
        AgentService(cfg,repo,None,lambda:model).ask('fixture',AskRequest(question=Q),meter)
    assert meter.model_calls<=1 and meter.tool_calls<=cfg.max_tool_calls


def test_sdk_tool_call_limit():
    cfg=settings();cfg.max_tool_calls=1;repo=Repo();meter=Meter(cfg)
    model=ScriptedModel(responses=[call('count_reports_by_category',{},'c1'),call('count_reports_by_category',{},'c2'),end()])
    with pytest.raises(ServiceError,match='EXECUTION_LIMIT'):
        AgentService(cfg,repo,None,lambda:model).ask('fixture',AskRequest(question=Q),meter)
    assert meter.tool_calls<=1 and len(repo.calls)<=1


def test_sdk_model_timeout():
    class TimedOut(ScriptedModel):
        def _generate(self,*args,**kwargs):raise TimeoutError('fixture-secret')
    cfg=settings();repo=Repo();meter=Meter(cfg);model=TimedOut(responses=[])
    with pytest.raises(ServiceError,match='LLM_TIMEOUT') as exc:
        AgentService(cfg,repo,None,lambda:model).ask('fixture',AskRequest(question=Q),meter)
    assert exc.value.http_status==504 and 'fixture-secret' not in str(exc.value.envelope())
    assert not repo.calls


def test_schema_rejection_not_sql_execution():
    cfg=settings();repo=Repo();meter=Meter(cfg)
    model=ScriptedModel(responses=[call('count_reports_by_category',{'category_code':'INVALID'},'c1'),end()])
    out=AgentService(cfg,repo,None,lambda:model).ask('fixture',AskRequest(question=Q),meter)
    assert out['status']=='incomplete' and not repo.calls and not meter.ledger
