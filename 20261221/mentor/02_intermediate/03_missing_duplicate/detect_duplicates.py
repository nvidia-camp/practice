"""28~29p · 같은 값은 중복 후보일 뿐, 동일 개체의 증거가 아닙니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def duplicates(df, columns):

    # 해설 20261221-I-03-02 · 원천 필드 기준으로 중복 후보 표시 [필수]
    # 1. 새로 부여한 고유 ID까지 비교하면 같은 측정값을 가진 행을 찾을 수 없습니다.
    # 2. subset은 비교할 열을 한정하고 keep=False는 묶음의 모든 행을 표시합니다.
    # 3. loc으로 후보만 꺼내도 원래 ID가 남습니다. copy로 원천과 검토 표를 독립적으로 다룹니다.
    # BEGIN 20261221-I-03-02
    mask = df.duplicated(subset=columns, keep=False)
    # END 20261221-I-03-02
    return df.loc[mask].copy()
