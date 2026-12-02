"""D33-02/03: 보고서 CRUD 전용 Repository. 기존 Repository의 SELECT 경로는 수정하지 않는다."""
from datetime import date, datetime
from sqlalchemy import text, inspect
from app.db.repository import FRESH, TABLES, CATEGORIES
from app.core.settings import MODEL
from app.schemas.reports import DETAILS, DATE_FIELDS
from app.services import report_steps as steps
from app.services.errors import ServiceError

# 기존 Day33 HTML ERD의 컬럼/관계. 실제 DB의 스키마가 맞지 않으면 쓰기를 중지한다.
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
    """DDL을 생성/수정하지 않는다. 실제 스키마와 FK를 읽어 호환 여부를 확인한다."""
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
            # 명세에 없는 NOT NULL 필수 열은 추측하여 채우지 않는다.
            for name, c in actual.items():
                generated = (c['column_default'] is not None or c['is_identity']=='YES' or c['is_generated']!='NEVER')
                if (name not in required or name in AUTO.get(table,set())) and c['is_nullable']=='NO' and not generated:
                    issues.append(table+':required_default_missing')
                    break
        view = {'report_id','title','content','overview','category_code','revision'}
        if not view <= cols.get('report_read_view',{}).keys():
            issues.append('report_read_view:missing_columns')
        # pgvector typmod까지 확인한다. 기존 vector를 다른 차원으로 변경하지 않는다.
        dim = conn.execute(text('''SELECT format_type(a.atttypid,a.atttypmod)
            FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid
            JOIN pg_namespace n ON n.oid=c.relnamespace
            WHERE n.nspname='public' AND c.relname='report_embeddings' AND a.attname='embedding' AND NOT a.attisdropped''')).scalar_one_or_none()
        if dim not in ('vector(384)','public.vector(384)'):
            issues.append('report_embeddings:vector_dimension')
        # FK 삭제 정책은 기존 ERD대로 CASCADE인 경우에만 실제 삭제를 허용한다.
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
            # 로그에 사용자 입력/실제 원문을 담지 않고 고정 스키마 검사 항목만 남긴다.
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
            # 하나의 스냅샷에서 total과 목록을 조회한다.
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
        # View를 통해 기존 AI와 동일한 보고서 ID·유형을 읽는다.
        row=conn.execute(text(BASE+' WHERE r.report_id=:rid'),{'rid':rid,'model':MODEL}).mappings().one_or_none()
        if row is None:
            raise ServiceError('REPORT_NOT_FOUND','report_missing')
        result=self._row(row)
        category=result['category_code'];table,fields=DETAILS[category]
        names=[f for f in fields if f!='prompt_text']
        columns=['author','content']+names+(['active_version_no'] if category=='PROMPT' else [])
        # columns 및 table은 위의 상수에서만 결정한다. rid는 bind parameter.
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
        # 모든 쓰기는 부모 row를 먼저 잠근다. 오래된 수정 요청을 거절한다.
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
        # 부모/상세/Prompt 버전은 반드시 한 Transaction으로 저장한다.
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
            result=self._detail(conn,rid)
            # return 전까지 예외가 나면 부모 INSERT도 rollback.
            return result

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
            # 기존 벡터를 물리적으로 즉시 삭제하지 않아도 FRESH가 검색에서 제외한다.
            conn.execute(text("UPDATE public.reports SET overview=:overview,revision=:revision,index_status='pending' WHERE report_id=:report_id"),{**values,'revision':steps.next_revision(current['revision'])})
            return self._detail(conn,rid)

    def delete(self,rid,revision):
        with self.db.write() as conn:
            self._lock(conn,rid,revision)
            conn.execute(text('DELETE FROM public.reports WHERE report_id=:rid'),{'rid':rid})
            # ON DELETE CASCADE를 결과까지 확인한다. 실패하면 전체 삭제 rollback.
            for table in CASCADE:
                count=conn.execute(text(f'SELECT count(*) FROM public.{table} WHERE report_id=:rid'),{'rid':rid}).scalar_one()
                if count:
                    raise ServiceError('DB_SCHEMA_MISMATCH','cascade_remaining')
            return {'report_id':rid,'deleted':True}

    def index_target(self,rid,revision):
        row=self.get(rid)
        if not row['editable']:
            raise ServiceError('WRITE_SCOPE_DENIED','report_write_scope')
        if row['revision']!=revision:
            raise ServiceError('REPORT_CONFLICT','revision_conflict')
        return row

    def store_vector(self,before,vector):
        rid=before['report_id'];revision=before['revision']
        with self.db.write() as conn:
            current=self._lock(conn,rid,revision)
            if not steps.same_document(before,current):
                raise ServiceError('REPORT_CONFLICT','revision_conflict')
            # vector, 모델명, 원문 hash, revision을 같은 트랜잭션에 기록한다.
            conn.execute(text('''INSERT INTO public.report_embeddings(report_id,embedding,model_name,overview_hash,indexed_revision,indexed_at)
                VALUES (:rid,CAST(:vec AS public.vector),:model,:digest,:revision,now())
                ON CONFLICT(report_id) DO UPDATE SET embedding=EXCLUDED.embedding,model_name=EXCLUDED.model_name,
                    overview_hash=EXCLUDED.overview_hash,indexed_revision=EXCLUDED.indexed_revision,indexed_at=now()'''),
                {'rid':rid,'vec':steps.vector_literal(vector),'model':MODEL,'digest':steps.overview_digest(current['overview']),'revision':revision})
            conn.execute(text("UPDATE public.reports SET index_status='ready' WHERE report_id=:rid"),{'rid':rid})
            result=self._detail(conn,rid)
            if not result['embedding_fresh']:
                raise ServiceError('OUTPUT_CONTRACT_ERROR','index_not_fresh')
            return result

    def mark_failed(self,before):
        # GPU 실패 시 원본은 보존하고 해당 revision만 실패로 기록한다.
        with self.db.write() as conn:
            current=self._lock(conn,before['report_id'],before['revision'])
            if steps.same_document(before,current) and not current['embedding_fresh']:
                conn.execute(text("UPDATE public.reports SET index_status='failed' WHERE report_id=:rid"),{'rid':before['report_id']})

    def outside_snapshot(self):
        """현재 프로젝트에서 만든 보고서 외 행의 count/hash. 원문을 반환하지 않는다."""
        with self.db.read() as conn:
            conn.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ'))
            result={}
            for table in TABLES:
                # 다른 실습 프로젝트/기존 보고서는 비교에 포함한다.
                where='' if table=='report_categories' else ''' WHERE NOT EXISTS (SELECT 1 FROM public.report_read_view v
                    WHERE v.report_id=t.report_id AND left(v.title,length(:prefix))=:prefix)'''
                sql=text("SELECT count(*) AS count,encode(sha256(convert_to(COALESCE(string_agg(j,E'\\n' ORDER BY j),''),'UTF8')),'hex') AS sha256 "
                         +f'FROM (SELECT row_to_json(t)::text AS j FROM public.{table} t'+where+') s')
                result[table]=dict(conn.execute(sql,{'prefix':self.scope.prefix}).mappings().one())
            return result
