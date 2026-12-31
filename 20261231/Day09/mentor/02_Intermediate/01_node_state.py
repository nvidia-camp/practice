"""1교시 Intermediate | 원문을 보존하며 공백 정리와 응답 생성을 분리합니다. (교안 5~16쪽)"""

from typing import TypedDict


class State(TypedDict):
    # 해설 20261231-I-01-01 · 세 가지 상태 필드 선언
    # query를 보존하면 정리 과정에서 무엇이 바뀌었는지 비교할 수 있다. clean은 정리한 문장, answer는 접수 문구다.
    # 세 필드의 자료형은 모두 str이다. run()은 query에 원문을 넣고 나머지 두 값은 비워 둔다.
    # BEGIN 20261231-I-01-01
    query: str
    clean: str
    answer: str
    # END 20261231-I-01-01


def normalize(state: State) -> dict:
    # 해설 20261231-I-01-02 · 원문 양끝의 공백 제거
    # 인수 없이 strip()을 호출하면 문자열 양끝의 공백만 사라진다. " 전력  예측 " 안의 두 칸은 그대로 남는다.
    # clean만 반환하므로 이 값을 병합한 뒤에도 query에는 양끝 공백이 남아 있다.
    # BEGIN 20261231-I-01-02
    return {"clean": state["query"].strip()}
    # END 20261231-I-01-02


def answer(state: State) -> dict:
    # 해설 20261231-I-01-03 · 정리된 요청으로 응답 생성
    # answer가 clean을 사용해야 접수 문구에 불필요한 공백이 들어가지 않는다.
    # "  보고서 조회 "를 정리한 뒤 호출하면 answer의 값은 "접수: 보고서 조회"가 된다.
    # BEGIN 20261231-I-01-03
    return {"answer": "접수: " + state["clean"]}
    # END 20261231-I-01-03


def run(text: str) -> None:
    initial: State = {"query": text, "clean": "", "answer": ""}
    update = normalize(initial)
    # 해설 20261231-I-01-04 · 두 번의 부분 갱신을 순서대로 적용
    # 딕셔너리를 펼쳐 합칠 때 같은 키는 오른쪽 값이 남는다. initial 뒤에 update를 놓아야 clean에 정리한 문장이 들어간다.
    # answer에는 병합을 마친 cleaned를 넘긴다. reply까지 합친 final에서 원문, 정리한 문장, 응답을 한꺼번에 비교할 수 있다.
    # BEGIN 20261231-I-01-04
    cleaned = {**initial, **update}
    reply = answer(cleaned)
    final = {**cleaned, **reply}
    # END 20261231-I-01-04

    print("초기 상태", initial)
    print("normalize 반환", update, "→ 중간 상태", cleaned)
    print("answer 반환", reply, "→ 최종 상태", final)
    assert State.__annotations__ == {"query": str, "clean": str, "answer": str}
    assert initial == {"query": text, "clean": "", "answer": ""}
    assert update == {"clean": text.strip()}
    assert cleaned == {**initial, "clean": text.strip()}
    assert reply == {"answer": "접수: " + text.strip()}
    assert final == {"query": text, "clean": text.strip(), "answer": reply["answer"]}


if __name__ == "__main__":
    run("  보고서 조회 ")
    run(" 전력  예측  ")
    print("[PASS] 원문 유지, 양끝 공백 제거, 응답 생성")
