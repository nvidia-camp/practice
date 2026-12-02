"""일반 업무 Service. LLM은 호출하지 않고, 임베딩에만 기존 CUDA E5를 사용한다."""
from pathlib import Path
from threading import Lock
from uuid import uuid4
import math
import re
from app.services.errors import ServiceError
from app.services.metrics import Meter


class WriteScope:
    """현재 프로젝트가 생성한 연습 보고서만 수정/삭제/인덱싱한다.
    제목의 고유 prefix를 사용한다. 인증·권한 시스템이 아닌 로컬 실습 안전장치다.
    """
    def __init__(self, prefix):
        if not re.fullmatch(r'\[D33-[0-9a-f]{12}\] ', prefix):
            raise ValueError('invalid write scope')
        self.prefix=prefix

    @classmethod
    def load(cls, path):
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
        # 클라이언트가 다른 프로젝트 marker를 보낼 수 없도록 한다.
        if self.owns(title):
            title=title[len(self.prefix):].strip()
        if not title or title.startswith('[D33-') or len(self.prefix+title)>200:
            raise ServiceError('VALIDATION_ERROR','report_title')
        return self.prefix+title


class ReportService:
    def __init__(self,repo,embedder,settings):
        self.repo=repo;self.embedder=embedder;self.settings=settings
        self.lock=Lock();self.schema_verified=False

    def check_schema(self):
        with self.lock:
            result=self.repo.check_schema()
            self.schema_verified=True
            return {**result, 'write_scope': self.repo.scope.prefix}

    def ensure_schema(self):
        # 강제 DDL/자동 migration 없이 기존 DB와 호환되는지 쓰기 전에 확인.
        with self.lock:
            if not self.schema_verified:
                self.repo.check_schema()
                self.schema_verified=True

    def list(self,category,keyword,page,page_size):
        return self.repo.list(category,keyword,page,page_size)

    def summary(self):
        return self.repo.summary()

    def get(self,rid):
        return self.repo.get(rid)

    def create(self,draft):
        self.ensure_schema()
        return self.repo.create(draft)

    def update(self,rid,draft):
        self.ensure_schema()
        return self.repo.update(rid,draft)

    def delete(self,rid,revision):
        self.ensure_schema()
        return self.repo.delete(rid,revision)

    def index(self,rid,revision):
        self.ensure_schema()
        before=self.repo.index_target(rid,revision)
        meter=Meter(self.settings)
        try:
            # Transaction을 GPU 연산 내내 점유하지 않는다. 이미 학습한 E5 모델을 재사용.
            vector=self.embedder.encode_passage(before['overview'],meter)
            if len(vector)!=384 or not all(math.isfinite(x) for x in vector) or abs(sum(x*x for x in vector)-1)>0.01:
                raise ServiceError('EMBEDDING_UNAVAILABLE','invalid_vector')
        except ServiceError:
            # 이전 정상 벡터나 동시 수정된 문서를 실패로 덮어쓰지 않는다.
            try:
                self.repo.mark_failed(before)
            except ServiceError:
                pass  # 최초 GPU/embedding 오류를 보존한다.
            raise
        # 저장 직전에 revision과 overview를 다시 검사한다.
        return self.repo.store_vector(before,vector)
