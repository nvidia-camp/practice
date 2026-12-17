"""46p · N:1 Lookup을 검증하며 결합합니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import pandas as pd


def merge_labels(clean, schema):
    if not schema.get("lookup"):
        return clean.copy(), {
            "input": len(clean),
            "output": len(clean),
            "matched": None,
            "unmatched": None,
            "status": "not_applicable",
        }
    label = schema["label"]
    field = schema["lookup_field"]
    lookup = pd.DataFrame(
        [(r["key"], r["name"]) for r in schema["lookup"]], columns=[label, field]
    )

    # 해설 20261221-A-05-01 · 원천 행을 보존하는 라벨 결합 [필수]
    # 1. 코드에 대응하는 이름이 없어도 어떤 원천 행이 문제인지 찾아야 하므로 왼쪽 표를 보존합니다.
    # 2. on은 연결할 키입니다. how="left"는 원천을 유지하고 validate="many_to_one"은 오른쪽 키의 중복을 차단합니다.
    # 3. indicator=True는 _merge 열을 추가합니다. both와 left_only를 구분해 다음 단계에서 누락을 셉니다.
    # BEGIN 20261221-A-05-01
    merged = clean.merge(lookup, on=label, how="left", validate="many_to_one", indicator=True)
    # END 20261221-A-05-01

    # 해설 20261221-A-05-02 · 라벨 미매칭 건수 계산 [필수]
    # 1. 이름 칸이 비었다는 사실만으로는 연결할 키가 없었는지 판단할 수 없습니다.
    # 2. ne는 지정한 값과 다른 위치를 표시합니다. 그 결과를 합하면 일치하지 않은 원천 행 수입니다.
    # 3. 개수가 0인지 확인한 뒤 _merge를 제거합니다. 원천에 키가 50번 나오면 누락된 코드 하나가 50행에 영향을 줍니다.
    # BEGIN 20261221-A-05-02
    unmatched = int(merged["_merge"].ne("both").sum())
    # END 20261221-A-05-02

    # 해설 20261221-A-05-03 · 잘못된 결합 결과 차단 [필수]
    # 1. 결합으로 행이 늘어나는 문제와 키가 누락되는 문제는 서로 독립적입니다.
    # 2. 두 조건 중 하나만 어겨도 실패하도록 연결합니다. 미매칭 수가 0이면 거짓으로 평가됩니다.
    # 3. 정상 결과만 반환해야 뒤에서 결합 보고서에 pass가 잘못 기록되지 않습니다.
    # BEGIN 20261221-A-05-03
    if len(merged) != len(clean) or unmatched:
        raise ValueError("결합 관계 또는 라벨 매핑 오류")
    # END 20261221-A-05-03
    return merged.drop(columns="_merge"), {
        "input": len(clean),
        "output": len(merged),
        "matched": len(merged) - unmatched,
        "unmatched": unmatched,
        "status": "pass",
    }
