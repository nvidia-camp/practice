import json
import pytest
pytest.importorskip('langchain')
pytest.importorskip('langchain_core')
from app.tools.title_tool import make_title_search_tool
from app.tools.detail_tool import make_report_detail_tool
from app.tools.count_tool import make_category_count_tool
from app.services.metrics import Meter
from app.services.task import RequestScope,task_spec
from tests.helpers import Repo,settings

@pytest.mark.parametrize('factory,q,args,name',[
(make_title_search_tool,'제목에 RAG가 들어간 보고서를 찾아줘.',{'keyword':'RAG','limit':2},'search_by_title'),
(make_report_detail_tool,'보고서 63번의 상세 정보를 알려줘.',{'report_id':63},'get_report_detail'),
(make_category_count_tool,'보고서 유형별 등록 건수를 알려줘.',{},'count_reports_by_category')])
def test_sdk_tool(factory,q,args,name):
    repo=Repo();meter=Meter(settings());tool=factory(repo,RequestScope(task_spec(q),None),meter)
    assert 'tool_call_id' not in tool.tool_call_schema.model_json_schema().get('properties',{})
    msg=tool.invoke({'type':'tool_call','id':'c1','name':name,'args':args})
    assert msg.tool_call_id=='c1' and json.loads(msg.content)['status']=='found'
    assert meter.ledger['c1']['result']==json.loads(msg.content) and len(repo.calls)==1

def test_scope_reject_before_sql():
    repo=Repo();meter=Meter(settings());tool=make_report_detail_tool(repo,RequestScope(task_spec('보고서 63번의 상세 정보를 알려줘.'),None),meter)
    msg=tool.invoke({'type':'tool_call','id':'bad','name':tool.name,'args':{'report_id':64}})
    assert msg.status=='error' and not repo.calls and not meter.ledger
