"""데이터의 값과 열을 검사합니다. 원본 파일은 읽기만 합니다."""
import csv
import hashlib
import io
from dataclasses import dataclass
import numpy as np
import config as C


@dataclass
class Table:
    X: np.ndarray
    y: np.ndarray
    columns: list
    classes: list
    digest: str
    row_ids: np.ndarray


def read_table():
    if C.TASK_TYPE != "classification":
        raise SystemExit("회귀 자료에는 별도 출력층과 손실이 필요합니다. 오늘은 범주형 정답을 사용하세요.")
    path = C.ROOT / C.DATA_PATH
    if not path.is_file():
        raise SystemExit(f"CSV를 찾지 못했습니다. DATA_PATH를 확인하세요. {path}")
    if path.name.lower() == "dry_bean.csv":
        from utils.handoff import verify
        verify(path)
    buf = path.read_bytes()
    try:
        rows = [r for r in csv.reader(io.StringIO(buf.decode(C.ENCODING)), strict=True) if r]
    except (UnicodeError, csv.Error, LookupError) as e:
        raise SystemExit(f"CSV 인코딩과 쉼표 형식을 확인하세요. {e}") from e
    if len(rows) < 2:
        raise SystemExit("열 이름과 데이터 행이 필요합니다.")
    header = [v.strip() for v in rows.pop(0)]
    iris = header == ["150", "4", "setosa", "versicolor", "virginica"]
    if iris:  # 제공 Iris의 첫 줄은 열 이름이 아닌 자료 설명입니다.
        header = ["sepal_length", "sepal_width", "petal_length", "petal_width", "target"]
    if len(set(header)) != len(header) or "" in header:
        raise SystemExit("빈 열 이름 또는 중복된 열 이름을 수정하세요.")
    if C.TARGET_COLUMN not in header or C.TARGET_COLUMN in C.EXCLUDE_COLUMNS:
        raise SystemExit(f"TARGET_COLUMN이 없거나 제외되었습니다. 열 목록 {header}")
    missing = set(C.EXCLUDE_COLUMNS) - set(header)
    if missing:
        raise SystemExit(f"제외할 열 이름을 확인하세요. {sorted(missing)}")
    cols = [c for c in header if c != C.TARGET_COLUMN and c not in C.EXCLUDE_COLUMNS]
    if not cols:
        raise SystemExit("정답을 제외하고 수치 입력 열이 1개 이상 필요합니다.")
    indices = [header.index(c) for c in cols]
    t = header.index(C.TARGET_COLUMN)
    values, labels = [], []
    for i, row in enumerate(rows, start=2):
        if len(row) != len(header):
            raise SystemExit(f"CSV {i}행의 열 수가 다릅니다. 쉼표, 따옴표를 확인하세요.")
        label = row[t].strip()
        if label.lower() in ("", "nan", "null", "none", "n/a"):
            raise SystemExit(f"CSV {i}행 정답이 비어 있습니다.")
        features = []
        for j in indices:
            try:
                v = float(row[j])
                if not np.isfinite(v) or abs(v) > np.finfo(np.float32).max:
                    raise ValueError()
            except ValueError:
                raise SystemExit(f"{i}행 {header[j]} 열을 확인하세요. 결측값 처리, 수치 변환 또는 열 제외가 필요합니다.")
            features.append(v)
        values.append(features)
        labels.append(label)
    keys = sorted(set(labels))
    if len(keys) < 2:
        raise SystemExit("분류에는 정답 종류가 2개 이상 필요합니다.")
    mapping = {key: j for j, key in enumerate(keys)}
    y = np.array([mapping[k] for k in labels], dtype=np.int64)
    X = np.array(values, dtype=np.float64)
    if np.bincount(y).min() < 3:
        raise SystemExit("각 분류가 세 집합에 들어가도록 자료를 더 모으세요. 연속값·고유 ID를 정답으로 지정하지 않았는지 확인하세요.")
    duplicates = len(X) - len(np.unique(X, axis=0))
    print("입력", X.shape, "중복 특징 행", duplicates, "정답별 건수", dict(zip(keys, np.bincount(y).tolist())))
    if path.name.lower() == "dry_bean.csv":
        from utils.handoff import check_table
        check_table(cols, keys, X, y, duplicates)
    if duplicates:
        print("중복은 자동 삭제하지 않습니다. 같은 관측의 복제인지 독립된 사례인지 원본에서 확인하세요.")
    if iris and keys == ["0", "1", "2"]:
        keys = ["setosa", "versicolor", "virginica"]
    return Table(X, y, cols, keys, hashlib.sha256(buf).hexdigest(), np.arange(len(y)))
