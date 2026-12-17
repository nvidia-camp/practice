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
    # 해설 20261218-B-03-01 · 지진 관측 요청 보내기 [필수]
    # 1. 지진 요청의 limit은 반환 가능한 최대 건수입니다. params 사전을 그대로 전달해 계획서와 실제 요청 조건을 맞춥니다.
    # 2. headers와 쿼리는 역할이 다릅니다. timeout의 첫 값 5는 연결 대기, 두 번째 값 20은 읽기 대기 시간이며 단위는 초입니다.
    # 3. 리디렉션을 끄고 Response를 위임하면 공통 수집기가 204와 200을 먼저 구분합니다. 여기서 JSON을 읽으면 빈 본문에서 실패할 수 있습니다.
    # 확인 · 3교시 모의 검사에서 요청 인자가 유지되고 응답 객체가 전달돼야 합니다. 204일 때는 공통 코드가 본문 없이 0건을 처리합니다.
    # BEGIN 20261218-B-03-01
    return requests.get(
        url, params=params, headers=headers, timeout=TIMEOUT, allow_redirects=False
    )
    # END 20261218-B-03-01


def parse(data):
    # 해설 20261218-B-03-02 · 지진 이벤트 목록을 다음 반복문에 연결하기 [필수]
    # 1. GeoJSON 한 문서에는 여러 지진 사건이 들어갈 수 있습니다. 전체 목록을 남겨야 아래 반복문이 한 사건당 한 행을 만듭니다.
    # 2. 키가 없는 응답을 빈 목록으로 대신하면 요청 형식 오류가 관측 0건으로 잘못 기록됩니다. 필수 키이므로 직접 조회합니다.
    # 3. 아래 자료형 검사는 목록을 기대합니다. coordinates에서 경도와 위도 순서를 뒤바꾸면 위치가 잘못 기록됩니다.
    # 확인 · features가 빈 목록이면 0건, 필수 키가 없으면 해석 실패입니다. 좌표는 경도·위도·깊이 순으로 검사합니다.
    # BEGIN 20261218-B-03-02
    features = data["features"]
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
