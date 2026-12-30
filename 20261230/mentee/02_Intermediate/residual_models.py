# 6교시 · 기본 표·사진 모델의 신경망 구조 정의  |  수강생 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentee/02_Intermediate"
# 6교시 과제를 저장하고 동봉한 기본 설정에서 실행하세요. ai_core.py가 이 파일의 표·사진 모델을 만듭니다.
# python assets.py
# python ai_core.py
# python inspect_models.py
# 개인 설정을 사용 중이라면 현재 연결된 모델에 따라 불러오는 구조가 달라집니다.

"""12월 28일과 29일 수업에서 학습한 잔차망의 구조. 이 파일은 가중치를 학습하지 않습니다.

표 모델은 입력 특징에 수정량을 더하고, 사진 모델은 각 화소 위치의 특징에 수정량을 더합니다.
저장할 때의 층 이름, 순서와 너비를 지켜야 학습한 가중치와 정규화 통계를 복원할 수 있습니다.
"""
import torch
from torch import nn


class TableBlock(nn.Module):
    """32개 특징을 width개로 압축한 뒤 다시 32개로 넓혀 입력과 더합니다."""
    def __init__(self, width):
        super().__init__()
        self.down = nn.Sequential(nn.Linear(32, width), nn.BatchNorm1d(width),
                                  nn.ReLU(), nn.Dropout(0.2))
        self.up = nn.Linear(width, 32)

    def forward(self, x):
        # 덧셈 직전에는 음수도 남겨야 특정 특징의 값을 줄일 수 있습니다.
        return torch.relu(x + self.up(self.down(x)))


class MyNet(nn.Module):
    """Day06의 B 모델. 두 블록은 각각 독립된 파라미터와 BatchNorm 통계를 가집니다."""
    def __init__(self, inputs, classes, width):
        super().__init__()
        if type(width) is not int or width not in (8, 16):
            raise ValueError("MyNet_B의 내부 너비는 8 또는 16입니다.")
        self.stem = nn.Sequential(nn.Linear(inputs, 32), nn.ReLU())
        self.blocks = nn.Sequential(TableBlock(width), TableBlock(width))
        self.head = nn.Sequential(nn.Linear(32, 16), nn.ReLU(), nn.Linear(16, classes))

    def forward(self, x):
        return self.head(self.blocks(self.stem(x)))


def project_table(ck):
    """첫 DNN의 state와 구분하여 7교시에 저장한 잔차망 B만 꺼냅니다."""
    own = ck.get("project")
    if not isinstance(own, dict) or own.get("blocks") != 2:
        raise ValueError("12/28 잔차망 B가 없습니다. connect_project.py --bundled --save 또는 --legacy --save를 사용하세요.")
    net = MyNet(len(ck["columns"]), len(ck["classes"]), own["width"])
    net.load_state_dict(own["state"], strict=True)
    if sum(p.numel() for p in net.parameters()) != own["params"]:
        raise ValueError("잔차망 B의 구조와 저장한 파라미터 수가 다릅니다.")
    # 추론에서는 가림을 끄고 학습 당시 누적한 평균과 분산을 사용합니다.
    return net.eval()


class Residual(nn.Module):
    """두 번의 3×3 합성곱은 크기와 채널 수를 유지합니다."""
    def __init__(self, channels):
        super().__init__()
        c = channels
        self.main = nn.Sequential(
            nn.Conv2d(c, c, 3, padding=1, bias=False), nn.BatchNorm2d(c), nn.ReLU(),
            nn.Conv2d(c, c, 3, padding=1, bias=False), nn.BatchNorm2d(c),
        )

    def forward(self, x):
        return torch.relu(x + self.main(x))


def transition(c):
    # 높이·너비는 절반, 채널은 두 배가 됩니다. 다음 블록의 입력 채널도 바뀝니다.
    return [nn.Conv2d(c, 2*c, 3, stride=2, padding=1, bias=False), nn.BatchNorm2d(2*c), nn.ReLU()]


def build_cnn(k, width):
    """MyCNN_v4의 15개 층을 저장 순서대로 연결합니다. 224 → 112 → 56 → 28 → 14 → 1."""
    if type(width) is not int or width not in (16, 24):
        raise ValueError("MyCNN_v4의 첫 채널 수는 16 또는 24입니다.")
    w = width
    return nn.Sequential(
        nn.Conv2d(3, w, 3, stride=2, padding=1, bias=False),
        nn.BatchNorm2d(w), nn.ReLU(), nn.MaxPool2d(2, stride=2),
        Residual(w), *transition(w), Residual(2*w), *transition(2*w),
        nn.AdaptiveAvgPool2d(1), nn.Flatten(1), nn.Linear(4*w, k),
    )
