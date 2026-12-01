"""실습 02/04: 실제 Tool의 공개 Schema를 확인. SQL·LLM 호출 없음."""
from types import SimpleNamespace
from app.schemas.tool_inputs import INPUTS
from app.schemas.agent import RagResult, StatusResult, TitleResult, DetailResult, CountResult


def contract_schemas():
    outputs=dict(zip(INPUTS,(RagResult,StatusResult,TitleResult,DetailResult,CountResult)))
    return {name:{'input':schema.model_json_schema(),'output':outputs[name].model_json_schema()} for name,schema in INPUTS.items()}


def sdk_schemas():
    from app.tools.rag_tool import make_rag_tool
    from app.tools.db_tool import make_db_tool
    from app.tools.title_tool import make_title_search_tool
    from app.tools.detail_tool import make_report_detail_tool
    from app.tools.count_tool import make_category_count_tool
    # Factory 생성만 수행. 이 객체는 실제 Tool 실행에 사용하지 않는다.
    scope=SimpleNamespace(category=None)
    tools=[make_rag_tool(None,SimpleNamespace(retrieve_k=8),'',scope,None),
           make_db_tool(None,scope,None),make_title_search_tool(None,scope,None),
           make_report_detail_tool(None,scope,None),make_category_count_tool(None,scope,None)]
    return {t.name:{'description':t.description,'input':t.tool_call_schema.model_json_schema()} for t in tools}
