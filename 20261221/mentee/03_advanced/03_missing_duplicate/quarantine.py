"""30p · 원천의 잘못된 행은 삭제 대신 격리합니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import pandas as pd
from common.validation import row_checks


def clean_rows(raw, schema):
    x, complete, valid_value, valid_target = row_checks(raw, schema)

    # TODO 20261221-A-03-03 · 같은 행의 complete, valid_value, valid_target을 모두 만족할 때만 통과시키세요. [필수]
    # 수행 · 원래 인덱스를 유지한 행별 참·거짓 결과를 good에 담으세요.
    # 확인 · 오류를 넣은 시험 사본은 정상 148행, 격리 2행입니다. 두 표의 행 수 합도 확인하세요.
    # BEGIN 20261221-A-03-03
    raise NotImplementedError("20261221-A-03-03 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-03-03
    valid = x.loc[good].copy()
    valid.insert(0, "sample_id", valid.index + 1)
    rejected = raw.loc[~good].copy()
    rejected.insert(0, "sample_id", rejected.index + 1)
    reasons = []
    for i in rejected.index:
        # TODO 20261221-A-03-04 · 현재 원천 인덱스 i의 complete, valid_value, valid_target 중 거짓인 조건을 찾으세요. [필수]
        # 수행 · COM-001, VAL-001, VAL-002 중 해당 ID를 그 순서대로 세미콜론으로 연결해 reasons에 문자열 하나를 추가하세요.
        # 확인 · 시험 사본의 첫 행은 COM-001과 VAL-001, 다음 격리 행은 VAL-002입니다.
        # BEGIN 20261221-A-03-04
        raise NotImplementedError("20261221-A-03-04 · 이 줄을 구현 코드로 교체하세요.")
        # END 20261221-A-03-04
    rejected["reject_reason"] = reasons
    if len(raw) != len(valid) + len(rejected):
        raise ValueError("건수 보존 위반")
    return valid, rejected
