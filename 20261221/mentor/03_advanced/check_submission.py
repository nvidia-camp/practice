"""Iris와 Dry Bean 실습의 저장 결과를 교시 순서대로 읽기 전용 점검합니다."""

import argparse
import sys
import pandas as pd
import numpy as np
from openpyxl import load_workbook
from common.config import ROOT, LEVEL, IRIS, COLS, PERIODS, read_json, sha256
from check_progress import inspect_tasks

sys.path.insert(0, str(ROOT / PERIODS[7]))
from verify_outputs import latest, verify


def ensure(condition, reason):
    if not condition:
        raise ValueError(reason)


def csv(p):
    return pd.read_csv(p, encoding="utf-8-sig")


def chart(path):
    with path.open("rb") as f:
        ensure(f.read(8) == b"\x89PNG\r\n\x1a\n", f"그림을 확인하세요 — {path.name}")


def check_summary(folder):
    table = csv(folder / "class_summary.csv")
    ensure(
        list(table) == ["species", "count", "mean", "minimum", "maximum"],
        "20261221-A-05-04 · 그룹 및 네 가지 통계 열의 이름과 순서",
    )
    ensure(
        len(table) == 3 and set(table.species) == {"setosa", "versicolor", "virginica"},
        "20261221-A-05-04 · 품종 3종",
    )
    observed = table.set_index("species").sort_index().to_numpy()
    ensure(
        np.allclose(
            observed, [[50, 1.462, 1.0, 1.9], [50, 4.26, 3.0, 5.1], [50, 5.552, 4.5, 6.9]]
        ),
        "20261221-A-05-04 · 품종별 꽃잎 길이 집계",
    )


def check_period(h):
    folder = ROOT / PERIODS[h - 1] / "outputs"

    def data(name):
        return read_json(folder / name)

    def frame(name):
        return csv(folder / name)

    if 3 <= h <= 7:
        m = data("stage_manifest.json")
        ensure(
            m["source_sha256"] == sha256(IRIS)
            and m["schema_sha256"] == sha256(ROOT / PERIODS[1] / "schema.json"),
            "원천 또는 스키마 변경",
        )
        for name, digest in m["files"].items():
            ensure(
                sha256(folder / name) == digest,
                f"{name}이 변경됐습니다. 해당 교시부터 다시 실행하세요.",
            )
    if h == 1:
        p = data("data_profile.json")
        ensure(
            [
                p[k]
                for k in ("rows", "columns", "missing", "duplicate_candidates", "duplicate_excess")
            ]
            == [150, 5, 0, 2, 1],
            "20261221-A-01-01~03 · 크기, 결측 또는 동일값 후보",
        )
        t = frame("profile_report.csv")
        ensure(
            t.column.tolist() == COLS and t.unique.tolist() == [35, 23, 43, 22, 3],
            "1교시 통계표 · 원천 필드와 고유값 수",
        )
        chart(folder / "figures/distribution.png")
        chart(folder / "figures/class_distribution.png")
        if LEVEL >= 2:
            wb = load_workbook(
                folder / "data_dictionary_auto.xlsx", read_only=True, data_only=True
            )
            try:
                ws = wb["자동 추출"]
                values = list(ws.iter_rows(min_row=2, max_col=3, values_only=True))
                ensure(
                    values == list(zip(COLS, t["dtype"], [0] * 5)),
                    "20261221-A-01-07 · 자동 추출 시트의 필드명, 자료형, 결측 수",
                )
            finally:
                wb.close()
    elif h == 2:
        p = data("schema_validation.json")
        ensure(
            (p["rows"], p["valid"], p["invalid"]) == (150, 150, 0)
            and frame("invalid_rows.csv").empty,
            "2교시 · 유효 행과 위반 행",
        )
        ensure(
            p["violations_by_rule"] == {"COM-001": 0, "VAL-001": 0, "VAL-002": 0}, "규칙별 건수"
        )
    elif h == 3:
        t = frame("missing_report.csv")
        ensure(
            t.column.tolist() == COLS and (t[["missing_count", "missing_rate"]] == 0).all().all(),
            "20261221-A-03-01 · 열별 결측 현황",
        )
        ensure(
            frame("duplicate_candidates.csv").sample_id.tolist() == [102, 143]
            and frame("rejected_rows.csv").empty,
            "20261221-A-03-02 · 실제 후보와 격리 행",
        )
        ensure(
            frame("fixtures/fixture_rejected_rows.csv").reject_reason.tolist()
            == ["COM-001;VAL-001", "VAL-002"],
            "3교시 · 시험 사본의 복수 위반 사유",
        )
        imputed = frame("fixtures/imputation_comparison.csv").set_index("method")
        ensure(
            imputed.at["mean", "observed"] == 12
            and np.isclose(imputed.at["mean", "mean"], 107.45454545454545),
            "3교시 · 시험 사본의 평균 대체",
        )
        for name in ("missing_comparison", "timeseries_missing"):
            chart(folder / f"fixtures/figures/{name}.png")
    elif h == 4:
        w = data("wine/outlier_summary.json")
        ensure(
            (w["lower"], w["upper"], w["candidates"]) == (59.5, 135.5, 4),
            "4교시 · Wine 경계와 후보 수",
        )
        ensure(
            sorted(frame("wine/outlier_candidates.csv").magnesium) == [136, 139, 151, 162],
            "4교시 · 후보 측정값",
        )
        t = frame("wine/policy_comparison.csv").set_index("policy")
        ensure(
            t.at["clip", "rows"] == 178
            and t.at["clip", "changed_values"] == 4
            and t.at["drop", "rows"] == 174,
            "4교시 · 정책별 행과 값의 변화",
        )
        ensure(
            len(frame("cleaned.csv")) == 150 and len(frame("duplicate_candidates.csv")) == 2,
            "4교시 · 정제 행과 후보",
        )
        for name in ("iqr_boxplot", "zscore", "cleaning_comparison"):
            chart(folder / f"wine/figures/{name}.png")
        if LEVEL >= 2:
            t = frame("wine/all_columns_iqr.csv")
            ensure(
                len(t) == 13
                and "target" not in t.column.tolist()
                and t.set_index("column").at["magnesium", "candidates"] == 4,
                "4교시 · 열별 IQR",
            )
    elif h == 5:
        p = data("merge_report.json")
        ensure(
            p["matched"] == 150 and p["unmatched"] == 0 and frame("merged.csv").shape == (150, 7),
            "5교시 · 결합 행·열 또는 미매칭",
        )
        check_summary(folder)
        chart(folder / "figures/class_summary.png")
        if LEVEL >= 2:
            t = frame("cities.csv")
            ensure(
                list(t) == ["id", "properties.name", "geometry.type"] and len(t) == 58,
                "20261221-A-05-05 · 지도 객체의 열과 건수",
            )
            comp = data("excel_comparison.json")
            ensure(comp["same_labels"] and comp["same_measurements"], "5교시 · Excel과 CSV 비교")
    elif h == 6:
        t = frame("features.csv")
        ensure(
            t.shape == (150, 9)
            and np.allclose(t[["petal_area_proxy", "petal_ratio"]].iloc[0], [0.28, 7]),
            "6교시 · 파생 특성의 크기와 첫 행",
        )
        chart(folder / "figures/feature_distribution.png")
        if LEVEL >= 2:
            chart(folder / "demonstration/figures/scaling_comparison.png")
    elif h == 7:
        p = data("quality_report.json")
        ensure(
            p["status"] == "review_required" and p["approved"] is False,
            "7교시 · 검토 필요와 승인 상태",
        )
        t = frame("validation_results.csv")
        ensure(
            t.status.tolist().count("not_checked") == 2
            and "failed" not in t.status.tolist()
            and t.status.tolist().count("review_required") == 1,
            "7교시 · 미검증과 수동 검토 항목",
        )
    else:
        run = latest()
        final = verify(run, require_comparison=True)
        ensure(
            final["status"] == "review_required"
            and final["processed_rows"] == 150
            and final["processed_columns"] == 9,
            "8교시 · 검토 상태와 가공 표의 크기",
        )
        check_summary(run)
        pd.testing.assert_frame_equal(
            csv(run / "processed.csv"),
            csv(ROOT / PERIODS[5] / "outputs/features.csv"),
            check_dtype=False,
            rtol=1e-9,
            atol=1e-10,
        )
        ensure(
            final["source_sha256"] == sha256(IRIS)
            and final["schema_sha256"] == sha256(ROOT / PERIODS[1] / "schema.json"),
            "8교시 · 원천 또는 스키마가 변경됐습니다.",
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", type=int, choices=range(1, 9), default=8, metavar="N")
    through = parser.parse_args().through
    count, issues = inspect_tasks(through)
    if issues:
        print("먼저 아래 위치를 완성하세요.")
        print("\n".join(issues))
        raise SystemExit(1)
    for h in range(1, through + 1):
        try:
            check_period(h)
        except (
            ValueError,
            KeyError,
            TypeError,
            OSError,
            AssertionError,
            AttributeError,
            IndexError,
        ) as exc:
            print(f"{h}교시 점검 중단 — {exc}")
            raise SystemExit(1)
        print(f"{h}교시 저장 결과 확인")
    from common.bean_flow import verify_stage
    step = 8 if through == 8 else (3 if through >= 3 else 1)
    try:
        verify_stage(step)
    except (ValueError, OSError, AssertionError, KeyError, TypeError, IndexError, NotImplementedError) as exc:
        print("Dry Bean 검사 실패 ·", str(exc)[:250])
        print("1교시 inspect, 3교시 review, 8교시 handoff를 순서대로 실행하세요.")
        raise SystemExit(1)
    print(f"Dry Bean {step}교시 결과 확인")
    print(f"과제 {count}개 위치와 {through}교시까지의 기본 산출물을 확인했습니다.")
    print("직접 작성한 Word·Excel의 해석과 근거는 문서 작성 안내에 따라 따로 확인하세요.")


if __name__ == "__main__":
    main()
