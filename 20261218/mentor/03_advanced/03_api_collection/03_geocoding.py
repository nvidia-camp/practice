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
    # 해설 20261218-A-03-06 · 도시 검색 결과를 네 열로 정리하기 [선택]
    # 1. 도시가 검색되지 않으면 results가 없을 수 있습니다. get의 기본값으로 빈 목록을 쓰되 키가 있는데 형식이 다르면 중단합니다.
    # 2. 한 도시의 속성 중 하나가 빠져도 나머지 열의 위치는 고정합니다. get을 사용하면 빠진 속성만 None으로 남습니다.
    # 3. 열 이름과 행을 분리하면 수집기가 같은 CSV 작성 절차를 재사용할 수 있습니다. 행을 만들 때 위도와 경도 순서를 확인합니다.
    # 확인 · 두 도시가 오면 순서가 같은 두 행이 됩니다. 위도나 경도 0은 남겨 두고 결과가 없는 응답에서는 행이 0개인지 확인하세요.
    # BEGIN 20261218-A-03-06
    result = data.get("results", [])
    if not isinstance(result, list):
        raise ValueError("results must be list")
    rows = [
        [r.get("name"), r.get("latitude"), r.get("longitude"), r.get("country")] for r in result
    ]
    # END 20261218-A-03-06
    return ["name", "latitude", "longitude", "country"], rows


def main():
    args = mode_parser(__doc__).parse_args()
    row = individual(NAME, args.mode, fetch, parse, preview=True)
    return int(row["status"] == "failed")


if __name__ == "__main__":
    from common.progress import require

    require("20261218-A-03-06")
    raise SystemExit(main())
