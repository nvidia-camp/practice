"""도구 호출 오류와 재시도 가능 여부를 노드에 전달하는 예외."""


# code는 오류 원인이다. 전력 요청의 일시 오류에만 retryable=True를 지정한다.
class CallFailure(Exception):
    def __init__(self, code: str, retryable: bool = False):
        super().__init__(code)
        self.code = code
        self.retryable = retryable
