"""기본 Iris 과제의 완료 여부와 경계 조건, 교시별 대표 실행을 함께 검사합니다."""

from pathlib import Path
from tempfile import TemporaryDirectory
import os
import shutil
import subprocess
import sys
import unittest
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from common.config import DATA, PERIODS, LEVEL, read_json
from common.context import get_context
from check_progress import inspect_tasks

for name in PERIODS:
    sys.path.insert(0, str(ROOT / name))
from profile_data import profile
from validate_schema import validate
from missing_report import missing_report
from detect_outliers import iqr_candidates, z_candidates
from aggregate import aggregate
from quality_gate import decide
from verify_outputs import verify


class TestPractice(unittest.TestCase):
    def test_00_all_tasks(self):
        count, issues = inspect_tasks()
        self.assertEqual(count, {1: 23, 2: 33, 3: 43}[LEVEL])
        self.assertFalse(issues, "아래 위치를 확인하세요.\n" + "\n".join(issues))

    def test_profile_mixed_types(self):
        df = pd.DataFrame({"item": ["a", "b", None], "qty": [2, 5, np.nan]})
        summary, stats = profile(df)
        self.assertEqual(summary["missing"], 2)
        self.assertEqual(stats.column.tolist(), ["item", "qty"])
        self.assertEqual(stats.unique.tolist(), [2, 2])

    def test_schema_order(self):
        ctx = get_context()
        with self.assertRaises(ValueError):
            validate(ctx.raw.iloc[:, ::-1], ctx.schema)

    def test_no_label(self):
        df = pd.DataFrame({"amount": [2.0, 0.0, np.nan]}, index=[4, 5, 9])
        s = {
            "required": ["amount"],
            "numeric": ["amount"],
            "numeric_positive": ["amount"],
            "allowed_target": None,
        }
        report, bad = validate(df, s)
        self.assertEqual(report["valid"], 1)
        self.assertEqual(bad.index.tolist(), [5, 9])
        self.assertEqual(report["violations_by_rule"], {"COM-001": 1, "VAL-001": 2, "VAL-002": 0})

    def test_missing_per_column(self):
        df = pd.DataFrame({"x": [1, 2, None, 4], "y": [None, None, 3, 4]})
        out = missing_report(df)
        self.assertEqual(out.missing_count.tolist(), [1, 2])
        self.assertEqual(out.missing_rate.tolist(), [25.0, 50.0])

    def test_outlier_boundaries(self):
        data = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
        lower, upper, mask = iqr_candidates(data, k=0.5)
        self.assertEqual((lower, upper), (1, 5))
        self.assertFalse(mask.any())
        z, marks = z_candidates(data, k=1)
        self.assertAlmostEqual(float(z.std(ddof=0)), 1.0)
        self.assertEqual(marks.tolist(), [True, False, False, False, True])

    def test_class_summary_contract(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            df = pd.DataFrame({"species": ["b", "a", "b"], "v": [2.0, 10.0, 8.0]})
            schema = {
                "label": "id",
                "lookup": [1],
                "analysis_column": "v",
                "lookup_field": "species",
            }
            aggregate(df, schema, path)
            t = pd.read_csv(path / "class_summary.csv")
            self.assertEqual(list(t), ["species", "count", "mean", "minimum", "maximum"])
            self.assertEqual(t.set_index("species").loc["b"].tolist(), [2, 5, 2, 8])

    def test_failure_before_review(self):
        for review in (False, True):
            self.assertEqual(
                decide([{"status": "review_required"}, {"status": "failed"}], review), "failed"
            )
        self.assertEqual(decide([{"status": "pass"}], False), "pass")

    def test_failed_run_is_not_complete(self):
        from common.config import write_json

        with TemporaryDirectory() as tmp:
            d = Path(tmp)
            write_json(
                d / "preprocessing_manifest.json",
                {"status": "failed", "approved": False, "delivery": "blocked", "files": {}},
            )
            with self.assertRaises(ValueError):
                verify(d)
            self.assertEqual(verify(d, evidence_only=True)["status"], "failed")
            (d / "processed.csv").write_text("x\n1\n", encoding="utf8")
            with self.assertRaises(ValueError):
                verify(d, evidence_only=True)

    def test_representative_flow(self):
        # 임시 폴더에 코드와 필수 양식만 복사해 기존 산출물로 통과하는 일을 막습니다.
        count, issues = inspect_tasks()
        if issues:
            self.skipTest("과제 완성 후 1~8교시를 다시 검증합니다.")
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "lab"
            for name in [*PERIODS, "common"]:
                folder = dest / name
                folder.mkdir(parents=True)
                for f in (ROOT / name).iterdir():
                    if f.is_file() and f.suffix in {".py", ".json"}:
                        shutil.copyfile(f, folder / f.name)
            for filename in [
                "project.json", "dry_bean.py", "project.drybean.json", "Dry_Bean_인계.md",
                "exercise_index.json",
                "check_progress.py",
                "check_submission.py",
            ]:
                shutil.copyfile(ROOT / filename, dest / filename)
            (dest / "reports").mkdir()
            shutil.copyfile(
                ROOT / "reports/data_dictionary.xlsx", dest / "reports/data_dictionary.xlsx"
            )
            env = {
                **os.environ,
                "DATASETS_ROOT": str(DATA),
                "SHOW_PLOTS": "0",
                "PYTHONUTF8": "1",
                "PYTHONDONTWRITEBYTECODE": "1",
            }

            def execute(args):
                r = subprocess.run(
                    [sys.executable, *args],
                    cwd=dest,
                    env=env,
                    capture_output=True,
                    encoding="utf8",
                    errors="replace",
                    timeout=150,
                )
                self.assertEqual(
                    r.returncode, 0, " ".join(args) + "\n" + r.stdout[-900:] + r.stderr[-1200:]
                )

            scripts = [
                "profile_data.py",
                "validate_schema.py",
                "missing_report.py",
                "detect_outliers.py",
                "aggregate.py",
                "make_features.py",
                "quality_check.py",
                "run_preprocessing.py",
            ]
            for period, script in enumerate(scripts, 1):
                args = [PERIODS[period - 1] + "/" + script]
                if period == 1 and LEVEL >= 2:
                    args.append("--auto-dictionary")
                if period == 8:
                    args.append("--compare-previous")
                execute(args)
            env["DAY18_LEVEL"] = ""
            for step in ("inspect", "review", "handoff", "verify"):
                execute(["dry_bean.py", step])
            execute(["check_submission.py"])


if __name__ == "__main__":
    unittest.main()
