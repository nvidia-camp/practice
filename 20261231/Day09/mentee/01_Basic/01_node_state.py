"""1교시 Basic | Node의 반환값이 원본 사전과 어떻게 다른지 비교합니다. (교안 5~16쪽)"""

from typing import TypedDict


class State(TypedDict):
    # TODO 20261231-B-01-01 · 원문과 응답의 필드 선언
    # State에 원문 query와 응답 answer를 모두 str로 선언하세요.
    # 필드에는 자료형만 적습니다. 실제 값은 아래 run()에서 넣습니다.
    # 문자열 필드 선언 예시 → title: str
    # BEGIN 20261231-B-01-01
    raise NotImplementedError("20261231-B-01-01")
    # END 20261231-B-01-01


def echo(state: State) -> dict:
    # TODO 20261231-B-01-02 · echo가 갱신할 값만 반환
    # state에서 query를 읽고, 같은 문자열을 answer에 담은 새 딕셔너리를 반환하세요.
    # 원본은 그대로 둡니다. "안녕"을 넣었을 때 반환값은 {"answer": "안녕"}입니다.
    # BEGIN 20261231-B-01-02
    raise NotImplementedError("20261231-B-01-02")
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
