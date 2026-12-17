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

    # TODO 20261221-B-05-01 · clean을 왼쪽, lookup을 오른쪽에 놓고 label 열로 왼쪽 결합하세요. [필수]
    # 수행 · 오른쪽 키가 중복되면 거부하는 다대일 검사를 켜고, 일치 여부를 담은 _merge 열까지 포함해 merged에 저장하세요.
    # 확인 · 기본 Iris는 150행 그대로입니다. 없는 키는 누락되지 않고 left_only로 남아야 합니다.
    # BEGIN 20261221-B-05-01
    raise NotImplementedError("20261221-B-05-01 · 이 줄을 구현 코드로 교체하세요.")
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
