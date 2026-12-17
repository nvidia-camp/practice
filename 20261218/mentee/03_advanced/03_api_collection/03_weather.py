"""실습 03A · Open-Meteo 실제 시간별 예보 조회 (강의 41쪽)."""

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

NAME = "weather"


def fetch(url, params, headers):
    # TODO 20261218-A-03-04 · 날씨 요청을 공통 재시도 함수에 맡기기 [필수]
    # 1. 먼저 common/utils/http_policy.py의 20261218-A-03-01을 작성하세요. url, params, headers는 이미 완성된 요청 정보입니다.
    # 2. 위 세 인자를 받은 순서로 request_with_retry에 넘기세요. 이 함수 안에서 다시 반복문을 만들지 마세요.
    # 3. 공통 함수가 준 HTTP 응답 객체를 그대로 반환하세요. status_code와 content는 이후 공통 수집기에서 읽습니다.
    # 확인 · 3교시 모의 검사는 첫 요청이 200일 때 한 번만 호출되는지, 일시 오류 후 호출 상한을 지키는지 확인합니다.
    # BEGIN 20261218-A-03-04
    raise NotImplementedError("20261218-A-03-04 · 날씨 요청을 공통 재시도 함수에 맡기기")
    # END 20261218-A-03-04


def parse(data):
    # TODO 20261218-A-03-05 · 같은 시각의 기온과 강수량 배열 준비하기 [필수]
    # 1. data는 시간별 예보 응답 사전입니다. 먼저 hourly에 해당하는 하위 사전을 찾으세요.
    # 2. time, temperature_2m, precipitation의 목록을 각각 times, temp, rain에 담으세요. 순서나 원소를 바꾸지 마세요.
    # 3. 아래 제공 코드가 길이와 단위를 검사하고 행을 만듭니다. 이 구간에서는 세 변수를 만든 뒤 다음 줄로 진행하세요.
    # 확인 · 세 길이가 같아야 합니다. 기온 단위는 °C, 강수량은 mm, 시간대는 Asia/Seoul입니다. 0 mm도 유효한 값입니다.
    # BEGIN 20261218-A-03-05
    raise NotImplementedError("20261218-A-03-05 · 같은 시각의 기온과 강수량 배열 준비하기")
    # END 20261218-A-03-05
    if not all(isinstance(a, list) for a in (times, temp, rain)) or not (
        len(times) == len(temp) == len(rain)
    ):
        raise ValueError("Hourly arrays must have the same length")
    units = data.get("hourly_units", {})
    if units.get("temperature_2m") != "°C" or units.get("precipitation") != "mm":
        raise ValueError("Unexpected weather units")
    if data.get("timezone") != "Asia/Seoul":
        raise ValueError("Unexpected timezone")
    return ["time_local", "temperature_c", "precipitation_mm"], list(
        zip(times, temp, rain, strict=True)
    )


def main():
    args = mode_parser(__doc__).parse_args()
    row = individual(NAME, args.mode, fetch, parse, preview=True)
    print("Open-Meteo / CC BY 4.0 / 예보, 실측 관측값 아님")
    return int(row["status"] == "failed")


if __name__ == "__main__":
    from common.progress import require

    require("20261218-A-03-01", "20261218-A-03-04", "20261218-A-03-05")
    raise SystemExit(main())
