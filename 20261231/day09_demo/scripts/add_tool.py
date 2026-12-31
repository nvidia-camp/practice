"""5교시 · 두 정수를 더하는 도구의 이름, 인자 형식, 실행 결과."""
from langchain_core.tools import tool

@tool
def add_numbers(a: int, b: int) -> int:
    "두 정수를 더합니다."
    return a + b

# 여기서는 add_numbers를 코드에서 직접 호출한다.
print(add_numbers.name)
print(add_numbers.args)
print(add_numbers.invoke({"a": 3, "b": 5}))  # 8
