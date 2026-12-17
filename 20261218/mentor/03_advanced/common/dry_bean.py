"""2교시 제공 코드. 원천을 보존하며 12/21에 검토할 관측값을 세어 봅니다."""
from collections import Counter
from math import isfinite
from openpyxl import load_workbook

from common.support import copy_sample, ROOT

SHEET = "Dry_Beans_Dataset"
LABELS = {"BARBUNYA", "BOMBAY", "CALI", "DERMASON", "HOROZ", "SEKER", "SIRA"}


def inspect_dry_bean():
    # 1. 카탈로그 해시와 대조한 뒤, 12/21에 그대로 넘길 파일을 한 부 보관합니다.
    # copy_sample은 작업 폴더에 다른 버전이 이미 있을 때 덮어쓰지 않습니다.
    path, meta = copy_sample("dry_bean", ROOT / "data/raw/files/Dry_Bean_Dataset.xlsx")

    # 2. read_only는 행을 순차적으로 읽습니다. 인용 안내 시트와 머리글은 표본에서 뺍니다.
    # data_only는 수식이 있을 때 저장된 계산값을 읽는 옵션입니다. 수식을 새로 계산하지 않습니다.
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = book[SHEET].values
        columns = next(rows)
        if len(columns) != 17 or columns[-1] != "Class":
            raise ValueError("Dry Bean의 열 수와 마지막 Class 열을 확인하세요.")
        counts, repeated = Counter(), Counter()
        missing = 0
        for pos, row in enumerate(rows, 2):
            features, name = row[:-1], row[-1]
            missing += sum(v is None or v == "" for v in row)
            if name not in LABELS or not all(
                type(v) in (int, float) and isfinite(v) and v > 0 for v in features
            ):
                raise ValueError(f"Dry Bean {pos}행의 측정값 또는 품종을 확인하세요.")
            counts[name] += 1
            # 3. 측정값과 품종이 전부 같은 행끼리 묶습니다. 관측 대상이 같다고 단정하지 않습니다.
            repeated[row] += 1
        sheets = list(book.sheetnames)
    finally:
        book.close()

    # 4. 같은 값 두 행은 검토 후보 2행, 한 행을 남길 때의 초과분은 1행입니다.
    # 2교시에는 건수만 기록합니다. 이후 전처리에서 원본과 검토 결과를 대조할 수 있습니다.
    return {
        "source": meta["local_path"],
        "sha256": meta["sha256"],
        "bytes": path.stat().st_size,
        "sheets": sheets,
        "data_sheet": SHEET,
        "rows": sum(counts.values()),
        "columns": list(columns),
        "feature_count": len(columns) - 1,
        "label": columns[-1],
        "class_counts": dict(sorted(counts.items())),
        "missing_cells": missing,
        "duplicate_candidates": sum(n for n in repeated.values() if n > 1),
        "duplicate_excess": sum(n - 1 for n in repeated.values()),
    }
