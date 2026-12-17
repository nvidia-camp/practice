"""검증의 공통 계산. 품질 규칙에서 정의한 값만 검사합니다."""

import pandas as pd
import numpy as np


def normalize(raw, schema):
    # ID와 일반 문자열은 보존하고, 정의된 수치형 필드만 변환합니다.
    x = raw.copy()
    for c in schema["numeric"]:
        # errors="coerce"는 변환 불가 값을 결측으로 표시합니다. 실패를 0으로 치환하면 실제 0과 구별할 수 없습니다.
        # 원천 raw는 남아 있으므로 격리 표에서 변환 전 문자열을 확인할 수 있습니다.
        x[c] = pd.to_numeric(x[c], errors="coerce")
    for c in schema["required"]:
        if c not in schema["numeric"]:
            x[c] = x[c].map(lambda v: str(v) if pd.notna(v) else v)
    return x


def row_checks(raw, schema):
    x = normalize(raw, schema)
    missing = x.isna().any(axis=1)
    for c in schema["required"]:
        missing |= x[c].map(lambda v: isinstance(v, str) and not v.strip())
    numeric_ok = np.isfinite(x[schema["numeric"]]).all(axis=1)
    positive_ok = x[schema["numeric_positive"]].gt(0).all(axis=1)
    label = schema.get("label")
    allowed = schema.get("allowed_target")
    label_ok = x[label].isin(allowed) if allowed is not None else pd.Series(True, index=x.index)
    return x, ~missing, numeric_ok & positive_ok, label_ok
