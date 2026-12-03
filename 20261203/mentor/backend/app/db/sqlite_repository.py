"""독립 실행용 실습 저장소. PostgreSQL을 대체하는 운영 코드가 아니다.
동일한 FastAPI 입력/출력 계약을 사용하여 실제 SQLite에 CRUD한다.
가상 seed 데이터는 조회 전용, 생성 데이터만 현재 실습 scope에서 변경 가능.
"""
from pathlib import Path
import json
import sqlite3
from contextlib import contextmanager
from app.api.reports import DETAILS
from app.services.errors import ServiceError
from app.services import report_steps as steps

class SQLiteRepository:
    def __init__(self,path,scope):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True);self.scope=scope
        with self.tx(write=True) as conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS reports(
                report_id INTEGER PRIMARY KEY AUTOINCREMENT,category_code TEXT NOT NULL,title TEXT NOT NULL,
                author TEXT NOT NULL,content TEXT NOT NULL,overview TEXT NOT NULL,details TEXT NOT NULL,
                revision INTEGER NOT NULL,index_status TEXT NOT NULL,embedding_fresh INTEGER NOT NULL,
                active_version_no INTEGER)''')
            conn.execute('''CREATE TABLE IF NOT EXISTS prompt_versions(report_id INTEGER REFERENCES reports(report_id) ON DELETE CASCADE,
                version_no INTEGER NOT NULL,prompt_text TEXT NOT NULL,PRIMARY KEY(report_id,version_no))''')
            # Seed는 가상 자료이고, 삭제·수정 대상이 아니다. ID 63/64 고정은 이 SQLite 안에서만 유효하다.
            seeds=[(63,'DAILY_WORK','기존 일일업무 보고서','교육용 샘플','FastAPI CRUD 테스트 준비와 자료 확인.',
                    '기존 보고서의 조회 기능과 실습용 보고서의 변경 범위를 확인한다.',{'work_date':'2026-12-02','progress':'API 연동 확인','blockers':''}),
                   (64,'EXPERIMENT','기존 실험 결과 보고서','교육용 샘플','샘플 입력 5건에 대한 응답 확인.',
                    '가상 데이터로 서비스 입력과 출력의 일관성을 검토한 결과이다.',{'experiment_date':'2026-12-02','hypothesis':'입력이 유효하면 정상 응답','result_summary':'가상 테스트 완료'})]
            for rid,cat,title,author,content,overview,details in seeds:
                conn.execute('INSERT OR IGNORE INTO reports VALUES (?,?,?,?,?,?,?,?,?,?,?)',(rid,cat,title,author,content,overview,json.dumps(details,ensure_ascii=False),1,'pending',0,None))
    @contextmanager
    def tx(self,write=False):
        conn=sqlite3.connect(self.path,timeout=5);conn.row_factory=sqlite3.Row
        try:
            conn.execute('PRAGMA foreign_keys=ON')
            conn.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
            yield conn
            conn.commit()
        except sqlite3.Error:
            conn.rollback();raise ServiceError('DB_UNAVAILABLE','sqlite_operation_failed') from None
        except Exception:
            conn.rollback();raise
        finally:
            conn.close()
    def check_schema(self):
        with self.tx() as conn:conn.execute('SELECT report_id FROM reports LIMIT 1')
        return {'status':'ready','database':'isolated SQLite (교육용)','checked_tables':['reports','prompt_versions']}
    def _row(self,r):
        return {k:r[k] for k in ('report_id','title','category_code','revision','index_status')}|{'embedding_fresh':bool(r['embedding_fresh']),'editable':self.scope.owns(r['title'])}
    def _detail(self,conn,rid):
        r=conn.execute('SELECT * FROM reports WHERE report_id=?',(rid,)).fetchone()
        if r is None:raise ServiceError('REPORT_NOT_FOUND','report_missing')
        return self._row(r)|{'author':r['author'],'content':r['content'],'overview':r['overview'],'details':json.loads(r['details']),'active_version_no':r['active_version_no']}
    def list(self,category,keyword,page,page_size):
        where=' WHERE (? IS NULL OR category_code=?) AND (? IS NULL OR instr(lower(title),lower(?))>0)'
        params=(category,category,keyword,keyword)
        with self.tx() as conn:
            total=conn.execute('SELECT count(*) FROM reports'+where,params).fetchone()[0]
            rows=conn.execute('SELECT * FROM reports'+where+' ORDER BY report_id DESC LIMIT ? OFFSET ?',params+(page_size,steps.page_offset(page,page_size)))
            return {'rows':[self._row(r) for r in rows],'total':total,'page':page,'page_size':page_size}
    def summary(self):
        with self.tx() as conn:
            return {'rows':[{'category_code':c,'report_count':conn.execute('SELECT count(*) FROM reports WHERE category_code=?',(c,)).fetchone()[0],'fresh_count':0} for c in sorted(DETAILS)]}
    def get(self,rid):
        with self.tx() as conn:return self._detail(conn,rid)
    def _lock(self,conn,rid,revision):
        row=self._detail(conn,rid)
        if not row['editable']:raise ServiceError('WRITE_SCOPE_DENIED','report_write_scope')
        if row['revision']!=revision:raise ServiceError('REPORT_CONFLICT','revision_conflict')
        return row
    def create(self,draft):
        title=self.scope.tag(draft.title);version=1 if draft.category_code=='PROMPT' else None
        with self.tx(write=True) as conn:
            rid=conn.execute('INSERT INTO reports(category_code,title,author,content,overview,details,revision,index_status,embedding_fresh,active_version_no) VALUES (?,?,?,?,?,?,?,?,?,?)',
                (draft.category_code,title,draft.author,draft.content,draft.overview,json.dumps(draft.details,ensure_ascii=False),1,'pending',0,version)).lastrowid
            if version:conn.execute('INSERT INTO prompt_versions VALUES (?,?,?)',(rid,version,draft.details['prompt_text']))
            return self._detail(conn,rid)
    def update(self,rid,draft):
        with self.tx(write=True) as conn:
            current=self._lock(conn,rid,draft.revision)
            if current['category_code']!=draft.category_code:raise ServiceError('REPORT_CONFLICT','category_immutable')
            version=current['active_version_no']
            if draft.category_code=='PROMPT' and current['details']['prompt_text']!=draft.details['prompt_text']:
                version+=1;conn.execute('INSERT INTO prompt_versions VALUES (?,?,?)',(rid,version,draft.details['prompt_text']))
            conn.execute('UPDATE reports SET title=?,author=?,content=?,overview=?,details=?,revision=?,index_status=?,embedding_fresh=?,active_version_no=? WHERE report_id=?',
                (self.scope.tag(draft.title),draft.author,draft.content,draft.overview,json.dumps(draft.details,ensure_ascii=False),steps.next_revision(current['revision']),'pending',0,version,rid))
            return self._detail(conn,rid)
    def delete(self,rid,revision):
        with self.tx(write=True) as conn:
            self._lock(conn,rid,revision);conn.execute('DELETE FROM reports WHERE report_id=?',(rid,))
            return {'report_id':rid,'deleted':True}
