"""1교시 결과와 경계 조건을 점검합니다. 사용자 출력은 덮어쓰지 않습니다."""

import importlib
import json
import tempfile
import unittest
from pathlib import Path

app = importlib.import_module("01_statistics.01_statistics")


class Step1(unittest.TestCase):
    def test_20261218_A_01_01_center(self):
        # 짝수 개의 값과 비대칭 표본으로 평균과 중앙값을 구분합니다.
        r = app.summarize([0, 2, 4, 10], 4)
        self.assertEqual(r["n"], 4)
        self.assertEqual(r["mean_ms"], 4)
        self.assertEqual(r["median_ms"], 3)
        self.assertAlmostEqual(r["stdev_ms"], 4.320493798938574, msg="표본 표준편차를 확인하세요.")

    def test_20261218_A_01_01_strict(self):
        r = app.summarize([100, 210, 210, 230], 210)
        self.assertEqual(r["limit_ms"], 210)
        self.assertEqual(r["slow_count"], 1, "기준과 같은 값은 포함하지 않습니다.")
        self.assertAlmostEqual(r["slow_pct"], 25)
        self.assertEqual(app.summarize([100, 200], 200)["slow_count"], 0)
        self.assertEqual(app.summarize([100, 200], 0)["slow_pct"], 100)

    def test_20261218_A_01_02_scenarios(self):
        data = [1, 2, 3, 6]
        out = app.scenarios(data, 5, 4, 2)
        self.assertEqual(data, [1, 2, 3, 6], "원래 목록이 바뀌었습니다.")
        self.assertEqual(out["baseline"]["mean_ms"], 3)
        self.assertEqual(out["changed_value"]["mean_ms"], 2.5)
        self.assertEqual(out["changed_value"]["slow_count"], 0)
        self.assertEqual(out["changed_value"]["limit_ms"], 5)
        self.assertEqual(out["changed_limit"]["slow_count"], 2)
        self.assertEqual(out["changed_limit"]["mean_ms"], 3)

    def test_20261218_A_01_02_lecture(self):
        result = app.analyze()
        a, b, c = (result[k] for k in ("baseline", "changed_value", "changed_limit"))
        self.assertAlmostEqual(a["stdev_ms"], 233.65454081708845)
        self.assertAlmostEqual(a["mean_ms"], 277.77777777777777)
        self.assertEqual(a["median_ms"], 200)
        self.assertAlmostEqual(b["stdev_ms"], 15.811388300841896)
        self.assertEqual(b["median_ms"], a["median_ms"])
        self.assertEqual(c["mean_ms"], a["mean_ms"])
        self.assertAlmostEqual(c["slow_pct"], 22.22222222222222)

    def test_20261218_A_01_02_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "outputs" / "statistics.json"
            app.main(p)
            saved = json.loads(p.read_text(encoding="utf-8"))
            self.assertEqual(saved, app.analyze())
            self.assertEqual(saved["baseline"]["n"], 9)
            self.assertEqual(saved["baseline"]["slow_count"], 1)

    def test_20261218_A_01_01_missing(self):
        data = [None, 0, 7, None, 8]
        a, b = app.split_missing(data)
        self.assertEqual(a, [0, 7, 8], "실제 측정한 0은 유효합니다.")
        self.assertEqual(b, [0, 0, 7, 0, 8])
        self.assertEqual(data, [None, 0, 7, None, 8])
        m = app.analyze()["missing"]
        self.assertEqual((m["total"], m["valid"], m["missing_count"]), (10, 9, 1))
        self.assertAlmostEqual(m["excluded_mean_ms"], 277.77777777777777)
        self.assertEqual(m["zero_filled_mean_ms"], 250)
        self.assertEqual(m["excluded_median_ms"], 200)
        self.assertEqual(m["zero_filled_median_ms"], 200)

    def test_20261218_A_01_03_binomial(self):
        self.assertAlmostEqual(app.upper_tail(2, 0.5, 1), 0.75)
        self.assertAlmostEqual(app.upper_tail(5, 0.2, 0), 1)
        self.assertAlmostEqual(app.upper_tail(5, 0.2, 5), 0.00032)
        p = app.analyze()["binomial"]["upper_tail"]
        self.assertAlmostEqual(p["1"], 0.3697505902753905)
        self.assertAlmostEqual(p["2"], 0.0712113961953125)
        self.assertAlmostEqual(p["3"], 0.008361039546874999)
