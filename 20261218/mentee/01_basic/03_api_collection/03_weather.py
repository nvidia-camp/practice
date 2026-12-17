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
    # TODO 20261218-B-03-03 · 서울 날씨 예보 요청 보내기 [필수]
    # 1. fetch로 받은 url, params, headers를 사용하세요. 위치와 예보 기간은 설정 사전에 이미 있으므로 새로 만들지 마세요.
    # 2. requests의 GET 요청에 조회 조건, 헤더와 공통 TIMEOUT을 전달하고 자동 리디렉션은 끄세요.
    # 3. 본문을 JSON으로 바꾸기 전의 응답 객체를 그대로 반환하세요. 상태·원천 저장과 본문 해석은 공통 코드가 이어서 수행합니다.
    # 확인 · 3교시 검사에서 조회 조건, 헤더, 제한 시간과 반환 객체를 대조합니다. 모의 요청 한 건으로 설정을 확인하세요.
    # BEGIN 20261218-B-03-03
    raise NotImplementedError("20261218-B-03-03 · 서울 날씨 예보 요청 보내기")
    # END 20261218-B-03-03


def parse(data):
    # TODO 20261218-B-03-04 · 같은 시각의 기온과 강수량 배열 준비하기 [필수]
    # 1. data는 시간별 예보 응답 사전입니다. 먼저 hourly에 해당하는 하위 사전을 찾으세요.
    # 2. time, temperature_2m, precipitation의 목록을 각각 times, temp, rain에 담으세요. 순서나 원소를 바꾸지 마세요.
    # 3. 아래 제공 코드가 길이와 단위를 검사하고 행을 만듭니다. 이 구간에서는 세 변수를 만든 뒤 다음 줄로 진행하세요.
    # 확인 · 세 길이가 같아야 합니다. 기온 단위는 °C, 강수량은 mm, 시간대는 Asia/Seoul입니다. 0 mm도 유효한 값입니다.
    # BEGIN 20261218-B-03-04
    raise NotImplementedError("20261218-B-03-04 · 같은 시각의 기온과 강수량 배열 준비하기")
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
