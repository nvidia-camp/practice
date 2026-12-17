"""28~29p · 같은 값은 중복 후보일 뿐, 동일 개체의 증거가 아닙니다."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def duplicates(df, columns):

    # TODO 20261221-I-03-02 · 비교에는 columns로 전달받은 원천 열만 사용하고 sample_id는 제외하세요. [필수]
    # 수행 · 같은 값이 있는 묶음의 첫 행까지 모두 True인 행별 mask를 만드세요. 실제 행 선택은 다음 줄에서 합니다.
    # 확인 · Iris에서 ID 102와 143이 모두 남아야 합니다. 원본 표를 수정하지 마세요.
    # BEGIN 20261221-I-03-02
    raise NotImplementedError("20261221-I-03-02 · 이 줄을 구현 코드로 교체하세요.")
    # END 20261221-I-03-02
    return df.loc[mask].copy()
