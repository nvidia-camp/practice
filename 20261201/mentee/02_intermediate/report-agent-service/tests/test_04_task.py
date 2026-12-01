import pytest
from app.services.task import task_spec,task_report_ids,RequestScope
from app.services.errors import ServiceError
@pytest.mark.parametrize('q,tools',[
('보고서 63번의 핵심 내용을 알려줘.',{'rag_search'}),('보고서 63번의 현재 인덱싱 상태를 알려줘.',{'lookup_status'}),('제목에 RAG가 들어간 보고서를 찾아줘.',{'search_by_title'}),('보고서 63번의 상세 정보를 알려줘.',{'get_report_detail'}),('보고서 유형별 등록 건수를 알려줘.',{'count_reports_by_category'}),('제목에 RAG가 들어간 보고서를 찾아서 첫 번째 보고서의 상세 내용을 알려줘.',{'search_by_title','get_report_detail'}),('보고서 63번의 핵심 내용과 현재 인덱싱 상태를 알려줘.',{'rag_search','lookup_status'}),('제목에 "상세 내용"이 포함된 보고서를 찾아줘.',{'search_by_title'}),('제목에 "RPT-0"이 들어간 보고서를 찾아줘.',{'search_by_title'})])
def test_spec(q,tools):assert task_spec(q).required==tools

def test_invalid_id():
    with pytest.raises(ServiceError):task_report_ids('보고서 0번의 상세 정보를 알려줘.')

def test_no_generic_router():assert task_spec('안녕하세요') is None

def test_category_scope():
    scope=RequestScope(task_spec('제목에 RAG가 들어간 보고서를 찾아줘.'),'PROMPT')
    assert scope.allows('search_by_title',{'keyword':'RAG','category_code':None})
    assert not scope.allows('search_by_title',{'keyword':'RAG','category_code':'MEETING'})
    assert not scope.allows('search_by_title',{'keyword':'CNN','category_code':'PROMPT'})
    assert not scope.allows('lookup_status',{'report_id':63})

def test_five_factories_static_contract():
    # SDK 미설치 환경에서도 등록 코드 구조는 확인할 수 있다. 실제 create_agent 테스트는 별도.
    import ast
    from pathlib import Path
    source=Path(__file__).resolve().parents[1]/'app/agent.py'
    node=ast.parse(source.read_text(encoding='utf-8'))
    assigned=[n.value for n in ast.walk(node) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='tools' for t in n.targets)]
    assert len(assigned)==1 and isinstance(assigned[0],ast.List)
    assert [x.func.id for x in assigned[0].elts]==['make_rag_tool','make_db_tool','make_title_search_tool','make_report_detail_tool','make_category_count_tool']
