"""실습 03 선택 · 도시명으로 좌표 조회. 업체 검색과 다릅니다."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import requests
from common.config import TIMEOUT
from common.support import mode_parser
from common.api_core import individual

NAME = "geo"


def fetch(url, params, headers):
    return requests.get(
        url, params=params, headers=headers, timeout=TIMEOUT, allow_redirects=False
    )


def parse(data):
    result = data.get("results", [])
    if not isinstance(result, list):
        raise ValueError("results must be list")
    rows = [
        [r.get("name"), r.get("latitude"), r.get("longitude"), r.get("country")] for r in result
    ]
    return ["name", "latitude", "longitude", "country"], rows


def main():
    args = mode_parser(__doc__).parse_args()
    row = individual(NAME, args.mode, fetch, parse, preview=True)
    return int(row["status"] == "failed")


if __name__ == "__main__":
    raise SystemExit(main())
