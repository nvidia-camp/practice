"""Dry Bean · 3교시. 실행은 난이도 폴더의 dry_bean.py에서 합니다."""


def mark_duplicates(frame):
    # 해설 20261221-A-03-06 · 식별자를 제외하고 동일한 원본 행과 초과분 구분 [필수]
    # 1. sample_id는 행마다 다르므로 비교에 넣으면 동일값을 놓칩니다. 입력은 식별자를 붙이기 전의 17열입니다.
    # 2. keep=False는 첫 행까지 모두 표시합니다. keep='first'는 첫 행을 제외한 나머지만 표시합니다.
    # 3. 불리언 합계는 True의 개수입니다. 68행을 실제로 삭제하지 않고 검토용 후보 목록만 만듭니다.
    # 확인 · True인 행은 136개, extra는 68개입니다. 세 행이 같은 경우라면 후보 3개와 초과 2개가 됩니다.
    # BEGIN 20261221-A-03-06
    mask = frame.duplicated(keep=False)
    extra = int(frame.duplicated(keep='first').sum())
    return mask, extra
    # END 20261221-A-03-06
