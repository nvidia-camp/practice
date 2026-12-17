"""3교시 · 결측·중복 및 격리 시연. 실제 원천과 테스트 사본을 구분합니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import pandas as pd
from common.context import get_context, record_stage
from common.config import output, save_csv, write_json
from detect_duplicates import duplicates
from quarantine import clean_rows
from compare_imputation import compare_imputation


def missing_report(df):
    if df.empty:
        raise ValueError("빈 데이터: 결측률 계산 불가")

    # TODO 20261221-B-03-01 · df에서 열마다 비어 있는 셀의 개수를 따로 세세요. [필수]
    # 수행 · 열 이름을 인덱스로 유지하는 Series를 count에 담으세요. 전체 합계로 줄이지 마세요.
    # 확인 · 4행 중 한 칸이 빈 열은 뒤의 계산에서 1건, 25%가 되어야 합니다.
    # BEGIN 20261221-B-03-01
    raise NotImplementedError("20261221-B-03-01 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-B-03-01
    rate = count / len(df) * 100
    return pd.DataFrame(
        {"column": count.index, "missing_count": count.values, "missing_rate": rate.values}
    )


def main():
    ctx = get_context()
    raw = ctx.raw
    out = output(3)
    save_csv(missing_report(raw), out / "missing_report.csv")
    clean, rejected = clean_rows(raw, ctx.schema)
    candidates = duplicates(clean, ctx.schema["required"])
    save_csv(candidates, out / "duplicate_candidates.csv")
    save_csv(rejected, out / "rejected_rows.csv")
    # 실제 오류가 없는 Iris에서는 오류를 주입한 별도 사본으로 검사합니다.
    from common.loaders import load_iris
    from common.config import MEAS, COLS
    from common.config import read_json, ROOT

    fixture = load_iris().astype(object)
    fixture.loc[0, MEAS[0]] = "bad"
    fixture.loc[1, "target"] = 9
    fixture_schema = read_json(ROOT / "02_schema_quality/schema.json")
    if fixture_schema["required"] == COLS:
        valid_f, rejected_f = clean_rows(fixture, fixture_schema)
        save_csv(rejected_f, out / "fixtures/fixture_rejected_rows.csv")
        write_json(
            out / "fixtures/fixture_result.json",
            {
                "kind": "test_only",
                "input": len(fixture),
                "valid": len(valid_f),
                "rejected": len(rejected_f),
            },
        )
    compare_imputation(out / "fixtures")
    write_json(
        out / "missing_duplicate_summary.json",
        {
            **ctx.evidence(),
            "input": len(raw),
            "valid": len(clean),
            "rejected": len(rejected),
            "candidates": len(candidates),
            "excess": int(clean.duplicated(subset=ctx.schema["required"]).sum()),
        },
    )
    record_stage(
        ctx,
        out,
        [
            "missing_report.csv",
            "duplicate_candidates.csv",
            "rejected_rows.csv",
            "missing_duplicate_summary.json",
        ],
    )
    print(
        "실제 원천:",
        len(raw),
        "정상:",
        len(clean),
        "격리:",
        len(rejected),
        "동일값 후보:",
        len(candidates),
    )


if __name__ == "__main__":
    main()
