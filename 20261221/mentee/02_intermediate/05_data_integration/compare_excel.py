"""같은 측정값의 CSV/XLSX 표현 비교. 독립 관측으로 합치지 않습니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import numpy as np
from common.loaders import load_iris, load_excel
from common.config import MEAS, SPECIES, output, write_json, sha256, IRIS, XLSX


def compare_excel(out):
    iris, excel = load_iris(), load_excel()
    same_shape = iris.shape == excel.shape
    same_values = same_shape and np.allclose(
        iris[MEAS].to_numpy(dtype=float), excel[MEAS].to_numpy(dtype=float), rtol=0, atol=1e-12
    )
    same_labels = same_shape and iris.target.map(SPECIES).tolist() == excel.species.tolist()
    result = {
        "csv_rows": len(iris),
        "xlsx_rows": len(excel),
        "same_measurements": bool(same_values),
        "same_labels": bool(same_labels),
        "csv_sha256": sha256(IRIS),
        "xlsx_sha256": sha256(XLSX),
        "decision": "same_observations_do_not_concat"
        if same_values and same_labels
        else "review_required",
    }
    write_json(out / "excel_comparison.json", result)
    print(result)
    return result


if __name__ == "__main__":
    compare_excel(output(5))
