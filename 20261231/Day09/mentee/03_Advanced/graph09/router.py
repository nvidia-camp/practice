"""5교시 · Advanced | 두 조건 함수는 상태를 읽고 다음 경로 이름만 돌려줍니다."""
from typing import Literal

from state import MAX_ATTEMPTS, State


def route(state: State) -> str:
    # prepare에서 검증한 값을 그대로 사용합니다. 질문을 다시 분류하면 선택이 뒤집힐 수 있습니다.
    return state["task"]


def after_verify(state: State) -> Literal["retry", "finish"]:
    # TODO 20261231-A-05-04 · 반복 종료 정책 구현하기
    # 전력 업무에서 status가 temporary이고 attempts가 MAX_ATTEMPTS 미만이면 'retry'를 반환하세요.
    # 두 번째 실패, 응답 형식 오류, 보고서 오류를 포함한 나머지는 'finish'입니다.
    # 상태를 변경하거나 이 함수를 재귀 호출하지 않습니다.
    # BEGIN 20261231-A-05-04
    raise NotImplementedError("20261231-A-05-04")
    # END 20261231-A-05-04
