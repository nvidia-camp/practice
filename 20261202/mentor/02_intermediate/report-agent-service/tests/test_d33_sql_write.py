"""실제 Repository의 SQL 구성/바인딩/트랜잭션 경계를 대체 Connection으로 검사한다.
PostgreSQL에서 실제 SQL 실행을 검증하는 테스트는 별도의 Live 단계다.
"""
from contextlib import contextmanager
import pytest
from app.db.report_repository import ReportRepository,CASCADE,db_detail_values
from app.services.report_service import WriteScope
from app.schemas.reports import ReportDraft,ReportUpdate,DETAILS
from tools.memory_reports import sample_draft
from app.services.errors import ServiceError

class Result:
    def __init__(self,value):self.value=value
    def scalar_one(self):return self.value
    def scalar_one_or_none(self):return self.value

class DB:
    def __init__(self):self.calls=[];self.committed=False;self.rolled_back=False;self.fail_at=None
    def execute(self,sql,params=None):
        s=str(sql);self.calls.append((s,params or {}))
        if self.fail_at and self.fail_at in s:raise ServiceError('DB_UNAVAILABLE','report_write_failed')
        if 'RETURNING report_id' in s or 'FOR UPDATE' in s:return Result(901)
        return Result(0)
    @contextmanager
    def write(self):
        try:yield self
        except Exception:self.rolled_back=True;raise
        else:self.committed=True

@pytest.mark.parametrize('category',list(DETAILS))
def test_real_repo_create_sql(category,monkeypatch):
    db=DB();scope=WriteScope('[D33-0123456789ab] ');r=ReportRepository(db,scope)
    monkeypatch.setattr(r,'_detail',lambda conn,rid:{'report_id':rid})
    payload=sample_draft(category,"O'Brien'); DROP TABLE reports; --")
    draft=ReportDraft.model_validate(payload);row=r.create(draft)
    assert row['report_id']==901 and db.committed
    assert 'INSERT INTO public.reports' in db.calls[0][0]
    table,fields=DETAILS[category];sql,params=db.calls[1]
    assert 'INSERT INTO public.'+table in sql and params['title'].endswith(payload['title'])
    assert payload['title'] not in sql and ':title' in sql
    assert all(key in params for key in fields)
    if category=='PROMPT':assert 'INSERT INTO public.prompt_versions' in db.calls[2][0]


def test_real_repo_detail_insert_failure_rolls_back(monkeypatch):
    db=DB();r=ReportRepository(db,WriteScope('[D33-0123456789ab] '))
    db.fail_at='INSERT INTO public.daily_work_reports'
    with pytest.raises(ServiceError):r.create(ReportDraft.model_validate(sample_draft()))
    assert db.rolled_back and not db.committed


def test_real_repo_update_protects_existing(monkeypatch):
    db=DB();r=ReportRepository(db,WriteScope('[D33-0123456789ab] '))
    monkeypatch.setattr(r,'_detail',lambda c,rid:{'editable':False,'revision':1})
    with pytest.raises(ServiceError,match='WRITE_SCOPE_DENIED'):r.update(901,ReportUpdate.model_validate({**sample_draft(),'revision':1}))
    assert len(db.calls)==1 and 'FOR UPDATE' in db.calls[0][0] and db.rolled_back


def test_real_repo_update_and_vector_sql(monkeypatch):
    db=DB();r=ReportRepository(db,WriteScope('[D33-0123456789ab] '));draft=sample_draft()
    current={'report_id':901,'editable':True,'revision':1,'category_code':'DAILY_WORK','overview':draft['overview'],'embedding_fresh':False}
    monkeypatch.setattr(r,'_detail',lambda c,rid:dict(current))
    r.update(901,ReportUpdate.model_validate({**draft,'revision':1}))
    assert "index_status='pending'" in db.calls[-1][0] and db.calls[-1][1]['revision']==2
    db.calls.clear();current['embedding_fresh']=True
    r.store_vector(current,[1.0]+[0.0]*383)
    sql,params=db.calls[1]
    assert 'ON CONFLICT(report_id)' in sql and 'CAST(:vec AS public.vector)' in sql
    assert params['revision']==1 and len(params['digest'])==64 and len(params['vec'].strip('[]').split(','))==384
    assert "index_status='ready'" in db.calls[2][0]


def test_real_repo_delete_checks_all_dependents(monkeypatch):
    db=DB();r=ReportRepository(db,WriteScope('[D33-0123456789ab] '))
    monkeypatch.setattr(r,'_detail',lambda c,rid:{'editable':True,'revision':1})
    assert r.delete(901,1)=={'report_id':901,'deleted':True}
    assert 'DELETE FROM public.reports' in db.calls[1][0]
    assert {s.split('FROM public.')[1].split()[0] for s,_ in db.calls[2:]}==set(CASCADE)
    assert db.committed


def test_database_read_write_modes():
    from app.db.connection import Database
    class FakeConnection:
        def __init__(self):self.sql=[];self.completed=[]
        def execute(self,query):self.sql.append(str(query))
        @contextmanager
        def begin(self):
            try:yield self
            except Exception:self.completed.append('rollback');raise
            else:self.completed.append('commit')
    c=FakeConnection()
    class Engine:
        @contextmanager
        def connect(self):yield c
    db=Database.__new__(Database);db.engine=Engine()
    with db.read():pass
    with db.write():pass
    with pytest.raises(RuntimeError):
        with db.write():raise RuntimeError('fixture')
    assert c.sql==['SET TRANSACTION READ ONLY','SET TRANSACTION READ WRITE','SET TRANSACTION READ WRITE']
    assert c.completed==['commit','commit','rollback']
