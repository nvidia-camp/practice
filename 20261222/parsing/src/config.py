"""판별 기준값. docs/parsing_plan.md 4절과 같은 값을 유지한다."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT_DIR = ROOT / "data" / "input"
OUTPUT_DIR = ROOT / "data" / "output"

# 페이지 판정: 추출 글자가 이 값 이상이면 텍스트가 있는 페이지
MIN_TEXT_CHARS = 30

# 이미지 분류
DECORATION_MIN_PAGES = 5      # 같은 이미지가 이 쪽 수 이상 반복되면 장식
ICON_MAX_AREA_RATIO = 0.05    # 페이지 면적 대비 이 비율 미만이면 아이콘
CAPTION_MAX_GAP_PT = 60       # 그림 위아래 이 거리(pt) 안의 [그림 …] 텍스트를 캡션으로 연결
STRIP_TOLERANCE_PT = 2        # 띠로 잘린 이미지 조각을 합칠 때 허용하는 좌표 오차
BACKGROUND_MIN_AREA_RATIO = 0.8  # 합친 이미지가 페이지 면적의 이 비율 이상이면 배경
EDGE_BAND_MAX_HEIGHT_RATIO = 0.15  # 페이지 위·아래 끝에 붙은 전체 폭 띠는 이 높이 비율 이하면 장식

# 그림 저장 해상도
FIGURE_DPI = 200

STATUS = "review_required"
