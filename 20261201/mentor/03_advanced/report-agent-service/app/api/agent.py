"""Day31 07-B: FastAPI와 기존 LangChain Agent의 연결."""
from uuid import uuid4
import logging
from fastapi import APIRouter, Request
from app.schemas.agent import AskRequest, AskResponse
from app.services.metrics import Meter
from app.services.errors import ServiceError
from app.services.task import task_report_ids

router = APIRouter(prefix='/api/v1')
logger = logging.getLogger('uvicorn.error')

@router.post('/agent/ask', response_model=AskResponse)
def ask(body: AskRequest, request: Request):
    # 유효하지 않은 사용자 ID는 GPU·DB·LLM 실행 전에 거절한다.
    # 해설 D32-A07-04: 실제 처리 전 사용자 ID 범위를 검사하세요.
    # 구현 이유: FastAPI는 요청의 ID와 Meter를 생성하고 기존 Runtime의 Agent를 호출한다. 검증된 응답만 반환하며 잘못된 ID는 Runtime 호출 전에 검사한다.
    task_report_ids(body.question)
    runtime = request.app.state.get_runtime()
    runtime.health()
    request_id = str(uuid4())
    # 해설 D32-A07-03: 요청별 독립 Meter를 생성하세요.
    # 구현 이유: FastAPI는 요청의 ID와 Meter를 생성하고 기존 Runtime의 Agent를 호출한다. 검증된 응답만 반환하며 잘못된 ID는 Runtime 호출 전에 검사한다.
    meter = Meter(runtime.settings)
    try:
        # 실제 Agent의 Tool 선택과 실행은 create_agent 내부에서 이루어진다.
        # 해설 D32-A07-01: Agent Service에 현재 요청과 Meter를 전달하세요.
        # 구현 이유: FastAPI는 요청의 ID와 Meter를 생성하고 기존 Runtime의 Agent를 호출한다. 검증된 응답만 반환하며 잘못된 ID는 Runtime 호출 전에 검사한다.
        result = runtime.agent.ask(request_id, body, meter)
    except ServiceError as exc:
        logger.warning('agent request=%s error=%s metrics=%s', request_id, exc.code, meter.summary())
        raise
    # Ledger 원문이나 Prompt가 아닌 안전한 수치만 기록한다.
    logger.info('agent request=%s status=%s metrics=%s', request_id, result['status'], meter.summary())
    # 해설 D32-A07-02: 검증된 Agent 결과를 반환하세요.
    # 구현 이유: FastAPI는 요청의 ID와 Meter를 생성하고 기존 Runtime의 Agent를 호출한다. 검증된 응답만 반환하며 잘못된 ID는 Runtime 호출 전에 검사한다.
    return result
