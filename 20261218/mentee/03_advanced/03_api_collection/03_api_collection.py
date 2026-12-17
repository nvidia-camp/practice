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
    # TODO 20261218-A-03-02 · 지진 요청을 공통 재시도 함수에 맡기기 [필수]
    # 1. 먼저 common/utils/http_policy.py의 20261218-A-03-01을 완성하세요. 지진 조회 기간과 최대 건수는 params에 설정돼 있습니다.
    # 2. url, params, headers를 순서대로 request_with_retry에 전달해 날씨 요청과 같은 정책을 적용하세요.
    # 3. 받은 응답 객체를 바로 반환하세요. 본문이 없는 204도 정상적인 응답이며 이 단계에서 목록으로 바꾸지 않습니다.
    # 확인 · 모의 검사에서 200은 한 번에 끝나고, 204는 재시도 없이 공통 수집기로 전달되어야 합니다.
    # BEGIN 20261218-A-03-02
    raise NotImplementedError("20261218-A-03-02 · 지진 요청을 공통 재시도 함수에 맡기기")
    # END 20261218-A-03-02


def parse(data):
    # TODO 20261218-A-03-03 · 지진 이벤트 목록을 다음 반복문에 연결하기 [필수]
    # 1. data는 API 본문을 해석한 사전입니다. 최상위 features 키의 값을 꺼내세요.
    # 2. 꺼낸 값을 features라는 지역 변수에 담으세요. 원소마다 properties와 geometry가 있어야 후속 반복문에서 읽을 수 있습니다.
    # 3. 여기서 반환하거나 첫 번째 사건만 선택하지 마세요. 빈 목록도 그대로 전달하고 필수 키 누락을 빈 목록으로 바꾸지 마세요.
    # 확인 · features가 빈 목록이면 0건, 필수 키가 없으면 해석 실패입니다. 좌표는 경도·위도·깊이 순으로 검사합니다.
    # BEGIN 20261218-A-03-03
    raise NotImplementedError("20261218-A-03-03 · 지진 이벤트 목록을 다음 반복문에 연결하기")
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
