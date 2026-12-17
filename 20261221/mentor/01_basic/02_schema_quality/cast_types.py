"""18p · 변환 오류 시연 (실제 측정값과 분리된 가상 입력)."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import pandas as pd
from common.config import output, save_csv


def main():
    raw = pd.Series(["5.1", "", "bad", "0", "inf"])
    x = pd.to_numeric(raw, errors="coerce")
    failed = raw.ne("") & raw.notna() & x.isna()
    df = pd.DataFrame({"raw": raw, "parsed": x, "parse_failed": failed})
    save_csv(df, output(2) / "fixture_cast_comparison.csv")
    print(df)


if __name__ == "__main__":
    main()
