from app.core.settings import load_settings
from app.db.connection import Database
from app.db.repository import Repository
from app.rag.embeddings import E5
from app.rag.retriever import Retriever
from app.rag.reranker import Reranker
from app.rag.pipeline import RagPipeline
from app.core.models import make_model
from app.services.rag_service import RagService
from app.core.preflight import preflight
from app.agent import AgentService
from app.db.report_repository import ReportRepository
from app.services.report_service import ReportService, WriteScope
from app.core.settings import ROOT

# [DI] FastAPI가 처음 업무 요청에서 생성하고 같은 프로세스에서 재사용. 요청마다 GPU 모델을 다시 만들지 않는다.
class Runtime:
    def __init__(self, settings=None, repo=None, embedder=None,
                 reranker=None, model_factory=None):
        self.settings = settings or load_settings()
        self.db = None if repo is not None else Database(self.settings)
        self.repo = repo if repo is not None else Repository(self.db)
        self.embedder = embedder if embedder is not None else E5(self.settings)
        self.reranker = reranker if reranker is not None else Reranker(self.settings)
        self.model_factory = model_factory or (lambda: make_model(self.settings))
        # 기존 RAG 기능을 조립하고 신규 Service에 전달한다.
        self.pipeline = RagPipeline(
            self.settings, Retriever(self.repo, self.embedder),
            self.reranker, self.model_factory,
        )
        # 같은 Runtime의 Pipeline을 Direct API와 Agent가 공유한다.
        self.rag_service = RagService(self.settings, self.pipeline)
        # Agent는 동일한 RagService와 Repository를 공유한다. 요청 처리 때 Agent를 구성한다.
        # Direct RAG와 Agent는 같은 RagService/Repository를 공유한다. Agent Tool이 자기 서버 HTTP API를 재호출하지 않는다.
        self.agent = AgentService(self.settings, self.repo, self.rag_service, self.model_factory)

        # 별도 쓰기 Service. 기존 Agent/RAG는 이전 read-only Repository를 그대로 사용.
        self.reports = None if self.db is None else ReportService(
            ReportRepository(self.db, WriteScope.load(ROOT / 'outputs' / 'write_scope.txt')),
            self.embedder, self.settings)

    def health(self):
        # Health Check는 실제 모델 로드나 유료 API 호출이 아니다.
        return preflight(self.settings, self.repo)

    def close(self):
        if self.db:
            self.db.close()
