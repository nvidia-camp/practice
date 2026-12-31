"""5교시 Basic | 이미 만든 전력 Tool을 한 개의 Node에서 호출합니다. (교안 48~59쪽 · 1단계)

python 05_tool_graph.py                모의 Tool로 먼저 확인
python 05_tool_graph.py --live-power   DAY08_DIR 및 AI Core 서버 준비 후 실행
"""
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from adapters.lesson5 import options, prepare_power, run


class State(TypedDict, total=False):
    days: list[dict]   # 입력에 담긴 연속 28일의 전력 소비량
    result: dict       # Tool이 반환한 다음 날의 예측값
    trace: list[str]   # 이 실습에서는 업무 Node 하나만 실행


def build_graph(power_tool):
    # 호출할 Tool은 Graph를 만들 때 정합니다. State에는 입력과 결과만 보관합니다.
    def power(state: State) -> dict:
        # 해설 20261231-B-05-01 · 전력 Tool에 28일 입력 전달
        # 전력 도구는 days에 담긴 28개 측정값만 받는다. task는 도구 안에서 정하므로 상태 전체를 넘길 필요가 없다.
        # 제공된 자료의 마지막 날은 2014-12-31이다. prediction이 가리키는 날짜는 그 다음 날인 2015-01-01이고 단위는 GWh다.
        # BEGIN 20261231-B-05-01
        prediction = power_tool.invoke({"days": state["days"]})
        # END 20261231-B-05-01

        # 그래프 밖에서 도구를 직접 호출한 기록은 trace에 남지 않습니다.
        # Node는 변경한 필드만 돌려줍니다. LangGraph가 days를 그대로 유지합니다.
        return {"result": prediction, "trace": ["power"]}

    builder = StateGraph(State)
    builder.add_node("power", power)
    builder.add_edge(START, "power")
    builder.add_edge("power", END)
    return builder.compile()


def main():
    args = options(include_report=False)
    # 모의 수치와 실제 예측값은 다릅니다. 같은 모드에서 두 경로의 결과를 비교합니다.
    days, power_tool, expected = prepare_power(args.live_power)
    graph = build_graph(power_tool)
    out = graph.invoke({"days": days})
    assert out["days"] == days and out["trace"] == ["power"]
    assert out["result"] == expected, "Tool 직접 호출과 Node의 결과가 다릅니다."
    assert out["result"]["unit"] == "GWh"
    print("Graph 결과", out["result"])
    print("실행 경로", out["trace"], "· Tool 직접 호출과 일치")


if __name__ == "__main__":
    run(main)
