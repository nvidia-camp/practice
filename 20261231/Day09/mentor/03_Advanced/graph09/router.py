"""5교시 · Advanced | 두 조건 함수는 상태를 읽고 다음 경로 이름만 돌려줍니다."""
from typing import Literal

from state import MAX_ATTEMPTS, State


def route(state: State) -> str:
    # prepare에서 검증한 값을 그대로 사용합니다. 질문을 다시 분류하면 선택이 뒤집힐 수 있습니다.
    return state["task"]


def after_verify(state: State) -> Literal["retry", "finish"]:
    # 해설 20261231-A-05-04 · 반복 종료 정책 구현하기
    # after_verify는 변경된 상태를 읽고 경로 이름만 반환한다. 호출 횟수는 실제로 시도한 power 노드에서 올린다.
    # 첫 전력 일시 오류에서만 retry를 고른다. 보고서 오류와 응답 형식 오류, 두 번째 실패는 모두 finish로 간다.
    # BEGIN 20261231-A-05-04
    if (state["task"] == "power" and state["status"] == "temporary"
            and state["attempts"] < MAX_ATTEMPTS):
        return "retry"
    return "finish"
    # END 20261231-A-05-04
