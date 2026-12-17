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
        # 해설 20261218-A-03-01 · 일시적인 응답만 재시도 대상으로 구분하기 [필수]
        # 1. 서버의 요청 제한이나 일시적 게이트웨이 오류에만 재시도 기회를 줍니다. 인증 오류는 같은 요청을 반복해도 해결되지 않습니다.
        # 2. range(2)의 0은 최초 시도, 1은 마지막 시도입니다. 서버가 긴 대기를 요구하면 재촉하지 않고 현재 응답을 돌려줍니다.
        # 3. 숫자 초 형식의 Retry-After는 1~5초 범위에서 기다립니다. 상태가 없는 연결 실패나 시간 초과는 위의 예외 처리 경로를 따릅니다.
        # 확인 · 모의 검사에서 401은 한 번, 503이 연속으로 오면 최대 두 번 요청합니다. Retry-After가 5초를 넘으면 재요청하지 않습니다.
        # BEGIN 20261218-A-03-01
        retryable = response.status_code in (429, 502, 503, 504)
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
