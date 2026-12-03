"""Day33 실제 ReportRepository의 CRUD 및 스키마 검사를 추출하여 재사용.
원본 read-only RAG/Agent 모듈과 Indexing 메서드는 이 복습판에서 제외.
기존 DB의 DDL을 바꾸지 않는다. 기존 보고서는 조회 전용이다.
"""
from datetime import date, datetime
from sqlalchemy import text, inspect
from app.api.reports import DETAILS, DATE_FIELDS
from app.services import report_steps as steps
from app.services.errors import ServiceError
MODEL='intfloat/multilingual-e5-small'
CATEGORIES=set(DETAILS)
FRESH = """r.index_status = 'ready' AND e.model_name = :model
AND e.indexed_revision = r.revision AND public.vector_dims(e.embedding) = 384
AND public.vector_norm(e.embedding) > 0
AND e.overview_hash = encode(sha256(convert_to(r.overview,'UTF8')),'hex')"""
COMMON = {'report_id','title','content','author','create_at','update_at'}
EXPECTED = {
    'report_categories': {'category_id','code','name','description'},
    'reports': {'report_id','category_id','overview','index_status','revision'},
    'report_embeddings': {'report_id','embedding','model_name','overview_hash','indexed_revision','indexed_at'},
    'prompt_versions': {'prompt_version_id','report_id','version_no','prompt_text','created_at'},
}
for category, (table, fields) in DETAILS.items():
    EXPECTED[table] = COMMON | (set(fields) - {'prompt_text'})
    if category == 'PROMPT':
        EXPECTED[table].add('active_version_no')
AUTO = {'reports': {'report_id'}, 'report_embeddings': {'indexed_at'},
        'prompt_versions': {'prompt_version_id','created_at'},
        **{table: {'create_at','update_at'} for table, _ in DETAILS.values()}}
CASCADE = {table:'reports' for table,_ in DETAILS.values()}
CASCADE.update({'report_embeddings':'reports','prompt_versions':'prompt_reports'})
BASE = '''SELECT r.report_id,v.title,v.category_code,r.revision,r.index_status,
    COALESCE((''' + FRESH + '''),false) AS embedding_fresh
    FROM public.reports r JOIN public.report_read_view v ON v.report_id=r.report_id
    LEFT JOIN public.report_embeddings e ON e.report_id=r.report_id'''

def schema_check(db):
    """기존 Day33 스키마, 벡터 차원, CASCADE 정책을 읽어 확인한다."""
    with db.read() as conn:
        dbname = conn.execute(text('SELECT current_database()')).scalar_one()
        codes = set(conn.execute(text('SELECT code FROM public.report_categories')).scalars())
        info = conn.execute(text('''SELECT table_name,column_name,is_nullable,column_default,is_identity,is_generated
            FROM information_schema.columns WHERE table_schema='public' ''')).mappings()
        cols = {}
        for row in info:
            cols.setdefault(row['table_name'], {})[row['column_name']] = dict(row)
        issues = []
        if dbname != 'report_agent_lab' or codes != CATEGORIES:
            issues.append('database_or_categories')
        for table, required in EXPECTED.items():
            actual = cols.get(table,{})
            if not required <= actual.keys():
                issues.append(table + ':missing_columns')
                continue
            for name, c in actual.items():
                generated = (c['column_default'] is not None or c['is_identity']=='YES' or c['is_generated']!='NEVER')
                if (name not in required or name in AUTO.get(table,set())) and c['is_nullable']=='NO' and not generated:
                    issues.append(table+':required_default_missing')
                    break
        view = {'report_id','title','content','overview','category_code','revision'}
        if not view <= cols.get('report_read_view',{}).keys():
            issues.append('report_read_view:missing_columns')
        dim = conn.execute(text('''SELECT format_type(a.atttypid,a.atttypmod)
            FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid
            JOIN pg_namespace n ON n.oid=c.relnamespace
            WHERE n.nspname='public' AND c.relname='report_embeddings' AND a.attname='embedding' AND NOT a.attisdropped''')).scalar_one_or_none()
        if dim not in ('vector(384)','public.vector(384)'):
            issues.append('report_embeddings:vector_dimension')
        inspector = inspect(conn)
        for table, parent in CASCADE.items():
            if table not in cols or parent not in cols:
                continue
            fks = inspector.get_foreign_keys(table,schema='public')
            if not any(fk['constrained_columns']==['report_id'] and fk['referred_table']==parent
                       and fk['referred_schema'] in (None,'public') and fk['referred_columns']==['report_id']
                       and str(fk.get('options',{}).get('ondelete') or '').upper()=='CASCADE' for fk in fks):
                issues.append(table+':cascade_missing')
        if issues:
            raise ServiceError('DB_SCHEMA_MISMATCH','report_schema_mismatch',diagnostic={'checks':issues})
        return {'status':'ready','database':dbname,'checked_tables':sorted(EXPECTED),'vector_dimension':384}

def db_detail_values(draft):
    return {k:(date.fromisoformat(v) if k in DATE_FIELDS else datetime.fromisoformat(v) if k=='meeting_at' else v)
            for k,v in draft.details.items()}

class ReportRepository:
    def __init__(self,db,scope):
        self.db=db
        self.scope=scope
    def check_schema(self):
        return schema_check(self.db)
    def _row(self,row):
        result=dict(row)
        result['editable']=self.scope.owns(result['title'])
        return result
    def list(self,category,keyword,page,page_size):
        where = ''' WHERE (CAST(:cat AS text) IS NULL OR v.category_code=:cat)
                  AND (CAST(:keyword AS text) IS NULL OR strpos(lower(v.title),lower(:keyword))>0)'''
        params={'model':MODEL,'cat':category,'keyword':keyword,'limit':page_size,
                'offset':steps.page_offset(page,page_size)}
        with self.db.read() as conn:
            conn.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ'))
            total=conn.execute(text('SELECT count(*) FROM public.report_read_view v'+where),params).scalar_one()
            rows=conn.execute(text(BASE+where+' ORDER BY r.report_id DESC LIMIT :limit OFFSET :offset'),params).mappings()
            return {'rows':[self._row(r) for r in rows],'total':total,'page':page,'page_size':page_size}
    def summary(self):
        with self.db.read() as conn:
            rows=conn.execute(text('''SELECT c.code AS category_code,count(r.report_id) AS report_count,
                count(r.report_id) FILTER (WHERE '''+FRESH+''') AS fresh_count
                FROM public.report_categories c LEFT JOIN public.reports r ON r.category_id=c.category_id
                LEFT JOIN public.report_embeddings e ON e.report_id=r.report_id GROUP BY c.code ORDER BY c.code'''),{'model':MODEL}).mappings()
            return {'rows':[dict(row) for row in rows]}
    def _detail(self,conn,rid):
        row=conn.execute(text(BASE+' WHERE r.report_id=:rid'),{'rid':rid,'model':MODEL}).mappings().one_or_none()
        if row is None:
            raise ServiceError('REPORT_NOT_FOUND','report_missing')
        result=self._row(row)
        category=result['category_code'];table,fields=DETAILS[category]
        names=[f for f in fields if f!='prompt_text']
        columns=['author','content']+names+(['active_version_no'] if category=='PROMPT' else [])
        # SQL 식별자는 고정 상수로 결정하고 값은 bind parameter로 전달한다.
        detail=conn.execute(text(f"SELECT {','.join(columns)} FROM public.{table} WHERE report_id=:rid"),{'rid':rid}).mappings().one_or_none()
        if detail is None:
            raise ServiceError('DB_SCHEMA_MISMATCH','report_detail_missing')
        result.update(author=detail['author'],content=detail['content'],
            overview=conn.execute(text('SELECT overview FROM public.reports WHERE report_id=:rid'),{'rid':rid}).scalar_one())
        result['details']={k:(detail[k].isoformat() if k in DATE_FIELDS or k=='meeting_at' else detail[k]) for k in names}
        result['active_version_no']=detail.get('active_version_no')
        if category=='PROMPT':
            prompt=conn.execute(text('SELECT prompt_text FROM public.prompt_versions WHERE report_id=:rid AND version_no=:version'),{'rid':rid,'version':detail['active_version_no']}).scalar_one_or_none()
            if prompt is None:
                raise ServiceError('DB_SCHEMA_MISMATCH','prompt_version_missing')
            result['details']['prompt_text']=prompt
        return result
    def get(self,rid):
        with self.db.read() as conn:
            conn.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ'))
            return self._detail(conn,rid)
    def _lock(self,conn,rid,revision):
        # 모든 쓰기는 부모 row를 잠근 후 실제 소유·revision을 확인한다.
        locked=conn.execute(text('SELECT report_id FROM public.reports WHERE report_id=:rid FOR UPDATE'),{'rid':rid}).scalar_one_or_none()
        if locked is None:
            raise ServiceError('REPORT_NOT_FOUND','report_missing')
        current=self._detail(conn,rid)
        if not current['editable']:
            raise ServiceError('WRITE_SCOPE_DENIED','report_write_scope')
        if current['revision']!=revision:
            raise ServiceError('REPORT_CONFLICT','revision_conflict',diagnostic={'expected_revision':revision,'current_revision':current['revision']})
        return current
    def create(self,draft):
        table,fields=DETAILS[draft.category_code]
        values=steps.common_values(draft)
        values['title']=self.scope.tag(values['title'])
        values.update(db_detail_values(draft))
        names=['report_id','title','author','content']+[f for f in fields if f!='prompt_text']
        with self.db.write() as conn:
            rid=conn.execute(text('''INSERT INTO public.reports(category_id,overview,index_status,revision)
                SELECT category_id,:overview,'pending',1 FROM public.report_categories WHERE code=:category
                RETURNING report_id'''),{**values,'category':draft.category_code}).scalar_one()
            values['report_id']=rid
            if draft.category_code=='PROMPT':
                names.append('active_version_no');values['active_version_no']=1
            conn.execute(text(f"INSERT INTO public.{table}({','.join(names)}) VALUES ({','.join(':'+n for n in names)})"),values)
            if draft.category_code=='PROMPT':
                conn.execute(text('INSERT INTO public.prompt_versions(report_id,version_no,prompt_text) VALUES (:report_id,1,:prompt_text)'),values)
            return self._detail(conn,rid)
    def update(self,rid,draft):
        with self.db.write() as conn:
            current=self._lock(conn,rid,draft.revision)
            if current['category_code']!=draft.category_code:
                raise ServiceError('REPORT_CONFLICT','category_immutable')
            table,fields=DETAILS[draft.category_code]
            values=steps.common_values(draft);values['title']=self.scope.tag(values['title'])
            values.update(db_detail_values(draft));values['report_id']=rid
            names=['title','content','author']+[f for f in fields if f!='prompt_text']
            if draft.category_code=='PROMPT':
                old=current['active_version_no']
                changed=current['details']['prompt_text']!=draft.details['prompt_text']
                version=steps.next_prompt_version(old,changed)
                if changed:
                    conn.execute(text('INSERT INTO public.prompt_versions(report_id,version_no,prompt_text) VALUES (:report_id,:version,:prompt_text)'),{**values,'version':version})
                names.append('active_version_no');values['active_version_no']=version
            conn.execute(text(f"UPDATE public.{table} SET "+','.join(f'{n}=:{n}' for n in names)+',update_at=now() WHERE report_id=:report_id'),values)
            # 수정 시 기존 벡터는 FRESH 조건에서 제외된다.
            conn.execute(text("UPDATE public.reports SET overview=:overview,revision=:revision,index_status='pending' WHERE report_id=:report_id"),{**values,'revision':steps.next_revision(current['revision'])})
            return self._detail(conn,rid)
    def delete(self,rid,revision):
        with self.db.write() as conn:
            self._lock(conn,rid,revision)
            conn.execute(text('DELETE FROM public.reports WHERE report_id=:rid'),{'rid':rid})
            for table in CASCADE:
                count=conn.execute(text(f'SELECT count(*) FROM public.{table} WHERE report_id=:rid'),{'rid':rid}).scalar_one()
                if count:
                    raise ServiceError('DB_SCHEMA_MISMATCH','cascade_remaining')
            return {'report_id':rid,'deleted':True}
