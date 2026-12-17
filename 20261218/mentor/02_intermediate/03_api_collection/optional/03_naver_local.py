"""선택 예제 · NAVER 지역 검색. 검색 응답은 저장하지 않습니다."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[2]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import requests
from common.api_settings import setting


def main():
    # 1. 같은 애플리케이션에서 발급한 두 값을 각각 읽습니다. 로그인 비밀번호는 쓰지 않습니다.
    # 2. 한쪽이라도 비었으면 HTTP 요청 전에 멈춥니다. 지진·날씨 과제는 계속할 수 있습니다.
    # 3. 검색어는 params로 보내고 두 인증값은 headers로 전달합니다. 결과는 메모리에서만 확인합니다.
    try:
        client_id = setting("NAVER_CLIENT_ID")
        secret = setting("NAVER_CLIENT_SECRET")
    except ValueError as error:
        print(error)
        return 1
    if not (client_id and secret):
        print("NAVER 선택 조회를 중단합니다. .env에 NAVER_CLIENT_ID와 NAVER_CLIENT_SECRET을 모두 입력하세요.")
        print("발급 방법은 03_api_collection/README.md에 있습니다. 지진과 날씨는 그대로 진행하세요.")
        return 1
    try:
        r = requests.get(
            "https://openapi.naver.com/v1/search/local.json",
            params={"query": "서울 도서관", "display": 5, "start": 1},
            headers={
                "X-Naver-Client-Id": client_id,
                "X-Naver-Client-Secret": secret,
            },
            timeout=(5, 20),
            allow_redirects=False,
        )
        r.raise_for_status()
        data = r.json()
        items = data["items"]
        if not isinstance(items, list):
            raise ValueError("Invalid items")
        print("NAVER 지역 검색 · 반환 건수:", len(items))
        for item in items:
            print(item)
        print(
            "조회 후 종료. 파일 저장·캐싱·학습 변환·재배포 금지. 실제 서비스에는 BI/출처/링크 및 순서 등 조건 준수."
        )
    except (requests.RequestException, ValueError, KeyError, TypeError) as e:
        print("조회 실패:", type(e).__name__)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
