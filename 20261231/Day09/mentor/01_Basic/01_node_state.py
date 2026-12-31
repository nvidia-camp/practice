"""1교시 Basic | Node의 반환값이 원본 사전과 어떻게 다른지 비교합니다. (교안 5~16쪽)"""

from typing import TypedDict


class State(TypedDict):
    # 해설 20261231-B-01-01 · 원문과 응답의 필드 선언
    # query는 받은 문장, answer는 처리 결과다. 두 문자열을 따로 두면 실행 전후에 원문이 보존됐는지 비교할 수 있다.
    # TypedDict는 키와 자료형만 선언한다. 실제 초깃값은 run()에서 initial을 만들 때 넣는다.
    # BEGIN 20261231-B-01-01
    query: str
    answer: str
    # END 20261231-B-01-01


def echo(state: State) -> dict:
    # 해설 20261231-B-01-02 · echo가 갱신할 값만 반환
    # echo는 바뀌는 값인 answer만 돌려준다. "안녕"을 넣으면 반환값은 {"answer": "안녕"}이다.
    # 이때 initial의 answer는 여전히 빈 문자열이다. 두 딕셔너리를 합친 final에서만 응답이 바뀐다.
    # BEGIN 20261231-B-01-02
    text = state["query"]
    return {"answer": text}
    # END 20261231-B-01-02


def run(text: str) -> None:
    initial: State = {"query": text, "answer": ""}
    update = echo(initial)
    # 두 딕셔너리를 합치면 같은 키에는 오른쪽 값이 남습니다.
    # 여기서는 직접 합치지만 2교시부터는 그래프가 노드의 반환값을 반영합니다.
    final = {**initial, **update}
    print("입력", initial, "→ Node 반환", update, "→ 병합 결과", final)
    assert set(State.__annotations__) == {"query", "answer"}
    assert all(t is str for t in State.__annotations__.values())
    assert initial == {"query": text, "answer": ""}, "원본이 바뀌었습니다."
    assert update == {"answer": text}, "변경할 키는 answer 하나입니다."
    assert final == {"query": text, "answer": text}


if __name__ == "__main__":
    run("보고서 조회")
    run("전력 예측")
    print("[PASS] 두 입력 모두 원문은 유지되고 응답은 입력에 따라 달라집니다.")
