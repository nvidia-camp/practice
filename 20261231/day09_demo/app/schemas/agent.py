"""요청은 업무와 입력 데이터, 응답은 처리 상태·답변·시도 횟수·방문 기록으로 구성한다."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class AskRequest(BaseModel):
    # extra="forbid"는 요청에 trace 같은 내부 필드가 섞이면 HTTP 422를 반환한다.
    # 여기서는 최대 길이만 제한한다. 정확히 28일인지와 날짜의 연속성은 prepare에서 검사한다.
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [{"task": "help"}]})
    task: Literal["report", "power", "help"]
    query: str = Field(default="", max_length=1000)
    days: list[dict] = Field(default_factory=list, max_length=28)


class AskResponse(BaseModel):
    status: Literal["ok", "failed"]
    answer: str
    attempts: int
    trace: list[str]
