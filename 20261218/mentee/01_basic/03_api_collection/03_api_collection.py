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
from common.support import mode_parser
from common.api_core import individual, collect_api

NAME = "usgs"


def fetch(url, params, headers):
    # TODO 20261218-B-03-01 · 지진 관측 요청 보내기 [필수]
    # 1. url과 함께 받은 params에는 기간·최소 규모·조회 상한이 있습니다. headers도 함수 인자로 받은 값을 유지하세요.
    # 2. requests의 GET 요청에 조회 조건과 헤더를 분리해 전달하세요. 시간 제한은 TIMEOUT을 사용하고 자동 이동은 끄세요.
    # 3. 상태 코드와 원본 바이트를 읽을 수 있도록 응답 객체를 반환하세요. 여기서 JSON 파싱이나 재요청을 하지 마세요.
    # 확인 · 3교시 모의 검사에서 요청 인자가 유지되고 응답 객체가 전달돼야 합니다. 204일 때는 공통 코드가 본문 없이 0건을 처리합니다.
    # BEGIN 20261218-B-03-01
    raise NotImplementedError("20261218-B-03-01 · 지진 관측 요청 보내기")
    # END 20261218-B-03-01


def parse(data):
    # TODO 20261218-B-03-02 · 지진 이벤트 목록을 다음 반복문에 연결하기 [필수]
    # 1. data는 API 본문을 해석한 사전입니다. 최상위 features 키의 값을 꺼내세요.
    # 2. 꺼낸 값을 features라는 지역 변수에 담으세요. 원소마다 properties와 geometry가 있어야 후속 반복문에서 읽을 수 있습니다.
    # 3. 여기서 반환하거나 첫 번째 사건만 선택하지 마세요. 빈 목록도 그대로 전달하고 필수 키 누락을 빈 목록으로 바꾸지 마세요.
    # 확인 · features가 빈 목록이면 0건, 필수 키가 없으면 해석 실패입니다. 좌표는 경도·위도·깊이 순으로 검사합니다.
    # BEGIN 20261218-B-03-02
    raise NotImplementedError("20261218-B-03-02 · 지진 이벤트 목록을 다음 반복문에 연결하기")
    # END 20261218-B-03-02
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
    row = individual(NAME, args.mode, fetch, parse, preview=False)
    print("USGS 관측 결과; 204=0건, 10건은 상한")
    return int(row["status"] == "failed")


if __name__ == "__main__":
    from common.progress import require

    require("20261218-B-03-01", "20261218-B-03-02")
    raise SystemExit(main())
