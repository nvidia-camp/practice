"""2교시 · 문서에 정의한 Schema와 실제 데이터 비교."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import pandas as pd
from common.context import get_context
from common.config import output, write_json, save_csv
from common.validation import row_checks


def validate(raw, schema):

    # 해설 20261221-A-02-01 · 입력 표와 스키마의 일치 검사 [필수]
    # 1. 열이 바뀌면 이후 변환과 검증의 전제가 깨집니다. 분석 전에 입력을 거릅니다.
    # 2. 목록 비교는 이름과 순서까지 검사합니다. 집합으로 바꾸면 열 순서와 중복을 놓칩니다.
    # 3. empty는 열 제목만 남은 입력도 찾습니다. 빈 표에서 모든 행이 통과한 것처럼 보이는 상황을 막습니다.
    # BEGIN 20261221-A-02-01
    if list(raw.columns) != schema["required"] or raw.empty:
        raise ValueError("Schema 불일치 또는 빈 입력")
    # END 20261221-A-02-01
    x, complete, valid_value, _ = row_checks(raw, schema)

    # 해설 20261221-A-02-02 · 행별 라벨 허용값 검사 [필수]
    # 1. 수치 변환이 끝나도 라벨이 허용된 범주에 속하는지 별도로 확인해야 합니다.
    # 2. isin은 행별 소속 여부를 반환합니다. 허용 목록이 없을 때는 원래 인덱스와 길이를 유지해야 합니다.
    # 3. 공통 row_checks도 같은 마스크를 제공합니다. 여기서는 판정 원리를 직접 익히고 다음 교시부터 공통 결과를 재사용합니다.
    # BEGIN 20261221-A-02-02
    allowed = schema.get("allowed_target")
    if allowed is None:
        label_ok = pd.Series(True, index=x.index)
    else:
        label_ok = x[schema["label"]].isin(allowed)
    # END 20261221-A-02-02
    valid = complete & valid_value & label_ok

    # 해설 20261221-A-02-03 · 품질 규칙별 위반 건수 [필수]
    # 1. 전체 오류 행 수로는 결측과 수치 오류 중 무엇이 많은지 알 수 없습니다.
    # 2. 각 조건은 통과할 때 True입니다. ~로 반전해 위반 행만 표시한 후 합계를 구합니다.
    # 3. 한 행을 여러 규칙에서 셀 수 있습니다. 규칙별 건수 합이 격리 행 수보다 커질 수 있습니다.
    # BEGIN 20261221-A-02-03
    rules = {
        "COM-001": int((~complete).sum()),
        "VAL-001": int((~valid_value).sum()),
        "VAL-002": int((~label_ok).sum()),
    }
    # END 20261221-A-02-03
    return {
        "rows": len(raw),
        "valid": int(valid.sum()),
        "invalid": int((~valid).sum()),
        "violations_by_rule": rules,
    }, raw.loc[~valid].copy()


def main():
    ctx = get_context()
    result, invalid = validate(ctx.raw, ctx.schema)
    out = output(2)
    write_json(out / "schema_validation.json", {**ctx.evidence(), **result})
    save_csv(invalid, out / "invalid_rows.csv")
    print(result)


if __name__ == "__main__":
    main()
