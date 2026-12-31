"""Basic 추가 검사. check.py가 요청한 한 교시만 불러옵니다.

간선 누락, 혼합 요청, 빈 결과 목록 등 기본 예제로 놓치기 쉬운 경우를 검사합니다.
"""
from importlib import import_module
import sys
from unittest.mock import patch

from langgraph.graph import END, START, StateGraph


def check_edges():
    # 실행이 끝났더라도 END를 명시했는지는 따로 점검합니다.
    # add_edge를 호출할 때 인자를 기록하고 원래 메서드도 그대로 실행합니다.
    lesson = import_module("02_sequence_graph")
    registered = []
    original = StateGraph.add_edge

    def record(builder, start_key, end_key):
        registered.append((start_key, end_key))
        return original(builder, start_key, end_key)

    with patch.object(StateGraph, "add_edge", record):
        lesson.build_graph()
    expected = {(START, "normalize"), ("normalize", "respond"), ("respond", END)}
    assert len(registered) == 3 and set(registered) == expected, (
        f"B-02-02 · START부터 END까지 세 간선을 직접 연결하세요. 현재 등록 {registered}"
    )


def check_routing():
    # '기능 안내'는 and와 or가 모두 참인 입력입니다. 하나씩 주면 차이가 드러납니다.
    graph = import_module("03_route_graph").build_graph()
    for query in ("기능", "안내"):
        out = graph.invoke({"query": query, "task": "", "answer": "", "trace": []})
        assert out["task"] == "help" and out["trace"] == ["classify"], (
            f"B-03-01 · {query!r} 한 단어로도 help를 선택하고 END로 이동해야 합니다."
        )


def check_exhaustion():
    # 모의 결과가 아예 없거나 두 번째 시도에 결과가 없을 수 있습니다.
    graph = import_module("04_loop_graph").build_graph()
    for outcomes, expected_count in [([], 1), (["temporary"], 2)]:
        state = {"task": "power", "outcomes": outcomes, "attempts": 0,
                 "status": "pending", "trace": [], "answer": ""}
        try:
            out = graph.invoke(state, config={"recursion_limit": 12})
        except IndexError:
            raise AssertionError("B-04-01 · outcomes에 i번째 원소가 있는지 먼저 확인하세요.") from None
        assert (out["status"], out["attempts"], out["answer"]) == (
            "permanent", expected_count, "실패"
        ), f"B-04-01 · 모의 결과가 소진되면 permanent 상태로 종료하세요. 입력 {outcomes}"


if __name__ == "__main__":
    {2: check_edges, 3: check_routing, 4: check_exhaustion}[int(sys.argv[1])]()
