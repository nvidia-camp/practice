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

    # TODO 20261221-A-01-01 · df의 shape에서 행과 열의 개수를 순서대로 읽으세요. [필수]
    # 수행 · 행 수를 rows, 열 수를 columns에 담아 아래 반환 사전에 연결하세요.
    # 확인 · Iris에서는 150행과 5열입니다. 이 수치를 코드에 직접 넣지 마세요.
    # BEGIN 20261221-A-01-01
    raise NotImplementedError("20261221-A-01-01 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-01-01

    # TODO 20261221-A-01-02 · df의 모든 셀에서 결측 여부를 판별해 전체 개수를 구하세요. [필수]
    # 수행 · 합계를 파이썬 정수 missing에 담으세요. 한 행에 두 칸이 비면 2건입니다.
    # 확인 · 기본 Iris는 0건입니다. 열별 결과를 따로 만드는 작업은 3교시입니다.
    # BEGIN 20261221-A-01-02
    raise NotImplementedError("20261221-A-01-02 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-01-02

    # TODO 20261221-A-01-03 · df의 모든 열이 같은 행을 묶고 각 묶음의 첫 행도 포함해 세세요. [필수]
    # 수행 · 같은 값이 두 번 이상 나온 묶음에 속한 전체 행 수를 정수 candidates에 담으세요.
    # 확인 · Iris의 후보는 2행입니다. 아래 duplicate_excess의 초과분은 1행입니다.
    # BEGIN 20261221-A-01-03
    raise NotImplementedError("20261221-A-01-03 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-01-03

    # TODO 20261221-A-01-04 · df의 수치형과 문자열 열을 모두 포함해 기초 통계를 구하세요. [필수]
    # 수행 · 원래 열 이름을 행 인덱스로, 통계 항목을 열로 배치한 표를 stats에 담으세요.
    # 확인 · 문자열 item과 수치 qty가 섞인 입력에서도 두 행이 모두 있어야 합니다.
    # BEGIN 20261221-A-01-04
    raise NotImplementedError("20261221-A-01-04 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-A-01-04
    if list(stats.index) != list(df.columns):
        raise ValueError("모든 자료형의 열이 원래 순서대로 통계표에 있는지 확인하세요.")
    stats["dtype"] = df.dtypes.astype(str)
    stats["missing"] = df.isna().sum()

    # TODO 20261221-A-01-05 · df의 각 열에서 결측을 빼고 서로 다른 값이 몇 개인지 세세요. [필수]
    # 수행 · 원래 열 이름에 맞춰 stats의 unique 열에 결과를 기록하세요.
    # 확인 · 기본 target 열은 0, 1, 2 세 종류이므로 결과가 3입니다.
    # BEGIN 20261221-A-01-05
    raise NotImplementedError("20261221-A-01-05 · 이 줄을 구현 코드로 교체하세요.")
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
