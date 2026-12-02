import copy
import pytest
from app.services.validator import finalize
from app.services.task import task_spec
from app.services.errors import ServiceError
from app.schemas.agent import ModelAnswer
from tools.verify import verify_answer
from tools.live_contract import validate_live
from tests.helpers import Repo,entry,trace,answer,title_detail

def count_response():
    repo=Repo();spec=task_spec('보고서 유형별 등록 건수를 알려줘.');e=entry('count_reports_by_category',{'category_code':None},repo.count_reports_by_category(None));return repo,finalize('r',spec,answer(),trace([e]),[e],0,None)

def test_count_actual_not_model_claim():
    repo,out=count_response();assert 'RESEARCH_PLAN: 3건' in out['answer'];assert verify_answer(out,{'count_reports_by_category'}).status=='completed';assert validate_live(out,{'count_reports_by_category'},63,repo,'RAG').status=='completed'

def test_wrong_counts_detected():
    repo,out=count_response();out['tool_results'][0]['data']['rows'][0]['report_count']=999
    with pytest.raises(ServiceError):validate_live(out,{'count_reports_by_category'},63,repo,'RAG')

def test_sequential_acceptance():
    spec,e=title_detail();out=finalize('r',spec,answer(),trace(e),e,0,None);assert verify_answer(out,spec.required).status=='completed'

@pytest.mark.parametrize('mutation',['incomplete','missing_trace','duplicate_trace','citation','missing_result'])
def test_bad_api_response(mutation):
    repo,out=count_response()
    if mutation=='incomplete':out['status']='incomplete'
    elif mutation=='missing_trace':out['tool_trace']=[]
    elif mutation=='duplicate_trace':out['tool_trace']*=2
    elif mutation=='citation':out['answer']='[RPT-999]'
    else:out['tool_results']=[]
    with pytest.raises(ServiceError):verify_answer(out,{'count_reports_by_category'})

def test_partial_completion():
    spec,e=title_detail();out=finalize('r',spec,answer(),trace(e[:1]),e[:1],0,None);assert out['status']=='incomplete'

def test_invalid_citation():
    repo,out=count_response();spec=task_spec('보고서 유형별 등록 건수를 알려줘.')
    with pytest.raises(ServiceError):finalize('r',spec,ModelAnswer(status='completed',answer='[RPT-99]',source_ids=['RPT-99']),[],[],0,None)

def test_rag_source_and_citation():
    spec=task_spec('보고서 63번의 핵심 내용을 알려줘.')
    source={'source_id':'RPT-63','report_id':63,'title':'RAG 연구','category_code':'RESEARCH_PLAN','revision':1}
    r={'status':'found','query':'보고서 63','answer':'근거 [RPT-63]','sources':[source]}
    e=entry('rag_search',{'query':'보고서 63','category_code':None,'k':3},r)
    out=finalize('r',spec,ModelAnswer(status='completed',answer='근거 [RPT-63]',source_ids=['RPT-63']),trace([e]),[e],0,None)
    assert verify_answer(out,{'rag_search'},63).status=='completed'
    with pytest.raises(ServiceError):verify_answer(out,{'rag_search'},64)

def test_missing_and_not_found_are_distinct():
    spec=task_spec('보고서 63번의 상세 정보를 알려줘.')
    e=entry('get_report_detail',{'report_id':63},{'status':'not_found','report_id':63})
    out=finalize('r',spec,answer(),trace([e]),[e],0,None)
    assert out['status']=='insufficient_evidence' and not out['sources']
    out=finalize('r',spec,answer(),[],[],0,None)
    assert out['status']=='incomplete'


@pytest.mark.parametrize('mutation',['duplicate_sql_result','false_citation_flag','wrong_answer_count'])
def test_additional_verifier_contract(mutation):
    repo,out=count_response()
    if mutation=='duplicate_sql_result':out['tool_results']*=2
    elif mutation=='false_citation_flag':out['validation']['citations_match_context']=False
    else:out['answer']='RESEARCH_PLAN: 999건'
    with pytest.raises(ServiceError):
        validate_live(out,{'count_reports_by_category'},63,repo,'RAG')
    if mutation!='wrong_answer_count':
        with pytest.raises(ServiceError):verify_answer(out,{'count_reports_by_category'})


def test_missing_status_real_result_contract():
    class MissingRepo(Repo):
        def lookup(self,rid,category=None):return {'status':'not_found','report_id':rid}
    repo=MissingRepo();rid=999999;spec=task_spec(f'보고서 {rid}번의 현재 인덱싱 상태를 알려줘.')
    e=entry('lookup_status',{'report_id':rid},repo.lookup(rid))
    out=finalize('r',spec,answer(),trace([e]),[e],0,None)
    assert validate_live(out,spec.required,rid,repo,'RAG',missing=True).status=='insufficient_evidence'
    out['validation']['required_tools_observed']=False
    with pytest.raises(ServiceError):validate_live(out,spec.required,rid,repo,'RAG',missing=True)
