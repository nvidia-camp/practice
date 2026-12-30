# 6교시 선택 · Basic 이전 모델을 복원할 때 쓰는 구조  |  수강생 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentee/02_Intermediate"
# 6교시 과제를 마친 뒤 아래 명령으로 이전 표 모델을 검사합니다. 이 파일은 ai_core.py가 불러옵니다.
# 이 파일을 확인하려면 01_Basic의 이전 표 모델을 지정하세요. 현재 난이도 폴더에서 실행합니다.
# python connect_project.py "../../models/table/01_Basic" --selected
# 다른 난이도 모델의 일회성 검사입니다. --save는 생략합니다.
# 가중치에 기록된 level이 basic일 때 이 구조를 사용합니다. 기본 잔차망은 residual_models.py에 있습니다.

"""12/28 s05_model과 12/29 s04_model의 추론용 구조를 가져왔습니다."""
import torch
from torch import nn

class Model(nn.Module):
    def __init__(self, n_inputs, n_classes, drop=0.0):
        super().__init__()
        self.fc1 = nn.Linear(n_inputs, 32)
        self.fc2 = nn.Linear(32, 16)
        self.head = nn.Linear(16, n_classes)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(drop)  # 기본 0. 7교시 한 조건에서만 확률을 높입니다.

    def forward(self, x):
        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        return self.head(self.dropout(x))  # 분류 점수를 그대로 반환합니다.



def head(channels, k):
    return nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(1), nn.Linear(channels, k))


def basic(k):
    layers = [nn.Conv2d(3, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2)]
    layers.extend(
        [
            nn.Conv2d(32, 64, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Dropout(0.2),
            head(64, k),
        ]
    )
    return nn.Sequential(*layers)


build = basic
