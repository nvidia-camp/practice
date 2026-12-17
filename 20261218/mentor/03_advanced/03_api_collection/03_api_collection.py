"""실습 03B · USGS 지진 관측 GeoJSON 조회 (강의 41~42쪽)."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import requests
from common.config import SPECS, TIMEOUT
from common.utils.http_policy import request_with_retry
from common.support import mode_parser
from common.api_core import individual, collect_api

NAME = "usgs"


def fetch(url, params, headers):
    # 해설 20261218-A-03-02 · 지진 요청을 공통 재시도 함수에 맡기기 [필수]
    # 1. 지진 조회에서 건수 0은 정상적인 관측 결과일 수 있습니다. 공통 요청 함수는 본문 대신 HTTP 상태로 재시도 여부를 정합니다.
    # 2. 헤더와 조회 조건은 바꾸지 않습니다. 연결·읽기 시간 제한과 최대 시도 횟수는 http_policy.py에서 일괄 관리합니다.
    # 3. 응답 객체를 그대로 돌려줘야 수집기가 본문 없는 204와 실패를 구분합니다. 재시도 상한은 최초 시도를 포함한 두 번입니다.
    # 확인 · 모의 검사에서 200은 한 번에 끝나고, 204는 재시도 없이 공통 수집기로 전달되어야 합니다.
    # BEGIN 20261218-A-03-02
    return request_with_retry(url, params, headers)
    # END 20261218-A-03-02


def parse(data):
    # 해설 20261218-A-03-03 · 지진 이벤트 목록을 다음 반복문에 연결하기 [필수]
    # 1. GeoJSON 한 문서에는 여러 지진 사건이 들어갈 수 있습니다. 전체 목록을 남겨야 아래 반복문이 한 사건당 한 행을 만듭니다.
    # 2. 키가 없는 응답을 빈 목록으로 대신하면 요청 형식 오류가 관측 0건으로 잘못 기록됩니다. 필수 키이므로 직접 조회합니다.
    # 3. 아래 자료형 검사는 목록을 기대합니다. coordinates에서 경도와 위도 순서를 뒤바꾸면 위치가 잘못 기록됩니다.
    # 확인 · features가 빈 목록이면 0건, 필수 키가 없으면 해석 실패입니다. 좌표는 경도·위도·깊이 순으로 검사합니다.
    # BEGIN 20261218-A-03-03
    features = data["features"]
    # END 20261218-A-03-03
    if not isinstance(features, list):
        raise ValueError("features must be a list")
    rows = []
    for item in features:
        p = item["properties"]
        coords = item["geometry"]["coordinates"]
        if not isinstance(coords, list) or len(coords) < 3:
            raise ValueError("Expected lon,lat,depth")
        rows.append(
            [
                item["id"],
                p.get("mag"),
                p.get("place"),
                p.get("time"),
                coords[0],
                coords[1],
                coords[2],
            ]
        )
    return ["id", "mag", "place", "time_epoch_ms", "longitude", "latitude", "depth_km"], rows


def main():
    args = mode_parser(__doc__).parse_args()
    row = individual(NAME, args.mode, fetch, parse, preview=True)
    print("USGS 관측 결과; 204=0건, 10건은 상한")
    return int(row["status"] == "failed")


if __name__ == "__main__":
    from common.progress import require

    require("20261218-A-03-01", "20261218-A-03-02", "20261218-A-03-03")
    raise SystemExit(main())
