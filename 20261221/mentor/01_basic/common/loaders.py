"""파일 구조와 Schema를 해석하는 Loader. 원천 파일은 읽기만 합니다."""

import json
from pathlib import Path
import pandas as pd
from common.config import DATA, IRIS, WINE, DRY_BEAN, XLSX, GEO, MEAS, COLS, SPECIES


def load_iris(path=IRIS):
    path = Path(path)
    # 첫 줄은 Column 이름이 아닌 건수·특성 개수·Class 이름입니다.
    with path.open(encoding="utf-8-sig") as f:
        meta = f.readline().strip().split(",")
    if meta[1:] != ["4", "setosa", "versicolor", "virginica"]:
        raise ValueError("Iris 메타데이터 불일치")
    # Iris의 첫 줄은 행 수·특성 수·품종명입니다. skiprows=1로 이 줄을 건너뜁니다.
    # header=None으로 첫 관측이 제목으로 소비되지 않도록 한 뒤 COLS로 열 이름을 붙입니다.
    df = pd.read_csv(path, skiprows=1, header=None)
    if df.empty or df.shape != (int(meta[0]), 5):
        raise ValueError("Iris 행 또는 열 수 불일치")
    df.columns = COLS
    return df


def load_wine():
    return pd.read_csv(WINE)


def load_dry_bean():
    return pd.read_excel(DRY_BEAN, sheet_name="Dry_Beans_Dataset", engine="openpyxl")


def load_excel():
    return pd.read_excel(XLSX, engine="openpyxl")


def load_geo():
    return json.loads(GEO.read_text(encoding="utf-8"))


def load_table(path, fmt="auto", records_key=None):
    """일반 표 형식 읽기. CSV는 ID의 선행 0을 보존하려고 문자열로 읽습니다."""
    path = Path(path)
    if fmt == "auto":
        fmt = path.suffix.lower().lstrip(".")
    if fmt == "iris":
        return load_iris(path)
    if fmt == "csv":
        return pd.read_csv(
            path, dtype=str, encoding="utf-8-sig", keep_default_na=False, na_values=[""]
        )
    if fmt == "xlsx":
        return pd.read_excel(path, engine="openpyxl", dtype=object)
    if fmt == "json":
        obj = json.loads(path.read_text(encoding="utf-8-sig"))
        if records_key:
            obj = obj[records_key]
        if not isinstance(obj, list) or not all(isinstance(r, dict) for r in obj):
            raise ValueError("JSON은 객체 목록 또는 records_key로 지정한 객체 목록이어야 합니다.")
        return pd.json_normalize(obj)
    raise ValueError(f"지원하지 않는 형식: {fmt}")
