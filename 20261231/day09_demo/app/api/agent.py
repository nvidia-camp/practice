"""POST /graph/ask 요청을 Runtime의 AgentService로 전달한다."""
from fastapi import APIRouter, Request
from app.schemas.agent import AskRequest, AskResponse

router = APIRouter(prefix="/graph")


@router.post("/ask", response_model=AskResponse)
def ask(body: AskRequest, request: Request):
    # 형식 오류는 이 함수가 실행되기 전에 HTTP 422로 반환된다. 업무 실패는 본문의 status에 남는다.
    runtime = request.app.state.get_runtime()
    return runtime.agent.ask(body)
