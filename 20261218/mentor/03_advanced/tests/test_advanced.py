"""심화 재시도·무결성 단위 테스트. 네트워크 호출 없이 검증."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import unittest, tempfile
from pathlib import Path
from unittest.mock import Mock
import requests
from common.utils.http_policy import request_with_retry
from common.utils.validation import validate_manifest
from common.support import digest


class Advanced(unittest.TestCase):
    def test_retry_limit(self):
        a = requests.Response()
        a.status_code = 429
        a.headers["Retry-After"] = "1"
        b = requests.Response()
        b.status_code = 200
        get = Mock(side_effect=[a, b])
        sleep = Mock()
        r = request_with_retry("https://example.invalid", {}, {}, get=get, sleep=sleep)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(get.call_count, 2)
        sleep.assert_called_once_with(1)

    def test_no_retry_401(self):
        a = requests.Response()
        a.status_code = 401
        get = Mock(return_value=a)
        sleep = Mock()
        request_with_retry("https://example.invalid", {}, {}, get=get, sleep=sleep)
        self.assertEqual(get.call_count, 1)
        sleep.assert_not_called()

    def test_large_retry_after(self):
        a = requests.Response()
        a.status_code = 429
        a.headers["Retry-After"] = "100"
        get = Mock(return_value=a)
        sleep = Mock()
        request_with_retry("https://example.invalid", {}, {}, get=get, sleep=sleep)
        self.assertEqual(get.call_count, 1)

    def test_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "sample").write_bytes(b"fixture")
            r = {
                "source": "test",
                "status": "success",
                "raw_path": "sample",
                "sha256": digest(b"fixture"),
                "count": 1,
            }
            self.assertTrue(validate_manifest(p, [r])[0]["integrity_ok"])
            (p / "sample").write_bytes(b"altered")
            self.assertFalse(validate_manifest(p, [r])[0]["integrity_ok"])
