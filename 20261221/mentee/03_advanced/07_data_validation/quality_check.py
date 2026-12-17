"""7교시 · 품질관리 계획서와 실행 결과의 Rule ID를 대조합니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import pandas as pd
import numpy as np
from common.config import output, sha256, write_json, save_csv
from common.context import get_context, load_stage, record_stage, begin_stage
from common.validation import row_checks
from quality_gate import decide


def assess(ctx, clean, rejected, candidates, processed):
    s = ctx.schema
    raw = ctx.raw
    checks = []

    def rule(rule_id, metric, expected, actual, passed=None, review=False):
        status = "not_checked" if passed is None else ("pass" if passed else "failed")
        if review:
            status = "review_required"
        checks.append(
            {
                "rule_id": rule_id,
                "metric": metric,
                "expected": expected,
                "actual": actual,
                "status": status,
            }
        )

    # 정제 후 유효성·결측을 검사하며, 격리한 입력 오류를 숨기지 않습니다.
    x, complete, valid_value, valid_label = row_checks(processed[s["required"]], s)
    n = len(processed)
    rule("COM-001", "required_missing_rows", 0, int((~complete).sum()), bool(n and complete.all()))

    # TODO 20261221-A-07-02 · row_checks가 반환한 valid_value에서 참인 행만 세세요. [필수]
    # 수행 · 정수 valid_rows에 담아 다음 줄의 VAL-001에 전달하세요. 다른 규칙의 마스크와 섞지 마세요.
    # 확인 · 기본 Iris에서는 유효 행 수와 가공 행 수 n이 모두 150입니다.
    # BEGIN 20261221-A-07-02
    raise NotImplementedError("20261221-A-07-02 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-07-02
    rule("VAL-001", "valid_numeric_rows", n, valid_rows, bool(n and valid_value.all()))
    rule("VAL-002", "valid_label_rows", n, int(valid_label.sum()), bool(n and valid_label.all()))

    # TODO 20261221-A-07-03 · processed의 sample_id가 전체 표에서 한 번씩만 나타나는지 검사하세요. [필수]
    # 수행 · 중복이 없을 때만 참이 되는 불리언 하나를 unique에 담으세요.
    # 확인 · 두 행의 측정값이 같더라도 ID가 서로 다르면 이 검사는 통과할 수 있습니다.
    # BEGIN 20261221-A-07-03
    raise NotImplementedError("20261221-A-07-03 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-07-03
    rule("UNI-001", "sample_id_unique", True, unique, unique and n > 0)
    rule(
        "UNI-001",
        "same_value_candidates",
        "검토 대상",
        len(candidates),
        True,
        review=len(candidates) > 0,
    )
    if s.get("lookup"):
        expected = processed[s["label"]].map({r["key"]: r["name"] for r in s["lookup"]})
        matches = processed[s["lookup_field"]].eq(expected) & expected.notna()
        rule("CON-001", "label_mapping_matches", n, int(matches.sum()), bool(n and matches.all()))
    else:
        rule("CON-001", "label_mapping", "해당 없음", "not_applicable", True)

    # TODO 20261221-A-07-04 · raw 행 수가 clean과 rejected의 행 수 합인지, clean 행 수가 가공 행 수 n과 같은지 확인하세요. [필수]
    # 수행 · 두 등식이 맞고 n이 0보다 클 때만 counts_ok를 참으로 두세요.
    # 확인 · 입력·정제·격리·가공이 모두 0행이면 두 등식이 맞아도 거짓이어야 합니다.
    # BEGIN 20261221-A-07-04
    raise NotImplementedError("20261221-A-07-04 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-07-04
    rule("REC-001", "row_reconciliation", len(raw), len(clean) + len(rejected), counts_ok)
    source_ok = sha256(ctx.source) == ctx.source_hash
    rule("REC-001", "source_sha256_unchanged", True, source_ok, source_ok)
    # 행 ID가 겹치거나 빠지지 않는지 확인합니다.
    cids = set(clean.sample_id)
    rids = set(rejected.sample_id)
    pids = set(processed.sample_id)

    # TODO 20261221-A-07-05 · 정제 ID cids와 격리 ID rids가 겹치지 않고 합치면 1부터 원천 행 수까지가 되는지 확인하세요. [필수]
    # 수행 · clean과 rejected 각각의 ID가 유일하고 cids가 가공 ID pids와도 같을 때만 ids_ok를 참으로 두세요.
    # 확인 · 행 수를 유지한 채 ID 하나를 다른 번호로 바꿔도 검사가 실패해야 합니다.
    # BEGIN 20261221-A-07-05
    raise NotImplementedError("20261221-A-07-05 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-07-05
    rule("REC-001", "source_id_coverage", True, bool(ids_ok), bool(ids_ok))
    # 가공 결과에 원천 정제값이 유지됐는지 대조합니다.
    base_ok = False
    try:
        pd.testing.assert_frame_equal(
            clean.sort_values("sample_id")[["sample_id"] + s["required"]].reset_index(drop=True),
            processed.sort_values("sample_id")[["sample_id"] + s["required"]].reset_index(
                drop=True
            ),
            check_dtype=False,
            rtol=1e-9,
            atol=1e-10,
        )
        base_ok = True
    except AssertionError:
        pass
    rule("CON-001", "cleaned_values_preserved", True, base_ok, base_ok)
    for f in s["features"]:
        a, b = processed[f["left"]], processed[f["right"]]
        if f["op"] == "mul":
            expected = a * b
        elif f["op"] == "div":
            expected = a / b.replace(0, np.nan)
        elif f["op"] == "add":
            expected = a + b
        else:
            expected = a - b

        # TODO 20261221-A-07-06 · expected와 processed에서 f의 name으로 고른 실제 열을 행별로 대조하세요. [필수]
        # 수행 · n이 양수이고 양쪽 모두 유한하며 상대 허용오차 1e-9, 절대 허용오차 1e-10 이내일 때만 correct를 참으로 두세요.
        # 확인 · 계산값을 임의로 한 곳만 바꿔도 해당 수식 규칙이 실패해야 합니다.
        # BEGIN 20261221-A-07-06
        raise NotImplementedError("20261221-A-07-06 · 이 줄을 구현 코드로 교체하세요.")
        # END 20261221-A-07-06
        rule("CON-001", f["name"] + "_formula", True, correct, correct)
    rule("ACC-001", "external_accuracy", "독립 원천/측정 근거 확인", "not_verified", None)
    rule(
        "ACC-001",
        "source_version_timeliness",
        "업무 기준으로 갱신 시점 확인",
        "not_verified",
        None,
    )
    if len(rejected):
        rule(
            "REC-001",
            "quarantine_review",
            "격리 원인·사용 여부 검토",
            len(rejected),
            True,
            review=True,
        )
    status = decide(checks, bool(len(candidates) or len(rejected)))
    return {
        **ctx.evidence(),
        "status": status,
        "approved": False,
        "input_rows": len(raw),
        "input_columns": len(raw.columns),
        "cleaned_rows": len(clean),
        "rejected_rows": len(rejected),
        "processed_rows": n,
        "processed_columns": len(processed.columns),
        "duplicate_candidates": len(candidates),
        "duplicate_excess": int(clean.duplicated(subset=s["required"]).sum()),
        "raw_missing_cells": int(raw.isna().sum().sum()),
        "processed_required_missing_cells": int(processed[s["required"]].isna().sum().sum()),
        "source_unchanged": source_ok,
        "checks": checks,
        "notes": "독립 정확성·적시성은 미검증. 승인 전 실제 학습/적재 보류.",
    }


def save_report(result, out):
    write_json(out / "quality_report.json", result)
    save_csv(pd.DataFrame(result["checks"]), out / "validation_results.csv")


def main():
    begin_stage(7)
    ctx = get_context()
    clean = load_stage(ctx, 4, "cleaned.csv")
    rejected = load_stage(ctx, 4, "rejected_rows.csv")
    candidates = load_stage(ctx, 4, "duplicate_candidates.csv")
    processed = load_stage(ctx, 6, "features.csv")
    result = assess(ctx, clean, rejected, candidates, processed)
    out = output(7)
    save_report(result, out)
    record_stage(ctx, out, ["quality_report.json", "validation_results.csv"])
    print(result["status"], result["processed_rows"], result["processed_columns"])
    if result["status"] == "failed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
