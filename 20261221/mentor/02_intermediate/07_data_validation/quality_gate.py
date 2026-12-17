"""품질 판정: 실행 성공과 업무 승인은 별개입니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def decide(checks, review_required):

    # 해설 20261221-I-07-01 · 실패를 가장 먼저 반영하는 품질 판정 [필수]
    # 1. 실패한 데이터를 단순 검토 대상으로 내보내지 않도록 실패를 가장 먼저 판정합니다.
    # 2. any는 첫 실패를 찾는 즉시 검사를 마칩니다. rule이 저장하는 상태 문자열은 failed입니다.
    # 3. 실패가 없을 때 미검증 또는 검토 대상이면 review_required, 모두 통과했을 때만 pass를 돌려줍니다.
    # BEGIN 20261221-I-07-01
    if any(c["status"] == "failed" for c in checks):
        return "failed"
    # END 20261221-I-07-01
    if review_required or any(c["status"] in {"review_required", "not_checked"} for c in checks):
        return "review_required"
    return "pass"
