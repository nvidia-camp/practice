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

    # TODO 20261221-A-05-01 · clean을 왼쪽, lookup을 오른쪽에 놓고 label 열로 왼쪽 결합하세요. [필수]
    # 수행 · 오른쪽 키가 중복되면 거부하는 다대일 검사를 켜고, 일치 여부를 담은 _merge 열까지 포함해 merged에 저장하세요.
    # 확인 · 기본 Iris는 150행 그대로입니다. 없는 키는 누락되지 않고 left_only로 남아야 합니다.
    # BEGIN 20261221-A-05-01
    raise NotImplementedError("20261221-A-05-01 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-05-01

    # TODO 20261221-A-05-02 · merged의 _merge 열에서 두 표에 모두 존재한다는 뜻인 both가 아닌 행을 세세요. [필수]
    # 수행 · 미매칭 건수를 정수 unmatched에 담으세요. 이 단계에서는 _merge 열을 지우지 마세요.
    # 확인 · 기본 결합은 0건입니다. 키 하나가 빠졌다면 그 키에 해당하는 원천 행이 모두 집계돼야 합니다.
    # BEGIN 20261221-A-05-02
    raise NotImplementedError("20261221-A-05-02 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-05-02

    # TODO 20261221-A-05-03 · 결합 전 clean과 결합 후 merged의 행 수를 비교하고 unmatched도 확인하세요. [필수]
    # 수행 · 행 수가 달라졌거나 미매칭이 한 건이라도 있으면 ValueError로 중단하세요.
    # 확인 · 오른쪽에서 키를 하나 빼면 행 수가 그대로여도 중단돼야 합니다.
    # BEGIN 20261221-A-05-03
    raise NotImplementedError("20261221-A-05-03 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-05-03
    return merged.drop(columns="_merge"), {
        "input": len(clean),
        "output": len(merged),
        "matched": len(merged) - unmatched,
        "unmatched": unmatched,
        "status": "pass",
    }
