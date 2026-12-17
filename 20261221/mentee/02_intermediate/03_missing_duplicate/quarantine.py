"""30p · 원천의 잘못된 행은 삭제 대신 격리합니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import pandas as pd
from common.validation import row_checks


def clean_rows(raw, schema):
    x, complete, valid_value, valid_target = row_checks(raw, schema)

    # TODO 20261221-I-03-03 · 같은 행의 complete, valid_value, valid_target을 모두 만족할 때만 통과시키세요. [필수]
    # 수행 · 원래 인덱스를 유지한 행별 참·거짓 결과를 good에 담으세요.
    # 확인 · 오류를 넣은 시험 사본은 정상 148행, 격리 2행입니다. 두 표의 행 수 합도 확인하세요.
    # BEGIN 20261221-I-03-03
    raise NotImplementedError("20261221-I-03-03 · 이 줄을 구현 코드로 교체하세요.")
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
