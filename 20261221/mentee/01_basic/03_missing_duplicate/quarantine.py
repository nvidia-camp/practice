"""30p · 원천의 잘못된 행은 삭제 대신 격리합니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import pandas as pd
from common.validation import row_checks


def clean_rows(raw, schema):
    x, complete, valid_value, valid_target = row_checks(raw, schema)
    good = complete & valid_value & valid_target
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
