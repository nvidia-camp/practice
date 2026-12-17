"""실제 제공 원천 + 테스트용 오류 주입. unittest 표준 라이브러리."""

import sys
import unittest
import tempfile
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from common.config import PERIODS, IRIS, WINE, MEAS, COLS, sha256, read_json, write_json, save_csv
from common.context import get_context, check_schema, record_stage
from common.loaders import load_iris, load_wine, load_excel, load_geo, load_table

for name in PERIODS:
    sys.path.insert(0, str(ROOT / name))
import numpy as np
import pandas as pd
from profile_data import profile
from validate_schema import validate
from quarantine import clean_rows
from detect_duplicates import duplicates
from detect_outliers import iqr_candidates, z_candidates
from merge_labels import merge_labels
from make_features import make_features
from quality_check import assess
from quality_gate import decide
from weather_to_table import convert
from run_preprocessing import run
from verify_outputs import verify


class TestProcessing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from check_progress import inspect_tasks

        _, issues = inspect_tasks()
        if issues:
            raise AssertionError("미완성 과제를 확인하세요.\n" + "\n".join(issues))

    def setUp(self):
        self.ctx = get_context()
        self.raw = self.ctx.raw
        self.s = self.ctx.schema

    def test_actual_iris_profile(self):
        r, _ = profile(self.raw)
        self.assertEqual(
            (
                r["rows"],
                r["columns"],
                r["missing"],
                r["duplicate_candidates"],
                r["duplicate_excess"],
            ),
            (150, 5, 0, 2, 1),
        )

    def test_iris_xlsx_same_observations(self):
        # 배포 Excel의 열 이름은 실제 저장 이름을 그대로 검사합니다.
        excel = load_excel()
        self.assertEqual(excel.shape, (150, 5))
        np.testing.assert_allclose(
            excel[MEAS].to_numpy(dtype=float), self.raw[MEAS].to_numpy(dtype=float)
        )
        self.assertEqual(
            excel.species.tolist(),
            self.raw.target.map({0: "setosa", 1: "versicolor", 2: "virginica"}).tolist(),
        )

    def test_schema_valid(self):
        result, invalid = validate(self.raw, self.s)
        self.assertEqual(result["valid"], 150)
        self.assertTrue(invalid.empty)

    def test_missing_column(self):
        with self.assertRaises(ValueError):
            validate(self.raw.drop(columns="target"), self.s)

    def test_fixture_quarantine(self):
        raw = self.raw.astype(object).copy()
        raw.loc[0, MEAS[0]] = "bad"
        raw.loc[1, "target"] = 9
        clean, rejected = clean_rows(raw, self.s)
        self.assertEqual((len(clean), len(rejected)), (148, 2))
        self.assertEqual(rejected.sample_id.tolist(), [1, 2])
        self.assertIn("VAL-002", rejected.reject_reason.iloc[1])

    def test_nonfinite_zero(self):
        raw = self.raw.copy()
        raw.loc[0, MEAS[0]] = np.inf
        raw.loc[1, MEAS[1]] = 0
        clean, rejected = clean_rows(raw, self.s)
        self.assertEqual(len(rejected), 2)

    def test_duplicate_candidates(self):
        c, r = clean_rows(self.raw, self.s)
        d = duplicates(c, COLS)
        self.assertEqual(len(c), 150)
        self.assertEqual(d.sample_id.tolist(), [102, 143])

    def test_iqr(self):
        x = load_wine().magnesium
        lo, hi, mask = iqr_candidates(x)
        self.assertEqual((lo, hi), (59.5, 135.5))
        self.assertEqual(sorted(x[mask].tolist()), [136.0, 139.0, 151.0, 162.0])

    def test_zscore_constant(self):
        with self.assertRaises(ValueError):
            z_candidates(pd.Series([5.0, 5.0]))

    def test_mapping(self):
        c, _ = clean_rows(self.raw, self.s)
        m, r = merge_labels(c, self.s)
        self.assertEqual(m.shape, (150, 7))
        self.assertEqual(r["unmatched"], 0)

    def test_duplicate_lookup(self):
        from copy import deepcopy

        s = deepcopy(self.s)
        s["lookup"].append(s["lookup"][0])
        c, _ = clean_rows(self.raw, s)
        with self.assertRaises(pd.errors.MergeError):
            merge_labels(c, s)

    def test_feature(self):
        c, _ = clean_rows(self.raw, self.s)
        m, _ = merge_labels(c, self.s)
        p = make_features(m, self.s)
        self.assertEqual(p.shape, (150, 9))
        self.assertAlmostEqual(p.petal_area_proxy.iloc[0], 0.28)
        self.assertAlmostEqual(p.petal_ratio.iloc[0], 7.0)

    def test_zero_denominator(self):
        c, _ = clean_rows(self.raw, self.s)
        m, _ = merge_labels(c, self.s)
        m.loc[0, "petal_width_cm"] = 0
        with self.assertRaises(ValueError):
            make_features(m, self.s)

    def test_gate(self):
        c, r = clean_rows(self.raw, self.s)
        d = duplicates(c, COLS)
        m, _ = merge_labels(c, self.s)
        p = make_features(m, self.s)
        q = assess(self.ctx, c, r, d, p)
        self.assertEqual(q["status"], "review_required")
        self.assertFalse(q["approved"])
        p.loc[0, "petal_ratio"] = 999
        self.assertEqual(assess(self.ctx, c, r, d, p)["status"], "failed")

    def test_gate_failed_priority(self):
        self.assertEqual(decide([{"status": "failed"}], True), "failed")
        self.assertEqual(decide([{"status": "not_checked"}], False), "review_required")

    def test_empty(self):
        with self.assertRaises(ValueError):
            validate(self.raw.iloc[:0], self.s)

    def test_geodata(self):
        self.assertEqual(len(load_geo()["features"]), 58)

    def test_bad_iris_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.csv"
            p.write_text("wrong,4,a,b,c\n1,2,3,4,0\n")
            with self.assertRaises(ValueError):
                load_iris(p)

    def test_raw_hash(self):
        self.assertEqual(sha256(IRIS), self.ctx.source_hash)

    def test_weather_array_error(self):
        # 테스트 전용 가상 JSON; 실제 응답 또는 배포 데이터가 아닙니다.
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "fixture.json"
            write_json(
                p,
                {
                    "hourly": {
                        "time": ["2000-01-01T00:00"],
                        "temperature_2m": [],
                        "precipitation": [0],
                    }
                },
            )
            with self.assertRaises(ValueError):
                convert(p)

    def test_generic_csv_string_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "fixture.csv"
            p.write_text("code,value\n001,5\nNA,6\n")
            d = load_table(p, "csv")
            self.assertEqual(d.code.tolist(), ["001", "NA"])

    def test_schema_reject_leakage(self):
        from copy import deepcopy

        s = deepcopy(self.s)
        s["features"][0]["left"] = "target"
        with self.assertRaises(ValueError):
            check_schema(s)


if __name__ == "__main__":
    unittest.main()
