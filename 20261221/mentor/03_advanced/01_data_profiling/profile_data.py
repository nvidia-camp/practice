"""1교시 · 실제 원천 탐색. 실행: python 01_data_profiling/profile_data.py"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import argparse
import pandas as pd
from common.config import (
    ROOT,
    output,
    write_json,
    save_csv,
    logical_path,
    sha256,
    WINE,
    DRY_BEAN,
    XLSX,
    GEO,
)
from common.context import get_context
from common.loaders import load_table, load_iris, load_wine, load_dry_bean, load_excel, load_geo
from visualize_profile import draw_profile


def profile(df):

    # 해설 20261221-A-01-01 · 원천 표의 크기 확인 [필수]
    # 1. 처리 후 행이 늘거나 사라졌는지 비교하려면 먼저 입력 크기를 기록합니다.
    # 2. shape는 함수가 아닌 속성입니다. 두 값을 순서대로 풀면 행 수와 열 수가 됩니다.
    # 3. Iris의 첫 줄은 메타데이터입니다. 불러올 때 이 줄을 건너뛰므로 관측은 150행입니다.
    # BEGIN 20261221-A-01-01
    rows, columns = df.shape
    # END 20261221-A-01-01

    # 해설 20261221-A-01-02 · 전체 결측 셀 집계 [필수]
    # 1. 어느 열이 비었든 원천 전체에서 빠진 값의 규모를 먼저 파악합니다.
    # 2. isna로 셀마다 참·거짓을 표시합니다. 첫 sum은 열별 합, 두 번째 sum은 전체 합을 구합니다.
    # 3. int로 바꾸면 JSON에 그대로 기록할 수 있습니다. 결측 행 수와 결측 셀 수를 구분하세요.
    # BEGIN 20261221-A-01-02
    missing = int(df.isna().sum().sum())
    # END 20261221-A-01-02

    # 해설 20261221-A-01-03 · 같은 값을 가진 모든 행 찾기 [필수]
    # 1. 후보를 검토할 때는 서로 비교할 수 있도록 첫 관측도 함께 제시합니다.
    # 2. duplicated의 keep=False는 동일 그룹 전부를 표시합니다. 기본값은 첫 행을 제외합니다.
    # 3. 두 측정값이 같아도 같은 개체라는 근거는 없습니다. 이 단계에서는 행을 삭제하지 않습니다.
    # BEGIN 20261221-A-01-03
    candidates = int(df.duplicated(keep=False).sum())
    # END 20261221-A-01-03

    # 해설 20261221-A-01-04 · 자료형을 빠뜨리지 않는 열별 통계 [필수]
    # 1. 수치와 범주가 섞인 표에서는 수치만 요약하면 코드나 이름 열의 상태를 놓칩니다.
    # 2. describe의 include="all"은 모든 자료형을 포함합니다. T로 행과 열의 위치를 바꿉니다.
    # 3. 이제 dtype과 결측 수가 같은 열 이름에 맞춰 붙습니다. 적용할 수 없는 통계는 비어 있을 수 있습니다.
    # BEGIN 20261221-A-01-04
    stats = df.describe(include="all").T
    # END 20261221-A-01-04
    if list(stats.index) != list(df.columns):
        raise ValueError("모든 자료형의 열이 원래 순서대로 통계표에 있는지 확인하세요.")
    stats["dtype"] = df.dtypes.astype(str)
    stats["missing"] = df.isna().sum()

    # 해설 20261221-A-01-05 · 결측을 제외한 고유값 수 [필수]
    # 1. 범주 수가 갑자기 늘었다면 코드 오기나 허용되지 않은 라벨이 있는지 살필 수 있습니다.
    # 2. nunique는 열별 고유값 수를 돌려줍니다. dropna=True로 결측을 한 종류로 세지 않습니다.
    # 3. 열 이름이 인덱스라서 통계표와 자동 정렬됩니다. 열 위치에 기대지 않아도 됩니다.
    # BEGIN 20261221-A-01-05
    stats["unique"] = df.nunique(dropna=True)
    # END 20261221-A-01-05
    return {
        "rows": rows,
        "columns": columns,
        "missing": missing,
        "duplicate_candidates": candidates,
        "duplicate_excess": int(df.duplicated().sum()),
    }, stats.reset_index(names="column")


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "--dataset", choices=["project", "wine", "dry_bean", "excel"], default="project"
    )
    p.add_argument("--input", type=Path, help="선택: 일반 CSV/XLSX/객체 목록 JSON (탐색 전용)")
    p.add_argument("--records-key", help="선택 JSON의 레코드 배열 Key")
    p.add_argument("--column", help="그릴 수치형 열 이름")
    p.add_argument(
        "--auto-dictionary", action="store_true", help="자동 추출 정보를 별도 Excel 사본으로 생성"
    )
    args = p.parse_args()
    ctx = get_context()
    if args.input:
        source = args.input.resolve()
        df = load_table(source, records_key=args.records_key)
    elif args.dataset != "project":
        source, fn = {
            "wine": (WINE, load_wine),
            "dry_bean": (DRY_BEAN, load_dry_bean),
            "excel": (XLSX, load_excel),
        }[args.dataset]
        df = fn()
    else:
        source, df = ctx.source, ctx.raw
    if df.empty:
        raise ValueError("빈 데이터: Profiling 불가")
    info, stats = profile(df)
    info.update(source=logical_path(source), source_sha256=sha256(source))
    out = (
        output(1)
        if not args.input and args.dataset == "project"
        else output(1) / "exploration" / f"{source.stem}_{sha256(source)[:8]}"
    )
    print(df.shape)
    df.info()
    print(stats.to_string(index=False))
    print(info)
    write_json(out / "data_profile.json", info)
    save_csv(stats, out / "profile_report.csv")
    # 자율 CSV는 원래 문자열로 읽으므로 시각화할 열을 명시하거나 수치 변환 가능한 열을 선택합니다.
    col = args.column or (
        ctx.schema["analysis_column"]
        if args.dataset == "project" and not args.input
        else next((c for c in df if pd.api.types.is_numeric_dtype(df[c]) and c != "target"), None)
    )
    if col is None:
        print("수치형 열 없음: --column으로 의미 있는 수치 열을 지정하세요.")
    else:
        draw_profile(
            df,
            col,
            out / "figures",
            ctx.schema.get("label")
            if not args.input and args.dataset == "project"
            else ("target" if args.dataset == "wine" and not args.input else None),
        )
    if args.auto_dictionary:
        from dictionary_auto import export_auto

        export_auto(df, info, out / "data_dictionary_auto.xlsx")
    print("저장:", logical_path(out))


if __name__ == "__main__":
    main()
