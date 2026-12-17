"""실습 폴더와 원천 데이터 위치. 현재 터미널 위치와 무관하게 동작합니다."""

from pathlib import Path
import os
import json
import hashlib

ROOT = Path(__file__).resolve().parents[1]


# 제공 코드 · 파일은 선택 사항입니다. 명시한 환경변수만 사용하며 개인 키는 필요 없습니다.
from dotenv import dotenv_values
for _name, _value in dotenv_values(ROOT / ".env", encoding="utf-8-sig", interpolate=False).items():
    if _name in {"DAY18_LEVEL", "DATASETS_ROOT", "SHOW_PLOTS"} and _value and not os.getenv(_name):
        os.environ[_name] = _value


def datasets_root():
    # 18일에 배포한 폴더를 재사용합니다. 환경변수로 외부 위치를 지정할 수도 있습니다.
    if os.environ.get("DATASETS_ROOT"):
        p = Path(os.environ["DATASETS_ROOT"]).expanduser().resolve()
        if not p.is_dir():
            raise FileNotFoundError(f"DATASETS_ROOT 확인: {p}")
        return p
    for parent in (ROOT, *ROOT.parents):
        p = parent / "semester_02_datasets"
        if p.is_dir():
            return p
    raise FileNotFoundError("18일 semester_02_datasets 폴더 또는 DATASETS_ROOT를 지정하세요.")


DATA = datasets_root()
IRIS = DATA / "01_structured/csv/iris/iris.csv"
WINE = DATA / "01_structured/csv/wine/wine_measurements.csv"
DRY_BEAN = DATA / "01_structured/excel/dry_bean/Dry_Bean_Dataset.xlsx"
XLSX = DATA / "01_structured/excel/iris_measurements.xlsx"
GEO = DATA / "02_semi_structured/json/cities.geojson"
MEAS = ["sepal_length_cm", "sepal_width_cm", "petal_length_cm", "petal_width_cm"]
COLS = MEAS + ["target"]
SPECIES = {0: "setosa", 1: "versicolor", 2: "virginica"}
PERIODS = [
    "01_data_profiling",
    "02_schema_quality",
    "03_missing_duplicate",
    "04_outlier_cleaning",
    "05_data_integration",
    "06_feature_engineering",
    "07_data_validation",
    "08_preprocessing_pipeline",
]


def sha256(path):
    # 대용량 파일도 한꺼번에 메모리에 올리지 않습니다.
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def logical_path(path):
    path = Path(path).resolve()
    for base, prefix in [(DATA, "semester_02_datasets/"), (ROOT, "")]:
        try:
            return prefix + path.relative_to(base.resolve()).as_posix()
        except ValueError:
            pass
    return str(path)


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8"
    )


def output(period):
    p = ROOT / PERIODS[period - 1] / "outputs"
    p.mkdir(parents=True, exist_ok=True)
    return p


def save_csv(df, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Excel에서 한글을 확인할 때도 UTF-8 BOM으로 열기 쉽게 저장합니다.
    df.to_csv(path, index=False, encoding="utf-8-sig")


LEVEL = 3  # 1 Basic / 2 Intermediate / 3 Advanced
