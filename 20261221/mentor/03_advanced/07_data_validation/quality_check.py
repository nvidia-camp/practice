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

    # 2교시 품질관리 계획서의 규칙 ID는 한 가지 이상 지표에 연결됩니다. metric으로 세부 검사를 구분합니다.
    # passed가 None인 검사는 독립 근거가 없습니다. 이 경우 미검증을 유지해야 담당자의 확인을 받을 수 있습니다.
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

    # 해설 20261221-A-07-02 · 유효한 수치 행 수 계산 [필수]
    # 1. 수치 검증이 몇 행에서 성공했는지 보여 줘야 실패의 규모도 알 수 있습니다.
    # 2. valid_value는 유한성 검사와 지정 열의 양수 조건을 결합합니다. 불리언 합은 참인 행 수입니다.
    # 3. 필수값과 라벨은 별도 규칙에서 보고합니다. 이 값을 전체 규칙의 통과 건수로 해석하지 않습니다.
    # BEGIN 20261221-A-07-02
    valid_rows = int(valid_value.sum())
    # END 20261221-A-07-02
    rule("VAL-001", "valid_numeric_rows", n, valid_rows, bool(n and valid_value.all()))
    rule("VAL-002", "valid_label_rows", n, int(valid_label.sum()), bool(n and valid_label.all()))

    # 해설 20261221-A-07-03 · 가공 결과의 행 식별자 검사 [필수]
    # 1. 측정값이 같다는 이유로 원천 관측을 삭제하면 안 됩니다. 대신 각 행을 다시 찾을 키를 확인합니다.
    # 2. is_unique는 열 전체를 검사하는 속성입니다. 행별 마스크와 달리 판정 한 개를 반환합니다.
    # 3. 빈 표의 키도 형식상 유일할 수 있어 다음 줄에서 실제 행 수가 양수인지 따로 확인합니다.
    # BEGIN 20261221-A-07-03
    unique = bool(processed.sample_id.is_unique)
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

    # 해설 20261221-A-07-04 · 정제 전후 행 수와 빈 결과 검사 [필수]
    # 1. 격리 중 유실과 결합 중 행 수 변화를 각각 찾아야 합니다. 후보 표는 정제 표와 겹치므로 더하지 않습니다.
    # 2. 첫 등식은 원천 전체가 분할됐는지, 둘째 등식은 정제 후 행이 보존됐는지 검사합니다.
    # 3. 양수 조건으로 빈 결과를 거릅니다. 행 수가 같아도 ID가 바뀔 수 있어 식별자 검사도 필요합니다.
    # BEGIN 20261221-A-07-04
    counts_ok = len(raw) == len(clean) + len(rejected) and len(clean) == n and n > 0
    # END 20261221-A-07-04
    rule("REC-001", "row_reconciliation", len(raw), len(clean) + len(rejected), counts_ok)
    source_ok = sha256(ctx.source) == ctx.source_hash
    rule("REC-001", "source_sha256_unchanged", True, source_ok, source_ok)
    # 행 ID가 겹치거나 빠지지 않는지 확인합니다.
    cids = set(clean.sample_id)
    rids = set(rejected.sample_id)
    pids = set(processed.sample_id)

    # 해설 20261221-A-07-05 · 행 식별자의 분할과 보존 검사 [필수]
    # 1. 총건수만으로 찾을 수 없는 중복 배정과 누락을 같은 식별자 기준으로 찾습니다.
    # 2. 교집합으로 겹침을 확인하고 합집합을 원천 번호 전체와 비교합니다. range의 끝값은 포함되지 않습니다.
    # 3. 집합이 중복을 없애므로 원래 두 열의 유일성도 따로 확인합니다. 가공본 유일성은 20261221-A-07-03에서 검사합니다.
    # BEGIN 20261221-A-07-05
    expected_ids = set(range(1, len(raw) + 1))
    disjoint = cids.isdisjoint(rids)
    complete_ids = (cids | rids) == expected_ids
    unique_ids = clean.sample_id.is_unique and rejected.sample_id.is_unique
    ids_ok = disjoint and complete_ids and unique_ids and cids == pids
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

        # 해설 20261221-A-07-06 · 파생 수식과 실제 열의 오차 비교 [필수]
        # 1. CSV 입출력에서 작은 반올림 차이가 생기므로 실수의 완전 일치만 요구하면 정상값도 거부할 수 있습니다.
        # 2. allclose의 rtol은 기대값 크기에 비례한 폭이고 atol은 0 근처에서 필요한 절대 폭입니다. 기대값을 두 번째에 둡니다.
        # 3. 비교에 앞서 양쪽이 모두 유한한지 확인합니다. 단위 테스트가 비율 하나만 바꾸어 실패를 재현합니다.
        # BEGIN 20261221-A-07-06
        actual = processed[f["name"]]
        finite = np.isfinite(expected).all() and np.isfinite(actual).all()
        correct = bool(n > 0 and finite and np.allclose(actual, expected, rtol=1e-9, atol=1e-10))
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
