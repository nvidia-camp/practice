"""중급·심화 대표 명령에 포함된 필수 실습 · Excel 사전의 자동 항목을 새 사본에 반영합니다. 직접 작성본을 덮어쓰지 않습니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


from openpyxl import load_workbook
from copy import copy
from common.config import ROOT, logical_path


def export_auto(df, info, path):
    wb = load_workbook(ROOT / "reports/data_dictionary.xlsx")
    ws = wb.worksheets[0]
    # 기존 양식의 자동 영역(A:C)만 사용. 다른 데이터도 실제 필드 목록으로 작성합니다.
    # 기존 하단 설명·병합 셀과 충돌하지 않도록 새 자동 정보 Sheet를 사용합니다.
    if "자동 추출" in wb.sheetnames:
        del wb["자동 추출"]
    auto = wb.create_sheet("자동 추출")
    auto.append(["필드명", "현재 dtype", "결측 수"])
    for c in df.columns:
        # TODO 20261221-A-01-07 · 반복문에서 현재 열 c의 이름, 현재 자료형, 결측 수를 이 순서로 구하세요. [필수]
        # 수행 · 앞의 두 항목은 문자열, 결측 수는 정수로 만들어 auto 시트에 한 행씩 추가하세요.
        # 확인 · 대표 명령의 필수 단계입니다. Iris의 자동 추출 시트에는 제목 1행과 필드 5행이 생깁니다.
        # BEGIN 20261221-A-01-07
        raise NotImplementedError("20261221-A-01-07 · 이 줄을 구현 코드로 교체하세요.")
        # END 20261221-A-01-07
    for cell in auto[1]:
        cell.font = copy(ws["A8"].font)
        cell.fill = copy(ws["A8"].fill)
    auto.column_dimensions["A"].width = 36
    auto.column_dimensions["B"].width = 20
    auto.column_dimensions["C"].width = 14
    auto.freeze_panes = "A2"
    auto["E1"] = "자동 추출 정보만 참고. 작성 양식의 의미/단위/제약은 담당자가 검토합니다."
    auto["E2"] = info["source"]
    auto["E3"] = info["source_sha256"]
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    print("자동 정보 사본:", logical_path(path))
