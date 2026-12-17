"""API 계약 테스트 전용 Mock. 이 테스트의 수치/응답은 실제 수집 데이터가 아닙니다."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import importlib, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import requests
from common import api_core
from common.api_core import collect_api
from common.support import digest, read_json, write_json
from common.config import SPECS

run_collection = importlib.import_module("05_collection_pipeline.run_collection")
run = run_collection.run
verify = importlib.import_module("05_collection_pipeline.verify_outputs").verify

weather = importlib.import_module("03_api_collection.03_weather")
usgs = importlib.import_module("03_api_collection.03_api_collection")


def fake(status, payload=None, media="application/json"):
    # 합성 응답은 메모리 내부 테스트에만 사용. 실제 API 응답으로 저장/배포하지 않음.
    r = requests.Response()
    r.status_code = status
    r.url = "https://example.invalid/test-fixture"
    r.headers["Content-Type"] = media
    r._content = b"" if status == 204 else json.dumps(payload).encode()
    return r


WEATHER = {
    "timezone": "Asia/Seoul",
    "hourly_units": {"temperature_2m": "°C", "precipitation": "mm"},
    "hourly": {"time": ["fixture-time"], "temperature_2m": [1.0], "precipitation": [0.0]},
}
EVENT = {
    "features": [
        {
            "id": "fixture-only",
            "properties": {"mag": 4.1, "place": "fixture-only", "time": 0},
            "geometry": {"coordinates": [0, 0, 0]},
        }
    ]
}


class Contracts(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.p = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_weather_valid_bytes(self):
        r = fake(200, WEATHER)
        row = collect_api("weather", self.p, "live", lambda *a: r, weather.parse, preview=True)
        self.assertEqual((row["status"], row["count"]), ("success", 1))
        self.assertEqual((self.p / row["raw_path"]).read_bytes(), r.content)
        self.assertEqual(row["sha256"], digest(r.content))
        self.assertTrue((self.p / row["preview_path"]).is_file())

    def test_usgs_valid(self):
        row = collect_api("usgs", self.p, "live", lambda *a: fake(200, EVENT), usgs.parse)
        self.assertEqual((row["status"], row["count"]), ("success", 1))

    def test_204(self):
        row = collect_api("usgs", self.p, "live", lambda *a: fake(204), usgs.parse)
        self.assertEqual((row["status"], row["count"]), ("empty", 0))
        self.assertNotIn("raw_path", row)

    def test_empty_list(self):
        row = collect_api(
            "usgs", self.p, "live", lambda *a: fake(200, {"features": []}), usgs.parse
        )
        self.assertEqual((row["status"], row["count"]), ("empty", 0))
        self.assertIn("raw_path", row)

    def test_bad_schema_preserved(self):
        row = collect_api("weather", self.p, "live", lambda *a: fake(200, {}), weather.parse)
        self.assertEqual(row["status"], "failed")
        self.assertIsNone(row["count"])
        self.assertTrue((self.p / row["raw_path"]).is_file())

    def test_mismatched_lengths(self):
        invalid = json.loads(json.dumps(WEATHER))
        invalid["hourly"]["precipitation"] = []
        row = collect_api("weather", self.p, "live", lambda *a: fake(200, invalid), weather.parse)
        self.assertEqual(row["status"], "failed")

    def test_429(self):
        row = collect_api("usgs", self.p, "live", lambda *a: fake(429, {}), usgs.parse)
        self.assertEqual(row["status"], "failed")
        self.assertEqual(row["http_status"], 429)
        self.assertIsNone(row["count"])

    def test_timeout(self):
        def fail(*a):
            raise requests.Timeout("fixture")

        row = collect_api("usgs", self.p, "live", fail, usgs.parse)
        self.assertEqual(row["error_type"], "Timeout")
        self.assertIsNone(row["count"])

    def test_not_json(self):
        row = collect_api(
            "usgs", self.p, "live", lambda *a: fake(200, {}, "text/html"), usgs.parse
        )
        self.assertEqual(row["status"], "failed")
        self.assertIn("raw_path", row)

    def test_offline_no_fetch(self):
        def fail(*a):
            raise AssertionError("network should not be called")

        row = collect_api("weather", self.p, "offline", fail, weather.parse)
        self.assertEqual(row["status"], "not_run")

    def test_snapshot_check(self):
        # Test-only fixture is created in a temporary dir, never included in the real data package.
        root = self.p / "dataset"
        folder = root / "02_semi_structured/api_snapshots/weather/test"
        folder.mkdir(parents=True)
        body = fake(200, WEATHER).content
        (folder / "weather_raw.json").write_bytes(body)
        meta = {
            "status": "success",
            "source_url": SPECS["weather"]["url"],
            "params": SPECS["weather"]["params"],
            "acquired_at": "2020-01-01T00:00:00+00:00",
            "source_mode": "live",
            "raw_file": "weather_raw.json",
            "sha256": digest(body),
            "http_status": 200,
            "content_type": "application/json",
        }
        write_json(folder / "snapshot.json", meta)
        write_json(folder.parent / "latest.json", {"folder": "test"})
        with patch.object(api_core, "DATASET", root):
            row = collect_api("weather", self.p / "ok", "snapshot", lambda *a: None, weather.parse)
            self.assertEqual(row["status"], "success")
            self.assertEqual(row["source_acquired_at"], meta["acquired_at"])
            (folder / "weather_raw.json").write_bytes(b"changed")
            bad = collect_api(
                "weather", self.p / "bad", "snapshot", lambda *a: None, weather.parse
            )
            self.assertEqual(bad["status"], "failed")

    def test_pipeline_real_offline_and_rerun(self):
        # 실데이터: 기존 제공 Iris 및 nginx HTML. 테스트 경로만 임시 폴더로 변경.
        from common import support

        with patch.object(run_collection, "OUTPUT", self.p), patch.object(support, "ROOT", self.p):
            # run_folder의 base가 전달되므로 실제 저장은 임시 경로로 격리.
            first, rows = run("offline")
            second, _ = run("offline")
        self.assertNotEqual(first, second)
        self.assertEqual([r["status"] for r in rows], ["not_run", "not_run", "success", "success"])
        self.assertEqual(rows[-1]["count"], 150)
        self.assertEqual(verify(first), [])
        self.assertEqual(read_json(first / "run_summary.json")["status"], "partial")
        (first / "raw/iris.csv").write_bytes(b"tampered")
        self.assertTrue(verify(first))


if __name__ == "__main__":
    unittest.main()
