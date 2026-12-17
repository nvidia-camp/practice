"""실습 동작 검사. 제공 원천은 읽기만 하고 결과와 모의 응답은 임시 폴더에 둡니다."""

import csv
import importlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch, Mock
import requests
from common import support
from common.config import TIMEOUT, SPECS
from common.progress import select, pending

module = importlib.import_module
# 전체 검사와 unittest 탐색에서 같은 1교시 검사를 재사용합니다.
from common import progress

if progress.include_statistics:
    Step1 = module("01_statistics.test_statistics").Step1


def response(payload, code=200):
    r = requests.Response()
    r.status_code = code
    r.headers["Content-Type"] = "application/json"
    r._content = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
    return r


def simulated():
    return [
        response(
            dict(
                timezone="Asia/Seoul",
                hourly_units=dict(temperature_2m="°C", precipitation="mm"),
                hourly=dict(
                    time=["09:00", "10:00"], temperature_2m=[3.5, 0], precipitation=[0, 1]
                ),
            )
        ),
        response(
            {
                "features": [
                    {
                        "id": "fixture",
                        "properties": {"mag": 4.2, "place": "test", "time": 0},
                        "geometry": {"coordinates": [14, 22, 7]},
                    }
                ]
            }
        ),
    ]


class Required(unittest.TestCase):
    def test_required_sections(self):
        """미작성 필수 번호가 있으면 전체 통과로 판정하지 않습니다."""
        errors = pending(select())
        self.assertFalse(errors, "\n" + "\n".join(errors))


class Step2(unittest.TestCase):
    def test_dry_bean_original_and_counts(self):
        """2교시 제공 코드도 원천 보존과 중복 계산을 함께 검사합니다."""
        app = module("common.dry_bean")
        with tempfile.TemporaryDirectory() as tmp, patch.object(app, "ROOT", Path(tmp)):
            r = app.inspect_dry_bean()
            self.assertEqual((r["rows"], len(r["columns"]), r["feature_count"]), (13611, 17, 16))
            self.assertEqual((r["label"], len(r["class_counts"]), r["missing_cells"]), ("Class", 7, 0))
            self.assertEqual(r["class_counts"]["HOROZ"], 1928)
            self.assertEqual((r["duplicate_candidates"], r["duplicate_excess"]), (136, 68))
            local = Path(tmp) / "data/raw/files/Dry_Bean_Dataset.xlsx"
            self.assertEqual(support.digest(local.read_bytes()), r["sha256"])
            local.write_bytes(b"modified")
            with self.assertRaises(ValueError):
                app.inspect_dry_bean()

    def test_20261218_A_02_01_csv(self):
        import pandas as pd

        app = module("02_data_exploration.02_data_source")
        table = app.read_iris(support.sample("iris")[0])
        self.assertIsInstance(table, pd.DataFrame)
        self.assertEqual(
            table.shape, (150, 5), "첫 줄은 메타데이터입니다. 첫 관측값도 남겨야 합니다."
        )
        self.assertEqual(list(table.columns), app.COLS)
        self.assertAlmostEqual(float(table.iloc[0, 0]), 5.1)
        self.assertEqual(int(table.duplicated().sum()), 1)

    def test_20261218_A_02_02_features(self):
        app = module("02_data_exploration.02_data_source")
        data = app.read_geo(support.sample("geo")[0])
        self.assertIsInstance(data, list, "최상위 객체에서 features 목록을 꺼내 반환하세요.")
        self.assertEqual(len(data), 58)
        self.assertEqual(data[0]["geometry"]["type"], "Point")
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "empty.json"
            p.write_text('{"features":[]}', encoding="utf8")
            self.assertEqual(app.read_geo(p), [])

    def test_20261218_A_02_03_rgb(self):
        from PIL import Image

        app = module("02_data_exploration.02_data_source")
        d = app.inspect_image(support.sample("cat")[0])
        self.assertEqual([d["width"], d["height"], d["channels"]], [451, 300, 3])
        self.assertEqual(d["center_rgb"], [190, 150, 124])
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "grid.png"
            im = Image.new("RGB", (4, 7))
            im.putpixel((2, 3), (3, 5, 7))
            im.save(p)
            self.assertEqual(app.inspect_image(p)["center_rgb"], [3, 5, 7])


class Step3(unittest.TestCase):
    def test_20261218_A_03_04_20261218_A_03_02_request(self):
        for index, (name, leaf) in enumerate(
            [("weather", "03_weather"), ("usgs", "03_api_collection")]
        ):
            with self.subTest(source=name):
                app = module("03_api_collection." + leaf)
                spec = SPECS[name]
                params = dict(spec["params"])
                headers = {"X-Test": "fixture"}
                r = simulated()[index]
                with patch("requests.get", return_value=r) as get:
                    out = app.fetch(spec["url"], params, headers)
                self.assertIs(out, r, "응답 객체를 그대로 반환하세요.")
                self.assertEqual(get.call_count, 1)
                args, kw = get.call_args
                self.assertEqual(args[0] if args else kw["url"], spec["url"])
                self.assertEqual(args[1] if len(args) > 1 else kw["params"], spec["params"])
                self.assertEqual(kw["headers"], {"X-Test": "fixture"})
                self.assertEqual(kw["timeout"], TIMEOUT)
                self.assertIs(kw["allow_redirects"], False)

    def test_20261218_A_03_05_arrays(self):
        app = module("03_api_collection.03_weather")
        data = simulated()[0].json()
        cols, rows = app.parse(data)
        self.assertEqual(list(cols), ["time_local", "temperature_c", "precipitation_mm"])
        self.assertEqual([list(r) for r in rows], [["09:00", 3.5, 0], ["10:00", 0, 1]])
        data["hourly"]["time"].pop()
        with self.assertRaises(ValueError):
            app.parse(data)

    def test_20261218_A_03_03_events(self):
        app = module("03_api_collection.03_api_collection")
        _, rows = app.parse(simulated()[1].json())
        self.assertEqual(list(rows[0])[-3:], [14, 22, 7])
        self.assertEqual(app.parse({"features": []})[1], [])
        with self.assertRaises((KeyError, ValueError)):
            app.parse({})

    def test_20261218_A_03_01_boundaries(self):
        for src in ("03_weather", "03_api_collection"):
            app = module("03_api_collection." + src)
            for code in (200, 204, 401, 429, 500, 502, 503, 504):
                with (
                    self.subTest(status=code, source=src),
                    patch("time.sleep") as sleep,
                    patch(
                        "requests.get", side_effect=[response({}, code), response({}, code)]
                    ) as get,
                ):
                    out = app.fetch("https://example.invalid", {}, {})
                    repeat = code in (429, 502, 503, 504)
                    self.assertEqual(out.status_code, code)
                    self.assertEqual(get.call_count, 2 if repeat else 1)
                    self.assertEqual(sleep.call_count, int(repeat))
        from common.utils.http_policy import request_with_retry

        delay = response({}, 429)
        delay.headers["Retry-After"] = "9"
        get = Mock(return_value=delay)
        sleep = Mock()
        request_with_retry("https://example.invalid", {}, {}, get=get, sleep=sleep)
        sleep.assert_not_called()
        self.assertEqual(get.call_count, 1)


class Step4(unittest.TestCase):
    def test_20261218_A_04_01_20261218_A_04_02_html(self):
        app = module("04_web_collection.04_web_scraping")
        url = "https://example.invalid/docs/"
        body = "<h1>First</h1><h1>Second</h1><a>ignore</a>" + "".join(
            f'<a href="{i}"> L <b>{i}</b> </a>' for i in range(7)
        )
        result = app.extract(body.encode(), url)
        self.assertEqual(result["heading"], "First")
        self.assertEqual([r["href"] for r in result["links"]], list("01234"))
        self.assertEqual(result["links"][0]["text"], "L 0")
        empty = app.extract(b"<p>none</p>", url)
        self.assertIsNone(empty["heading"])
        self.assertEqual(empty["links"], [])

    def test_20261218_A_04_03_details(self):
        app = module("04_web_collection.04_web_scraping")
        root = "https://example.invalid/path/"
        res = app.extract(
            b'<title> T </title><a href="../x">ok</a><p>1</p><p>2</p><p>3</p><p>4</p>', root
        )
        self.assertEqual(res["links"][0]["href"], "../x")
        self.assertEqual(res["links"][0]["absolute_url"], "https://example.invalid/x")
        self.assertEqual(res["title"], "T")
        self.assertEqual(res["paragraphs"], ["1", "2", "3"])
        self.assertIsNone(app.extract(b"<p>hello</p>", root)["title"])


class Step5(unittest.TestCase):
    def test_20261218_A_05_01_new_collection(self):
        app = module("05_collection_pipeline.collector")
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("requests.get", side_effect=simulated()) as get,
        ):
            dest = Path(tmp)
            for key, n in (("weather", 2), ("usgs", 1)):
                row = app.collect_api(key, dest, "live")
                self.assertEqual(row["source"], key)
                self.assertEqual((row["status"], row["count"]), ("success", n))
                self.assertEqual("preview_path" in row, True)
                self.assertTrue((dest / row["raw_path"]).is_file())
            self.assertEqual(get.call_count, 2)

    def test_20261218_A_05_02_20261218_A_05_03_manifest(self):
        app = module("05_collection_pipeline.run_collection")
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(app, "OUTPUT", Path(tmp)),
            patch.object(support, "ROOT", Path(tmp)),
            patch("requests.get") as get,
        ):
            folder, rows = app.run("offline")
            saved = support.read_json(folder / "collection_manifest.json")
            self.assertEqual(rows, saved)
            self.assertEqual([row["source"] for row in saved], ["weather", "usgs", "web", "iris"])
            self.assertEqual([row["count"] for row in saved], [None, None, 1, 150])
            self.assertEqual(
                [row["status"] for row in saved], ["not_run", "not_run", "success", "success"]
            )
            get.assert_not_called()

    def test_20261218_A_05_04_matching_and_changed(self):
        from common.utils.validation import validate_manifest

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder / "test.txt"
            path.write_bytes(b"ABC")
            row = dict(
                source="example",
                status="success",
                count=1,
                raw_path=path.name,
                sha256=support.digest(b"ABC"),
            )
            self.assertIs(validate_manifest(folder, [row])[0]["integrity_ok"], True)
            path.write_bytes(b"ABX")
            self.assertIs(validate_manifest(folder, [row])[0]["integrity_ok"], False)
            self.assertIs(
                validate_manifest(folder, [dict(row, sha256=None)])[0]["integrity_ok"], False
            )
            self.assertIs(
                validate_manifest(folder, [dict(row, raw_path="missing")])[0]["integrity_ok"],
                False,
            )


class Extra2(unittest.TestCase):
    def test_20261218_A_02_04_20261218_A_02_05_catalog(self):
        if pending(select(2, "extra")):
            self.skipTest("2교시 선택 과제 미완성")
        app = module("02_data_exploration.inspect_extra")
        with tempfile.TemporaryDirectory() as tmp, patch.object(app, "OUTPUT", Path(tmp)):
            dest = app.inspect_extra()
            results = support.read_json(dest / "extra_inspection.json")
            self.assertTrue(results["excel_sheets"])
            self.assertTrue(results["xml_root"])
            self.assertEqual(results["signal_shape"][-1], 4)
            with (dest / "catalog_evidence.csv").open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            items = support.sample_catalog()
            self.assertEqual(len(rows), len(items))
            for info, sample in zip(rows, items, strict=True):
                p, _ = support.sample(sample["dataset_id"])
                for k in ("dataset_id", "source_url", "format", "status", "sha256"):
                    self.assertEqual(info[k], sample[k], k)
                self.assertEqual(int(info["bytes"]), p.stat().st_size)


class Extra3(unittest.TestCase):
    def test_20261218_A_03_06_city(self):
        if pending([t for t in select(3, "extra") if t["file"].endswith("/03_geocoding.py")]):
            self.skipTest("도시 검색 선택 과제 미완성")
        app = module("03_api_collection.03_geocoding")
        cols, rows = app.parse(
            {"results": [dict(name="X", latitude=0, longitude=10, country="YY"), dict(name="Y")]}
        )
        self.assertEqual(cols, ["name", "latitude", "longitude", "country"])
        self.assertEqual([list(r) for r in rows], [["X", 0, 10, "YY"], ["Y", None, None, None]])
        self.assertEqual(app.parse({})[1], [])
        with self.assertRaises(ValueError):
            app.parse({"results": {}})

    def test_20261218_A_03_07_20261218_A_03_08_boundary(self):
        if pending([t for t in select(3, "extra") if t["file"].endswith("/03_pagination.py")]):
            self.skipTest("페이지 선택 과제 미완성")
        app = module("03_api_collection.03_pagination")
        orig = {"$order": "id", "$offset": 0}
        self.assertEqual(app.page_params(orig, 2, 7), {"$limit": 7, "$offset": 14, "$order": "id"})
        self.assertEqual(orig, {"$order": "id", "$offset": 0})
        pages = [
            response([{"unique_key": str(i)} for i in range(10)]),
            response([{"unique_key": "9"}, {"unique_key": "10"}]),
        ]
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(app, "ROOT", Path(tmp)),
            patch.object(sys, "argv", ["test", "--mode", "live"]),
            patch("requests.get", side_effect=pages) as get,
            patch("time.sleep"),
        ):
            self.assertEqual(app.main(), 0)
            self.assertEqual([c.kwargs["params"]["$offset"] for c in get.call_args_list], [0, 10])
            p = next(Path(tmp).rglob("nyc311_preview.csv"))
            with p.open(encoding="utf-8-sig", newline="") as f:
                self.assertEqual(
                    [r["unique_key"] for r in csv.DictReader(f)], [str(i) for i in range(11)]
                )
            self.assertEqual(
                [r["count"] for r in support.read_json(p.parent / "pages_manifest.json")], [10, 2]
            )


class Extra4(unittest.TestCase):
    def test_20261218_A_04_05_candidates(self):
        if pending([t for t in select(4, "extra") if t["id"] == "20261218-A-04-05"]):
            self.skipTest("링크 후보 선택 과제 미완성")
        app = module("04_web_collection.fetch_allowed_html")
        body = b'<a href="test/?q=1#x">1</a><a href="test/#top">2</a><a href="/x/">3</a><a href="https://example.invalid/">4</a><a href="#t">5</a>'
        self.assertEqual(app.allowed_candidates(body, app.SEED), [app.SEED + "test/"])

    def test_20261218_A_04_04_download(self):
        if pending([t for t in select(4, "extra") if t["id"] == "20261218-A-04-04"]):
            self.skipTest("파일 요청 선택 과제 미완성")
        app = module("04_web_collection.download_file")
        raw = io.BytesIO()
        with zipfile.ZipFile(raw, "w") as z:
            z.writestr("test.txt", b"test-only")
        for b, rc in ((raw.getvalue(), 0), (b"invalid", 1)):
            with (
                tempfile.TemporaryDirectory() as tmp,
                patch.object(app, "ROOT", Path(tmp)),
                patch.object(sys, "argv", ["test", "--approved"]),
                patch("requests.get", return_value=response(b)) as get,
            ):
                self.assertEqual(app.main(), rc)
                self.assertEqual(get.call_args.kwargs.get("timeout"), (5, 20))
                self.assertIs(get.call_args.kwargs.get("allow_redirects", True), True)
                self.assertEqual(get.call_count, 1)
                meta = next(Path(tmp).rglob("download_manifest.json"))
                rec = support.read_json(meta)
                if not rc:
                    self.assertEqual((meta.parent / rec["raw_path"]).read_bytes(), b)
                    self.assertEqual(rec["sha256"], support.digest(b))
                else:
                    self.assertEqual(rec["status"], "failed")
