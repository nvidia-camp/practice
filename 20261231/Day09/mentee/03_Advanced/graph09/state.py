"""5교시 · Advanced | 한 번의 요청에서 공유하는 값과 초기화 규칙."""
from operator import add
from typing import Annotated, Literal, TypedDict

Task = Literal["report", "power", "help", "unsupported"]
Status = Literal["pending", "ok", "temporary", "failed"]
MAX_ATTEMPTS = 2  # 최초 실행 1회 포함


class State(TypedDict, total=False):
    # 입력에는 업무에 맞는 필드만 들어옵니다. TypedDict 자체는 런타임에 값을 검사하지 않습니다.
    task: str
    query: str
    days: list[dict]
    attempts: int
    status: Status
    result: dict
    error: str
    answer: str
    # 다른 필드에는 새 값이 덮어쓰이고 trace에는 두 리스트를 더하는 add가 적용됩니다.
    trace: Annotated[list[str], add]


def new_run(task: Task) -> State:
    """검증을 마친 업무명을 받아 prepare가 반환할 부분 갱신을 만듭니다."""
    # 매번 새 사전과 새 리스트를 만듭니다. 함수 밖에서 만든 리스트를 변경하면 요청 간에
    # 기록이 섞일 수 있습니다. 호출자는 각 invoke의 입력에 빈 trace를 전달합니다.
    return {
        "task": task, "attempts": 0, "status": "pending", "result": {},
        "error": "", "answer": "", "trace": ["prepare"],
    }
