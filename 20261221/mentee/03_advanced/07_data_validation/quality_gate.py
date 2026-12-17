"""품질 판정: 실행 성공과 업무 승인은 별개입니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def decide(checks, review_required):

    # TODO 20261221-A-07-01 · checks 안에서 status가 정확히 "failed"인 항목을 찾으세요. [필수]
    # 수행 · 하나라도 있으면 즉시 "failed"를 반환하세요. 없을 때만 아래 검토 조건으로 진행하세요.
    # 확인 · review_required가 참이고 실패 항목도 있을 때 최종 결과는 반드시 failed입니다.
    # BEGIN 20261221-A-07-01
    raise NotImplementedError("20261221-A-07-01 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-07-01
    if review_required or any(c["status"] in {"review_required", "not_checked"} for c in checks):
        return "review_required"
    return "pass"
