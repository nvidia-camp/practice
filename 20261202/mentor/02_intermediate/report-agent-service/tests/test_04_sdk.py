"""실제 LangChain SDK의 Agent loop를 결정적 Fake Chat Model로 검사. 유료 호출 없음."""
import pytest
pytest.importorskip('langchain');pytest.importorskip('langchain_core');pytest.importorskip('langchain_openai')
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration,ChatResult
from app.agent import AgentService
from app.schemas.agent import AskRequest
from app.services.metrics import Meter
from tests.helpers import Repo,settings

class ScriptedModel(BaseChatModel):
    responses: list
    registered: list[str]=[]
    @property
    def _llm_type(self):return 'day32-test'
    def bind_tools(self,tools,**kwargs):
        self.registered=[t.name for t in tools];return self
    def _generate(self,messages,stop=None,run_manager=None,**kwargs):
        assert self.responses,'unexpected_model_call'
        return ChatResult(generations=[ChatGeneration(message=self.responses.pop(0))])

def call(name,args,cid):return AIMessage(content='',tool_calls=[{'name':name,'args':args,'id':cid,'type':'tool_call'}])
def end():return AIMessage(content='{"status":"completed","answer":"완료","source_ids":[]}')

def test_agent_register_and_count():
    repo=Repo();cfg=settings();meter=Meter(cfg);model=ScriptedModel(responses=[call('count_reports_by_category',{},'c1'),end()]);service=AgentService(cfg,repo,None,lambda:model)
    out=service.ask('test',AskRequest(question='보고서 유형별 등록 건수를 알려줘.'),meter)
    assert out['status']=='completed' and len(model.registered)==5 and len(repo.calls)==1
    assert 'RESEARCH_PLAN: 3건' in out['answer'] and meter.model_calls==2 and meter.tool_calls==1

def test_sequential_agent_actual_sdk():
    repo=Repo();cfg=settings();meter=Meter(cfg);model=ScriptedModel(responses=[call('search_by_title',{'keyword':'RAG'},'c1'),call('get_report_detail',{'report_id':63},'c2'),end()]);service=AgentService(cfg,repo,None,lambda:model)
    out=service.ask('test',AskRequest(question='제목에 RAG가 들어간 보고서를 찾아서 첫 번째 보고서의 상세 내용을 알려줘.'),meter)
    assert out['status']=='completed' and [x[0] for x in repo.calls]==['title','detail'] and meter.model_calls==3
