"""제한된 재시도 정책: 공유망을 고려해 GET만 최대 2회."""

import time
import requests
from common.config import TIMEOUT


def request_with_retry(url, params, headers, *, get=None, sleep=None):
    get = get or requests.get
    sleep = sleep or time.sleep
    response = None
    for attempt in range(2):
        try:
            response = get(
                url, params=params, headers=headers, timeout=TIMEOUT, allow_redirects=False
            )
        except (requests.ConnectionError, requests.Timeout):
            if attempt == 1:
                raise
            sleep(1)
            continue
        # TODO 20261218-A-03-01 · 일시적인 응답만 재시도 대상으로 구분하기 [필수]
        # 1. response는 현재 요청의 응답입니다. 객체에서 정수 상태 코드를 읽으세요. 첫 시도 전에 이 공통 모듈부터 완성합니다.
        # 2. 429, 502, 503, 504일 때만 참이 되는 불리언을 retryable에 저장하세요. 성공과 401 등 다른 상태는 거짓입니다.
        # 3. 여기서는 상태만 분류합니다. 추가 요청, 대기 또는 반환은 아래 제공 코드에서 처리하므로 새 반복문을 만들지 마세요.
        # 확인 · 모의 검사에서 401은 한 번, 503이 연속으로 오면 최대 두 번 요청합니다. Retry-After가 5초를 넘으면 재요청하지 않습니다.
        # BEGIN 20261218-A-03-01
        raise NotImplementedError("20261218-A-03-01 · 일시적인 응답만 재시도 대상으로 구분하기")
        # END 20261218-A-03-01
        if not retryable or attempt == 1:
            return response
        # Retry-After 숫자 초만 처리하며 긴 서버 대기 요구는 이번 실행을 종료합니다.
        value = response.headers.get("Retry-After")
        if value is not None:
            if not value.isdigit() or int(value) > 5:
                return response
            delay = max(1, int(value))
        else:
            delay = 2
        sleep(delay)
    return response
