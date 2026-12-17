"""교시 분리/자유 데이터 등록 계약 검사.
제공 실데이터를 임시로 재등록하는 테스트입니다. 독립 수집 결과가 아닙니다.
"""

import importlib, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from common import support, own_data, api_core
from common.support import sample, digest, read_json, utc
from test_contracts import WEATHER, fake

pipeline = importlib.import_module("05_collection_pipeline.run_collection")
verify = importlib.import_module("05_collection_pipeline.verify_outputs").verify
weather = importlib.import_module("03_api_collection.03_weather")


class OwnData(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        # 공통 제공 원천을 테스트용 등록 입력으로만 사용합니다.
        self.samples = {
            name: sample(name) for name in ("wine", "geo", "cat", "xlsx", "xml", "html", "dicom")
        }

    def tearDown(self):
        self.tmp.cleanup()

    def register_sample(self, name, **opts):
        path, meta = self.samples[name]
        return own_data.register(
            path,
            name,
            meta["source_url"] if name != "dicom" else "https://example.invalid/tests/phantom",  # 오프라인 등록 검사 전용
            "TEST ONLY: source terms inherited from provided sample",
            utc(),
            approved=True,
            **opts,
        )

    def test_registered_formats_without_dataset_root(self):
        with (
            patch.object(own_data, "ROOT", self.root),
            patch.object(support, "DATASET", self.root / "absent"),
        ):
            expected = {
                "wine": ("row", 178),
                "geo": ("record", 58),
                "cat": ("file", 1),
                "xlsx": ("sheet", 1),
                "xml": ("file", 1),
                "dicom": ("file", 1),
            }
            for name, (unit, count) in expected.items():
                path, meta = self.register_sample(
                    name, **({"records_key": "features"} if name == "geo" else {})
                )
                result = own_data.inspect_registered(*own_data.load_own(name))
                self.assertEqual((result["count_unit"], result["count"]), (unit, count))
                self.assertEqual(path.read_bytes(), self.samples[name][0].read_bytes())
                self.assertEqual(meta["sha256"], digest(path.read_bytes()))
            self.assertEqual(
                own_data.inspect_registered(*own_data.load_own("dicom"))["inspection_scope"],
                "file_metadata",
            )

    def test_duplicate_and_tamper_rejected(self):
        with patch.object(own_data, "ROOT", self.root):
            path, meta = self.register_sample("wine")
            with self.assertRaises(FileExistsError):
                self.register_sample("wine")
            path.write_bytes(b"test tamper")
            with self.assertRaises(ValueError):
                own_data.load_own("wine")
            with self.assertRaises(ValueError):
                own_data.own_folder("../invalid")

    def test_own_pipeline_without_provided_data(self):
        with (
            patch.object(own_data, "ROOT", self.root),
            patch.object(support, "DATASET", self.root / "absent"),
            patch.object(pipeline, "OUTPUT", self.root / "pipeline"),
        ):
            self.register_sample("wine")
            self.register_sample("html")
            folder, rows = pipeline.run("offline", "own", "wine", "html")
            self.assertEqual(
                [r["status"] for r in rows], ["not_run", "not_run", "success", "success"]
            )
            self.assertEqual(rows[-1]["count"], 178)
            self.assertEqual(rows[-1]["dataset_id"], "wine")
            self.assertEqual(rows[2]["dataset_id"], "html")
            self.assertEqual(verify(folder), [])
            self.assertEqual(rows[-1]["sha256"], self.samples["wine"][1]["sha256"])
            self.assertEqual(rows[2]["sha256"], self.samples["html"][1]["sha256"])

    def test_period2_reuse_pointer(self):
        # 합성 HTTP 응답은 임시 테스트 경로에만 생성하며 실제 배포 데이터가 아닙니다.
        out = self.root / "03_api_collection" / "outputs"
        with (
            patch.object(support, "ROOT", self.root),
            patch.object(support, "OUTPUT", out),
            patch.object(api_core, "ROOT", self.root),
        ):
            row = api_core.individual(
                "weather", "live", lambda *a: fake(200, WEATHER), weather.parse
            )
            self.assertEqual(row["status"], "success")
            self.assertTrue((out / "individual/latest_weather.json").exists())
            dest = self.root / "05_collection_pipeline" / "outputs" / "test"
            reused = support.replay("weather", dest)
            self.assertEqual(
                (reused["status"], reused["mode"], reused["source_mode"]),
                ("success", "reuse", "live"),
            )
            self.assertEqual(digest((dest / reused["raw_path"]).read_bytes()), row["sha256"])
