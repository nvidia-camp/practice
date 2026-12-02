from contextlib import contextmanager
from app.db.repository import Repository
from app.services.validator import check_tool_output,check_sql_scope
from app.services.errors import ServiceError
import pytest

class FakeRows:
    def __init__(self,rows):self.rows=rows
    def mappings(self):return self
    def __iter__(self):return iter(self.rows)
    def one_or_none(self):return self.rows[0] if self.rows else None
class FakeDB:
    def __init__(self,rows):self.rows=rows;self.calls=[]
    @contextmanager
    def read(self):yield self
    def execute(self,sql,params):self.calls.append((str(sql),params));return FakeRows(self.rows)

def test_title_bind_and_literal():
    db=FakeDB([{'report_id':1,'title':'%_','category_code':'PROMPT'}]);r=Repository(db).search_by_title('%_','PROMPT',2)
    sql,params=db.calls[0]
    assert 'strpos(lower(title), lower(:keyword))' in sql and 'ORDER BY report_id ASC LIMIT :limit' in sql
    assert params=={'keyword':'%_','cat':'PROMPT','limit':2}
    assert r['status']=='found';check_sql_scope('search_by_title',check_tool_output('search_by_title',r),{'keyword':'%_','limit':2},'PROMPT')

def test_detail_query_contract():
    db=FakeDB([]);r=Repository(db).get_report_detail(63,'PROMPT');sql,params=db.calls[0]
    assert 'left(content, 3000)' in sql and 'char_length(content) > 3000' in sql
    assert params=={'rid':63,'cat':'PROMPT'} and r['status']=='not_found' and r['row'] is None

def test_count_zero_and_left_join():
    db=FakeDB([{'category_code':'PROMPT','report_count':0}]);r=Repository(db).count_reports_by_category('PROMPT');sql,params=db.calls[0]
    assert 'LEFT JOIN public.reports' in sql and 'COUNT(r.report_id)' in sql and params=={'cat':'PROMPT'}
    assert r['status']=='found' and r['rows'][0]['report_count']==0

def test_invalid_sql_scope():
    with pytest.raises(ServiceError):check_sql_scope('get_report_detail',{'status':'not_found','report_id':2},{'report_id':1},None)
