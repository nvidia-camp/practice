"""Day33 WriteScope·ReportService CRUD 부분 재사용. Indexing 제외."""
from pathlib import Path
from threading import Lock
from uuid import uuid4
import re
from app.services.errors import ServiceError

class WriteScope:
    """현재 실습 프로젝트에서 만든 제목 prefix의 보고서만 수정·삭제한다.
    교육용 안전장치이며 인증·인가가 아니다.
    """
    def __init__(self,prefix):
        if not re.fullmatch(r'\[D33-[0-9a-f]{12}\] ',prefix):
            raise ValueError('invalid write scope')
        self.prefix=prefix
    @classmethod
    def load(cls,path):
        path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
        try:
            with path.open('x',encoding='utf-8') as f:
                f.write(uuid4().hex[:12])
        except FileExistsError:
            pass
        token=path.read_text(encoding='utf-8').strip()
        if not re.fullmatch(r'[0-9a-f]{12}',token):
            raise ServiceError('CONFIG_INVALID','write_scope_file')
        return cls(f'[D33-{token}] ')
    def owns(self,title):
        return isinstance(title,str) and title.startswith(self.prefix)
    def tag(self,title):
        if self.owns(title):
            title=title[len(self.prefix):].strip()
        if not title or title.startswith('[D33-') or len(self.prefix+title)>200:
            raise ServiceError('VALIDATION_ERROR','report_title')
        return self.prefix+title

class ReportService:
    def __init__(self,repo):
        self.repo=repo;self.lock=Lock();self.schema_verified=False
    def check_schema(self):
        with self.lock:
            result=self.repo.check_schema();self.schema_verified=True
            return {**result,'write_scope':self.repo.scope.prefix}
    def ensure_schema(self):
        # 기존 DB의 DDL을 생성하거나 변경하지 않는다.
        with self.lock:
            if not self.schema_verified:
                self.repo.check_schema();self.schema_verified=True
    def list(self,category,keyword,page,page_size):
        return self.repo.list(category,keyword,page,page_size)
    def summary(self):
        return self.repo.summary()
    def get(self,rid):
        return self.repo.get(rid)
    def create(self,draft):
        self.ensure_schema();return self.repo.create(draft)
    def update(self,rid,draft):
        self.ensure_schema();return self.repo.update(rid,draft)
    def delete(self,rid,revision):
        self.ensure_schema();return self.repo.delete(rid,revision)
