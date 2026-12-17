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
    # TODO 20261218-A-03-06 · 도시 검색 결과를 네 열로 정리하기 [선택]
    # 1. data에서 results 목록을 읽으세요. 검색 결과 키가 없으면 빈 목록을 사용하고 값이 목록이 아니면 ValueError로 구분하세요.
    # 2. 도시마다 name, latitude, longitude, country를 이 순서로 꺼내세요. 개별 속성이 없으면 그 자리에 None을 둡니다.
    # 3. 도시 한 곳을 값 네 개의 목록으로 나타내고 전체를 rows에 담으세요. 열 이름과의 결합은 아래 반환문이 담당합니다.
    # 확인 · 두 도시가 오면 순서가 같은 두 행이 됩니다. 위도나 경도 0은 남겨 두고 결과가 없는 응답에서는 행이 0개인지 확인하세요.
    # BEGIN 20261218-A-03-06
    raise NotImplementedError("20261218-A-03-06 · 도시 검색 결과를 네 열로 정리하기")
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
