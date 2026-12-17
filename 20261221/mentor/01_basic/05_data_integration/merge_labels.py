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

    # 해설 20261221-B-05-01 · 원천 행을 보존하는 라벨 결합 [필수]
    # 1. 코드에 대응하는 이름이 없어도 어떤 원천 행이 문제인지 찾아야 하므로 왼쪽 표를 보존합니다.
    # 2. on은 연결할 키입니다. how="left"는 원천을 유지하고 validate="many_to_one"은 오른쪽 키의 중복을 차단합니다.
    # 3. indicator=True는 _merge 열을 추가합니다. both와 left_only를 구분해 다음 단계에서 누락을 셉니다.
    # BEGIN 20261221-B-05-01
    merged = clean.merge(lookup, on=label, how="left", validate="many_to_one", indicator=True)
    # END 20261221-B-05-01
    unmatched = int(merged["_merge"].ne("both").sum())
    if len(merged) != len(clean) or unmatched:
        raise ValueError("결합 관계 또는 라벨 매핑 오류")
    return merged.drop(columns="_merge"), {
        "input": len(clean),
        "output": len(merged),
        "matched": len(merged) - unmatched,
        "unmatched": unmatched,
        "status": "pass",
    }
