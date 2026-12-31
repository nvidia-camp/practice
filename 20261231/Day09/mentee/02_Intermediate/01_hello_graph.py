"""1교시 공통 | 첫 그래프 실행과 Python 환경 확인 (교안 5~16쪽 · 완성 예제)

python -m pip show langgraph의 Location과 실행 시 출력되는 패키지 경로를 비교하세요.
QUERY를 바꿔 실행하면 answer에도 바꾼 문장이 그대로 나옵니다.
"""

import sys
from importlib.metadata import distribution
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


QUERY = "안녕하세요"


class State(TypedDict):
    # query는 사용자가 준 원문, answer는 Node가 채울 결과입니다.
    # TypedDict의 표기는 코드 편집기와 타입 검사기에 자료형을 알려 줍니다.
    query: str
    answer: str


def echo(state: State) -> dict:
    # 이 Node는 원문을 읽고 응답만 반환합니다. 원문은 Graph가 유지합니다.
    # 네트워크, LLM, GPU 없이 입력부터 출력까지 연결을 확인할 수 있습니다.
    return {"answer": state["query"]}


def main() -> None:
    package = distribution("langgraph")
    print("Python", sys.version.split()[0], sys.executable)
    print("LangGraph", package.version, package.locate_file(""))

    # 1. 함수 객체 echo를 등록합니다. echo()로 쓰면 등록 전에 호출됩니다.
    builder = StateGraph(State)
    builder.add_node("echo", echo)

    # 2. START와 END는 가상의 경계입니다. 문자열 "echo"는 위에서 등록한 이름입니다.
    builder.add_edge(START, "echo")
    builder.add_edge("echo", END)

    # 3. compile은 실행 가능한 Graph를 만들고, invoke는 요청 한 건을 처리합니다.
    graph = builder.compile()
    initial: State = {"query": QUERY, "answer": ""}
    result = graph.invoke(initial)

    print("입력", initial)
    print("출력", result)
    assert result == {"query": QUERY, "answer": QUERY}, "입력과 응답을 비교하세요."
    print("[PASS] START → echo → END")


if __name__ == "__main__":
    main()
