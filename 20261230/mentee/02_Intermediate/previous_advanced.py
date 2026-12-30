# 6교시 선택 · Advanced 이전 모델을 복원할 때 쓰는 구조  |  수강생 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentee/02_Intermediate"
# 6교시 과제를 마친 뒤 아래 명령으로 이전 표 모델을 검사합니다. 이 파일은 ai_core.py가 불러옵니다.
# 이 파일을 확인하려면 03_Advanced의 이전 표 모델을 지정하세요. 현재 난이도 폴더에서 실행합니다.
# python connect_project.py "../../models/table/03_Advanced" --selected
# 다른 난이도 모델의 일회성 검사입니다. --save는 생략합니다.
# 가중치에 기록된 level이 advanced일 때 이 구조를 사용합니다. 기본 잔차망은 residual_models.py에 있습니다.

"""12/28 s05_model과 12/29 s04_model의 추론용 구조를 가져왔습니다."""
import torch
from torch import nn

def stage(n_in, n_out, p):
    return nn.Sequential(nn.Linear(n_in, n_out), nn.BatchNorm1d(n_out),
                         nn.ReLU(), nn.Dropout(p))


class ResidualBlock(nn.Module):
    def __init__(self):
        super().__init__()
        self.down = stage(64, 32, 0.2)
        self.up = nn.Linear(32, 64)
        self.norm = nn.BatchNorm1d(64)
        self.relu = nn.ReLU()

    def forward(self, x):
        z = self.down(x)
        delta = self.norm(self.up(z))
        return self.relu(x + delta)


class Model(nn.Module):
    def __init__(self, n_inputs, n_classes, drop=0.0):
        super().__init__()
        self.stem = stage(n_inputs, 64, 0.0)
        self.blocks = nn.Sequential(ResidualBlock(), ResidualBlock(), ResidualBlock())
        self.reduce = nn.Linear(64, 16)
        self.relu = nn.ReLU()
        self.drop = nn.Dropout(0.2)
        self.head = nn.Linear(16, n_classes)
        self.dropout = nn.Dropout(drop)  # 7교시 실험용 추가 Dropout

    def forward(self, x):
        h = self.blocks(self.stem(x))
        h = self.drop(self.relu(self.reduce(h)))
        return self.head(self.dropout(h))



def head(channels, k):
    return nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(1), nn.Linear(channels, k))


def conv_bn(a, b):
    return nn.Sequential(nn.Conv2d(a, b, 3, padding=1, bias=False), nn.BatchNorm2d(b))


class Residual(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.f = nn.Sequential(conv_bn(c, c), nn.ReLU(), conv_bn(c, c))

    def forward(self, x):
        update = self.f(x)
        assert x.shape == update.shape
        return torch.relu(x + update)


def advanced(k):
    layers = []
    a = 3
    for b in (32, 64, 128):
        layers.extend([conv_bn(a, b), nn.ReLU(), nn.MaxPool2d(2), Residual(b)])
        a = b
    return nn.Sequential(*layers, head(128, k))


build = advanced
