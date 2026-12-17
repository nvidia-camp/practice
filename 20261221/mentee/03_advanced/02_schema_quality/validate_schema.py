"""2교시 · 문서에 정의한 Schema와 실제 데이터 비교."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import pandas as pd
from common.context import get_context
from common.config import output, write_json, save_csv
from common.validation import row_checks


def validate(raw, schema):

    # TODO 20261221-A-02-01 · raw의 열 이름·개수·순서를 schema의 required 목록과 대조하세요. [필수]
    # 수행 · 하나라도 다르거나 데이터가 비어 있으면 ValueError로 중단하세요. 정상이면 다음 줄로 진행하세요.
    # 확인 · 열 이름만 있고 행이 없는 표와 열 순서만 바뀐 표도 거부해야 합니다.
    # BEGIN 20261221-A-02-01
    raise NotImplementedError("20261221-A-02-01 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-02-01
    x, complete, valid_value, _ = row_checks(raw, schema)

    # TODO 20261221-A-02-02 · schema의 allowed_target이 있으면 x의 지정된 label 열에서 허용값에 속한 행을 찾으세요. [필수]
    # 수행 · 결과를 행별 불리언 Series인 label_ok에 담으세요. 제한이 없으면 원래 인덱스에 맞춰 모두 True로 두세요.
    # 확인 · 기본 Iris는 0·1·2만 허용합니다. 라벨 9는 거짓이어야 합니다.
    # BEGIN 20261221-A-02-02
    raise NotImplementedError("20261221-A-02-02 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-02-02
    valid = complete & valid_value & label_ok

    # TODO 20261221-A-02-03 · complete, valid_value, label_ok에서 각각 거짓인 행의 수를 구하세요. [필수]
    # 수행 · 세 정수 값을 순서대로 COM-001, VAL-001, VAL-002 키에 연결한 사전을 rules에 담으세요.
    # 확인 · 한 행이 규칙 두 개를 어기면 두 항목에 각각 1건을 더하세요.
    # BEGIN 20261221-A-02-03
    raise NotImplementedError("20261221-A-02-03 · 이 줄을 구현 코드로 교체하세요.")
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
