"""30p · 원천의 잘못된 행은 삭제 대신 격리합니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import pandas as pd
from common.validation import row_checks


def clean_rows(raw, schema):
    x, complete, valid_value, valid_target = row_checks(raw, schema)

    # 해설 20261221-I-03-03 · 정상 행과 격리 행의 분리 [필수]
    # 1. 필수값·수치·라벨 중 하나만 잘못돼도 그 행을 검토 대상으로 분리합니다.
    # 2. &는 인덱스에 맞춰 요소별로 비교합니다. 파이썬 and는 Series 전체를 하나의 참·거짓으로 해석하려 합니다.
    # 3. good으로 통과한 행을, 반대 조건으로 격리 행을 고릅니다. 원래 행 번호에 1을 더해 양쪽 ID를 보존합니다.
    # BEGIN 20261221-I-03-03
    good = complete & valid_value & valid_target
    # END 20261221-I-03-03
    valid = x.loc[good].copy()
    valid.insert(0, "sample_id", valid.index + 1)
    rejected = raw.loc[~good].copy()
    rejected.insert(0, "sample_id", rejected.index + 1)
    reasons = []
    for i in rejected.index:
        violations = []
        if not complete[i]:
            violations.append("COM-001")
        if not valid_value[i]:
            violations.append("VAL-001")
        if not valid_target[i]:
            violations.append("VAL-002")
        reasons.append(";".join(violations))
    rejected["reject_reason"] = reasons
    if len(raw) != len(valid) + len(rejected):
        raise ValueError("건수 보존 위반")
    return valid, rejected
