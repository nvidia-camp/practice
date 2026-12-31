"""5교시 · Advanced | StateGraph 조립. 업무 함수와 연결 규칙을 분리하여 각 요소를 독립적으로 시험합니다."""
from typing import Callable

from langgraph.graph import END, START, StateGraph

from nodes import (
    finalize, help_node, make_power_node, make_report_node, prepare, unsupported, verify,
)
from router import after_verify, route
from state import State

TASKS = ("report", "power", "help", "unsupported")


def build_graph(report_call: Callable[[str], dict], power_call: Callable[[list[dict]], dict]):
    # 두 팩터리는 호출 함수를 기억하는 Node를 만듭니다. 이 단계에서 API는 호출되지 않습니다.
    g = StateGraph(State)
    g.add_node("prepare", prepare)
    g.add_node("report", make_report_node(report_call))
    g.add_node("power", make_power_node(power_call))
    g.add_node("help", help_node)
    g.add_node("unsupported", unsupported)
    g.add_node("verify", verify)
    g.add_node("finalize", finalize)

    # 해설 20261231-A-05-05 · 요청당 한 개의 업무만 실행하도록 연결하기
    # prepare는 입력과 업무가 맞는지 먼저 검사한다. 27일치 전력 입력이면 task가 unsupported로 바뀌므로 power 호출은 0회다.
    # route는 검사 후의 task를 읽는다. TASKS의 네 이름만 목적지로 연결해 한 요청에서 한 경로만 선택한다.
    # BEGIN 20261231-A-05-05
    g.add_edge(START, "prepare")
    g.add_conditional_edges("prepare", route, {name: name for name in TASKS})
    # END 20261231-A-05-05

    # 해설 20261231-A-05-06 · 각 경로를 검증과 종료 지점까지 연결하기
    # 모든 업무가 verify로 모인 뒤에만 재시도 여부를 판단한다. retry를 power로 바로 연결해야 prepare가 시도 횟수를 초기화하지 않는다.
    # 두 번 실패한 경우 power와 verify를 각각 두 번 지난다. finalize는 마지막에 한 번만 실행해 실패 사유를 응답으로 만든다.
    # BEGIN 20261231-A-05-06
    for name in TASKS:
        g.add_edge(name, "verify")
    g.add_conditional_edges("verify", after_verify, {"retry": "power", "finish": "finalize"})
    g.add_edge("finalize", END)
    # END 20261231-A-05-06

    # 체크포인터를 연결하지 않아 invoke()를 호출할 때마다 빈 기록에서 시작합니다.
    return g.compile()
