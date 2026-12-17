"""응용/심화: 추가 API와 Pagination 계약 테스트. Mock은 교육 데이터가 아닙니다."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import importlib, unittest
from common.config import SPECS
from common.progress import select, pending, only_core

if only_core or pending(select(3, "extra")):
    raise unittest.SkipTest("3교시 선택 실습이 끝나면 추가 계약을 검사합니다.")
soda = importlib.import_module("03_api_collection.03_pagination")
geo = importlib.import_module("03_api_collection.03_geocoding")


class Extra(unittest.TestCase):
    def test_offset(self):
        original = SPECS["soda"]["params"]
        self.assertEqual(soda.page_params(original, 1, 10)["$offset"], 10)
        self.assertEqual(original["$offset"], 0)

    def test_geo(self):
        cols, rows = geo.parse(
            {"results": [{"name": "fixture", "latitude": 0, "longitude": 0, "country": "fixture"}]}
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(cols[1], "latitude")

    def test_empty_geo(self):
        self.assertEqual(geo.parse({})[1], [])

    def test_soda_schema(self):
        self.assertRaises(ValueError, soda.parse, {})
