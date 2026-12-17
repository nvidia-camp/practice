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
from common.support import mode_parser
from common.api_core import individual, collect_api

NAME = "weather"


def fetch(url, params, headers):
    # 해설 20261218-B-03-03 · 서울 날씨 예보 요청 보내기 [필수]
    # 1. params는 서버에 요청할 예보 항목과 좌표를 URL 쿼리에 실어 보냅니다. headers는 요청 주체 등 부가 정보를 전달합니다.
    # 2. TIMEOUT은 연결 대기 5초와 읽기 대기 20초입니다. 두 수치는 전체 처리 시간의 상한을 뜻하지 않습니다.
    # 3. allow_redirects=False로 첫 응답 상태를 보존합니다. Response를 돌려줘야 공통 코드가 상태와 원본 바이트를 함께 기록합니다.
    # 확인 · 3교시 검사에서 조회 조건, 헤더, 제한 시간과 반환 객체를 대조합니다. 모의 요청 한 건으로 설정을 확인하세요.
    # BEGIN 20261218-B-03-03
    return requests.get(
        url, params=params, headers=headers, timeout=TIMEOUT, allow_redirects=False
    )
    # END 20261218-B-03-03


def parse(data):
    # 해설 20261218-B-03-04 · 같은 시각의 기온과 강수량 배열 준비하기 [필수]
    # 1. 시간별 데이터는 열 단위로 도착합니다. 같은 위치의 시각, 기온, 강수량을 읽어야 한 시점의 예보 항목들이 짝을 이룹니다.
    # 2. 키 누락은 잘못된 응답으로 다룹니다. 값이 0인 행을 걸러 내거나 열 하나만 정렬하면 시각과 값이 어긋납니다.
    # 3. 아래에서 목록 길이와 단위, 시간대를 검사합니다. zip의 strict=True는 길이가 다를 때 남은 값을 조용히 버리는 일을 막습니다.
    # 확인 · 세 길이가 같아야 합니다. 기온 단위는 °C, 강수량은 mm, 시간대는 Asia/Seoul입니다. 0 mm도 유효한 값입니다.
    # BEGIN 20261218-B-03-04
    hourly = data["hourly"]
    times = hourly["time"]
    temp = hourly["temperature_2m"]
    rain = hourly["precipitation"]
    # END 20261218-B-03-04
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
    row = individual(NAME, args.mode, fetch, parse, preview=False)
    print("Open-Meteo / CC BY 4.0 / 예보, 실측 관측값 아님")
    return int(row["status"] == "failed")


if __name__ == "__main__":
    from common.progress import require

    require("20261218-B-03-03", "20261218-B-03-04")
    raise SystemExit(main())
