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
    # 해설 20261218-A-03-04 · 날씨 요청을 공통 재시도 함수에 맡기기 [필수]
    # 1. 날씨 API의 좌표와 예보 항목은 params에, 요청 정보는 headers에 있습니다. 여기서는 입력을 바꾸지 않고 전달합니다.
    # 2. 요청 제한 시간과 리디렉션 정책은 request_with_retry의 한 곳에서 지정합니다. 바깥 반복까지 추가하면 시도가 중첩됩니다.
    # 3. 정상 응답은 즉시 돌아옵니다. 최종 상태를 유지해야 수집기가 원천 파일을 저장할지, 실패로 기록할지 결정할 수 있습니다.
    # 확인 · 3교시 모의 검사는 첫 요청이 200일 때 한 번만 호출되는지, 일시 오류 후 호출 상한을 지키는지 확인합니다.
    # BEGIN 20261218-A-03-04
    return request_with_retry(url, params, headers)
    # END 20261218-A-03-04


def parse(data):
    # 해설 20261218-A-03-05 · 같은 시각의 기온과 강수량 배열 준비하기 [필수]
    # 1. 시간별 데이터는 열 단위로 도착합니다. 같은 위치의 시각, 기온, 강수량을 읽어야 한 시점의 예보 항목들이 짝을 이룹니다.
    # 2. 키 누락은 잘못된 응답으로 다룹니다. 값이 0인 행을 걸러 내거나 열 하나만 정렬하면 시각과 값이 어긋납니다.
    # 3. 아래에서 목록 길이와 단위, 시간대를 검사합니다. zip의 strict=True는 길이가 다를 때 남은 값을 조용히 버리는 일을 막습니다.
    # 확인 · 세 길이가 같아야 합니다. 기온 단위는 °C, 강수량은 mm, 시간대는 Asia/Seoul입니다. 0 mm도 유효한 값입니다.
    # BEGIN 20261218-A-03-05
    hourly = data["hourly"]
    times = hourly["time"]
    temp = hourly["temperature_2m"]
    rain = hourly["precipitation"]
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
