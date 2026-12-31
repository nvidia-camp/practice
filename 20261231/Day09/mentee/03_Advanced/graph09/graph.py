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

    # TODO 20261231-A-05-05 · 요청당 한 개의 업무만 실행하도록 연결하기
    # START를 prepare에 연결하고 g.add_conditional_edges로 prepare 뒤에 route를 등록하세요.
    # TASKS의 네 이름만 같은 이름의 노드에 대응시킵니다. route는 함수 자체를 넘깁니다.
    # 27일 입력이면 unsupported로 가고 power 호출은 0회여야 합니다.
    # BEGIN 20261231-A-05-05
    raise NotImplementedError("20261231-A-05-05")
    # END 20261231-A-05-05

    # TODO 20261231-A-05-06 · 각 경로를 검증과 종료 지점까지 연결하기
    # TASKS의 모든 노드에서 verify로 고정 간선을 하나씩 연결하세요.
    # verify 뒤에는 after_verify 조건만 둡니다. 'retry'는 power로, 'finish'는 finalize로 보내고 finalize를 END와 잇습니다.
    # 일시 오류가 두 번 나면 power와 verify가 각각 두 번, finalize는 한 번 실행되는지 확인하세요.
    # BEGIN 20261231-A-05-06
    raise NotImplementedError("20261231-A-05-06")
    # END 20261231-A-05-06

    # 체크포인터를 연결하지 않아 invoke()를 호출할 때마다 빈 기록에서 시작합니다.
    return g.compile()
