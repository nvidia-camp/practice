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

# [Browser → API Layer] JS가 POST한 JSON을 AskRequest로 검증. 반환값은 AskResponse 계약으로 직렬화된다.
@router.post('/agent/ask', response_model=AskResponse)
def ask(body: AskRequest, request: Request):
    # 유효하지 않은 사용자 ID는 GPU·DB·LLM 실행 전에 거절한다.
    task_report_ids(body.question)
    # [Request] Runtime은 Application 범위로 재사용하고 Meter/Request ID는 현재 요청에 새로 만든다.
    runtime = request.app.state.get_runtime()
    runtime.health()
    request_id = str(uuid4())
    meter = Meter(runtime.settings)
    try:
        # 실제 Agent의 Tool 선택과 실행은 create_agent 내부에서 이루어진다.
        result = runtime.agent.ask(request_id, body, meter)
    except ServiceError as exc:
        logger.warning('agent request=%s error=%s metrics=%s', request_id, exc.code, meter.summary())
        raise
    # Ledger 원문이나 Prompt가 아닌 안전한 수치만 기록한다.
    logger.info('agent request=%s status=%s metrics=%s', request_id, result['status'], meter.summary())
    # [API → Browser] 검증된 answer/sources/trace/tool_results/status를 HTTP Body로 반환한다.
    return result
