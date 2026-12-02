"""D33 CRUD/Indexing: 실제 FastAPI 라우터 + 메모리 Fixture. 실제 PostgreSQL 성공을 의미하지 않는다."""
import hashlib,json
import pytest
from fastapi.testclient import TestClient
from app.schemas.reports import ReportDraft
from app.schemas.agent import Category
from app.services import report_steps as steps
from app.services.report_service import ReportService,WriteScope
from app.services.errors import ServiceError
from tools.demo_server import make_demo_app,FixtureRuntime
from tools.memory_reports import sample_draft,MemoryReports,FixtureEmbedder
from tests.helpers import settings

CATEGORIES=['EXPERIMENT','DAILY_WORK','RESEARCH_PLAN','DATA_PROCESSING','PROMPT','MEETING']

@pytest.fixture
def client():
    with TestClient(make_demo_app()) as c:yield c


def test_api_routes_without_runtime(client):
    spec=client.get('/openapi.json').json()['paths']
    assert {'get','post'} <= set(spec['/api/v1/reports'])
    assert {'get','put','delete'} <= set(spec['/api/v1/reports/{report_id}'])
    assert '/api/v1/reports/{report_id}/index' in spec
    assert '/api/v1/reports/{report_id}/index-status' in spec
    assert '/api/v1/agent/ask' in spec and '/api/v1/rag/ask' in spec
    assert client.get('/api/v1/reports/schema-check').json()['vector_dimension']==384
    assert client.get('/').headers['X-Day33-Mode']=='fixture'

@pytest.mark.parametrize('category',CATEGORIES)
def test_category_contract(category):
    draft=sample_draft(category)
    obj=ReportDraft.model_validate(draft)
    assert obj.category_code==category
    bad={**draft,'details':{}}
    with pytest.raises(ValueError):ReportDraft.model_validate(bad)

@pytest.mark.parametrize('field,value',[('overview','짧음'),('title',''),('author',1),('content',''),('category_code','UNKNOWN')])
def test_invalid_input(field,value,client):
    data=sample_draft();data[field]=value
    assert client.post('/api/v1/reports',json=data).status_code==422


def test_dates():
    d=sample_draft('DAILY_WORK');d['details']['work_date']='2026-02-30'
    with pytest.raises(ValueError):ReportDraft.model_validate(d)
    d=sample_draft('MEETING');d['details']['meeting_at']='2026-12-02T09:30:00'
    with pytest.raises(ValueError):ReportDraft.model_validate(d)


def test_common_values():
    d=ReportDraft.model_validate(sample_draft());assert steps.common_values(d)=={k:getattr(d,k) for k in ['title','author','content','overview']}


def test_next_revision():assert steps.next_revision(1)==2 and steps.next_revision(9)==10


def test_page_offset():assert steps.page_offset(1,20)==0 and steps.page_offset(3,20)==40


def test_prompt_version():assert steps.next_prompt_version(1,True)==2 and steps.next_prompt_version(1,False)==1


@pytest.mark.parametrize('category',CATEGORIES)
def test_crud_roundtrip(category,client):
    payload=sample_draft(category)
    response=client.post('/api/v1/reports',json=payload);assert response.status_code==201,response.json()
    row=response.json();rid=row['report_id'];url=f'/api/v1/reports/{rid}'
    assert row['revision']==1 and row['index_status']=='pending' and row['embedding_fresh'] is False and row['editable']
    assert row['details']==payload['details'] and row['title'].endswith(payload['title'])
    assert client.get(url).json()==row
    listed=client.get('/api/v1/reports',params={'category_code':category,'keyword':payload['title']}).json()
    assert listed['total']==1 and listed['rows'][0]['report_id']==rid
    changed={**payload,'title':'수정된 보고서','revision':1,'content':'수정 내용','overview':'수정한 보고서의 새로운 검색용 개요입니다.'}
    if category=='PROMPT':changed['details']={**payload['details'],'prompt_text':'새 Prompt 원문'}
    result=client.put(url,json=changed);assert result.status_code==200,result.json()
    row=result.json();assert row['revision']==2 and row['content']=='수정 내용' and row['index_status']=='pending'
    if category=='PROMPT':assert row['active_version_no']==2
    assert client.put(url,json=changed).status_code==409
    assert client.delete(url,params={'revision':1}).status_code==409
    assert client.delete(url,params={'revision':2}).json()=={'report_id':rid,'deleted':True}
    assert client.get(url).status_code==404


def test_write_scope(client):
    assert client.get('/api/v1/reports/63').json()['editable'] is False
    assert client.delete('/api/v1/reports/63?revision=1').status_code==403  # Fixture ONLY
    assert client.put('/api/v1/reports/63',json={**sample_draft('RESEARCH_PLAN'),'revision':1}).status_code==403
    assert client.post('/api/v1/reports/63/index',json={'revision':1}).status_code==403
    assert client.post('/api/v1/reports',json=sample_draft(),headers={'Origin':'https://other.invalid'}).status_code==403
    assert client.get('/api/v1/reports/63').status_code==200


def test_category_immutable(client):
    r=client.post('/api/v1/reports',json=sample_draft()).json();u=f"/api/v1/reports/{r['report_id']}"
    assert client.put(u,json={**sample_draft('EXPERIMENT'),'revision':1}).status_code==409
    assert client.get(u).json()['category_code']=='DAILY_WORK'


def test_scope_persistent(tmp_path):
    p=tmp_path/'write_scope.txt';a=WriteScope.load(p);b=WriteScope.load(p)
    assert a.prefix==b.prefix and a.owns(a.tag('test')) and not a.owns('기존 보고서')
    with pytest.raises(ServiceError):a.tag('[D33-123456789abc] 다른 프로젝트')


def test_passage():assert steps.passage_text('개요')=='passage: 개요'


def test_digest():assert steps.overview_digest('한글')==hashlib.sha256('한글'.encode('utf-8')).hexdigest()


def test_vector_literal():assert steps.vector_literal([1,0,-0.5])=='[1.0,0.0,-0.5]'


def test_same_document():
    x={'revision':1,'overview':'old'};assert steps.same_document(x,dict(x));assert not steps.same_document(x,{'revision':2,'overview':'old'});assert not steps.same_document(x,{'revision':1,'overview':'new'})


def test_index_lifecycle(client):
    draft=sample_draft();r=client.post('/api/v1/reports',json=draft).json();rid=r['report_id'];url=f'/api/v1/reports/{rid}'
    r=client.post(url+'/index',json={'revision':1}).json();assert r['embedding_fresh'] and r['index_status']=='ready'
    out=client.post('/api/v1/rag/ask',json={'question':f'보고서 {rid}번의 핵심 내용을 알려줘.'}).json()
    assert out['sources'][0]['revision']==1 and out['request_id'].startswith('fixture')
    changed={**draft,'overview':'새로운 개요를 작성하고 다시 임베딩을 생성해야 합니다.','revision':1}
    r=client.put(url,json=changed).json();assert r['revision']==2 and not r['embedding_fresh']
    assert client.post(url+'/index',json={'revision':1}).status_code==409
    out=client.post('/api/v1/rag/ask',json={'question':f'보고서 {rid}번의 핵심 내용을 알려줘.'}).json();assert out['status']=='insufficient_evidence'
    r=client.post(url+'/index',json={'revision':2}).json();assert r['embedding_fresh'] and r['revision']==2
    out=client.post('/api/v1/rag/ask',json={'question':f'보고서 {rid}번의 핵심 내용을 알려줘.'}).json();assert out['sources'][0]['revision']==2
    assert client.delete(url,params={'revision':2}).status_code==200
    assert client.get(url).status_code==404


def test_index_failure_preserves_original():
    repo=MemoryReports()
    class Bad:
        def encode_passage(self,*args):raise ServiceError('EMBEDDING_UNAVAILABLE','model_error')
    service=ReportService(repo,Bad(),settings());draft=ReportDraft.model_validate(sample_draft())
    r=service.create(draft)
    with pytest.raises(ServiceError):service.index(r['report_id'],1)
    after=service.get(r['report_id']);assert after['index_status']=='failed' and after['content']==r['content'] and not after['embedding_fresh']


def test_concurrent_update_during_embedding():
    from app.schemas.reports import ReportUpdate
    repo=MemoryReports();draft=sample_draft();r=repo.create(ReportDraft.model_validate(draft))
    class Concurrent:
        def encode_passage(self,*args):
            repo.update(r['report_id'],ReportUpdate.model_validate({**draft,'revision':1,'overview':'다른 요청에서 수정한 새로운 검색용 개요입니다.'}))
            return [1.0]+[0.0]*383
    service=ReportService(repo,Concurrent(),settings())
    with pytest.raises(ServiceError,match='REPORT_CONFLICT'):service.index(r['report_id'],1)
    after=service.get(r['report_id']);assert after['revision']==2 and after['index_status']=='pending' and not after['embedding_fresh']


def test_prompt_history():
    from app.schemas.reports import ReportUpdate
    repo=MemoryReports();d=sample_draft('PROMPT');r=repo.create(ReportDraft.model_validate(d));rid=r['report_id']
    first=d['details']['prompt_text'];r=repo.update(rid,ReportUpdate.model_validate({**d,'revision':1}))
    assert r['active_version_no']==1 and repo.prompt_history[rid]==[first]
    r=repo.update(rid,ReportUpdate.model_validate({**d,'revision':2,'details':{**d['details'],'prompt_text':'새 원문'}}))
    assert r['active_version_no']==2 and repo.prompt_history[rid]==[first,'새 원문']


def test_e5_prefix_with_stub(monkeypatch):
    # 실제 E5 클래스의 동일 모델 재사용·prefix 전달 경로만 대체 모델로 검증.
    import app.rag.embeddings as em
    from app.services.metrics import Meter
    from types import SimpleNamespace
    monkeypatch.setattr(em,'require_cuda',lambda:'cuda:0')
    e=em.E5(SimpleNamespace());calls=[]
    class Model:
        device='cuda:0'
        def encode(self,value,**kwargs):
            calls.append(value);assert kwargs['normalize_embeddings'];return SimpleNamespace(tolist=lambda:[1.0]+[0.0]*383)
    e.model=Model();m=Meter(settings())
    e.encode('질문',m);e.encode_passage('개요',m)
    assert calls==['query: 질문','passage: 개요']


def test_schema_failure_prevents_write():
    class Wrong(MemoryReports):
        def check_schema(self):raise ServiceError('DB_SCHEMA_MISMATCH','report_schema_mismatch')
    repo=Wrong();service=ReportService(repo,FixtureEmbedder(),settings())
    with pytest.raises(ServiceError):service.create(ReportDraft.model_validate(sample_draft()))
    assert set(repo.rows)=={63}


def test_summary_and_zero(client):
    r=client.get('/api/v1/reports/summary').json()['rows']
    assert len(r)==6 and sum(x['report_count'] for x in r)==1 and any(x['report_count']==0 for x in r)
