"""선택 예제 · SEC EDGAR 실제 기업 공시 조회; 요청자 연락처 필수."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import requests
from common.config import TIMEOUT, headers_for
from common.api_core import individual
from common.support import mode_parser

NAME = "sec"


def fetch(url, params, headers):
    return requests.get(
        url, params=params, headers=headers, timeout=(5, 30), allow_redirects=False
    )


def parse(data):
    assets = data["facts"]["us-gaap"]["Assets"]["units"]["USD"]
    if not isinstance(assets, list):
        raise ValueError("Expected Assets array")
    return ["period_end", "value_usd", "filed", "form"], [
        [r.get("end"), r.get("val"), r.get("filed"), r.get("form")] for r in assets
    ]


def main():
    args = mode_parser(__doc__).parse_args()
    # 실시간 요청 전에 이메일 형식을 확인합니다. 오프라인과 기존 캡처 읽기에는 연락처가 필요 없습니다.
    if args.mode == "live":
        try:
            headers_for(NAME)
        except ValueError as error:
            print(error)
            print("SEC 선택 조회를 중단합니다. 이메일 설정은 03_api_collection/README.md를 참고하세요.")
            return 1
    row = individual(NAME, args.mode, fetch, parse, preview=True)
    return int(row["status"] == "failed")


if __name__ == "__main__":
    raise SystemExit(main())
