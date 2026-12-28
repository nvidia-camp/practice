"""4교시 · 표를 나누고 훈련 행에만 전처리 기준을 맞춥니다."""
import numpy as np
import torch
from torch.utils.data import Dataset
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score

import config as C
from utils.data_validator import read_table
from utils.data_loader import split_rows, batches, macro
from utils.core import write_json, save_csv


class Rows(Dataset):
    def __init__(self, x, y):
        self.x = torch.tensor(x, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        # 해설 20261228-A-04-01 · 한 콩과 정답 묶기 [필수]
        # 원리   정답이 다른 행과 섞이면 우연한 규칙을 학습합니다. Dataset이 쌍을 만들고 DataLoader가 인덱스를 섞으므로 짝이 유지됩니다.
        # 지도   return 뒤에 두 값을 쉼표로 구분합니다. 양쪽 모두 같은 인덱스 [i]를 사용하세요.
        # 확인   Dry Bean 하나는 길이 16인 실수 벡터와 정답 번호 한 개입니다.
        return self.x[i], self.y[i]


def prepare():
    d = read_table()
    train, val, test = split_rows(d)
    # 해설 20261228-A-04-02 · 훈련 자료로 기준 정하기 [필수]
    # 원리   표준화의 평균과 표준편차도 데이터로 정한 값입니다. 아직 보지 않기로 한 행까지 포함하면 평가 자료의 분포가 전처리에 미리 반영됩니다.
    # 지도   train은 행 번호의 배열입니다. 대괄호 한 쌍으로 여러 행을 선택할 수 있습니다.
    # 확인   Dry Bean의 base는 [8125, 16]입니다. 검증과 시험 행은 포함하지 않습니다.
    base = d.X[train]
    scaler = StandardScaler().fit(base)
    return d, train, val, test, scaler


def datasets(pack, scaled=True):
    d, train, val, _, scaler = pack
    def select(ids):
        x = d.X[ids]
        if scaled:
            x = scaler.transform(x)
        return Rows(x, d.y[ids])
    return select(train), select(val)


def baseline(pack):
    # 신경망과 같은 훈련·검증 행을 사용해야 비교가 공정합니다.
    d, train, val, _, scaler = pack
    x_train = scaler.transform(d.X[train])
    y_train = d.y[train]
    model = LogisticRegression(max_iter=2000)
    # 해설 20261228-A-04-03 · 기준 분류기 학습 [필수]
    # 원리   기준 모델은 추가 복잡성이 가져오는 이득을 가늠할 출발점입니다. 신경망과 같은 분할을 사용해야 학습 자료의 차이가 결과를 설명하는 일을 줄일 수 있습니다.
    # 지도   학습한 model을 다음 줄에서 사용합니다. 검증 행은 학습에 넣지 않습니다.
    # 확인   기준 모델의 검증 Macro F1을 기록하세요. 수업 사본에서는 약 0.95입니다.
    model.fit(x_train, y_train)
    pred = model.predict(scaler.transform(d.X[val]))
    return model, float(accuracy_score(d.y[val], pred)), macro(d.y[val], pred, len(d.classes))


if __name__ == "__main__":
    pack = prepare()
    d, tr, va, te, sc = pack
    train, valid = datasets(pack)
    print("첫 행의 입력과 정답", train[0])
    print("분할", len(tr), len(va), len(te))
    sizes = [len(y) for x, y in batches(train, C.BATCH_SIZE, C.SEED)]
    print("배치 크기", sizes, "마지막 입력", (sizes[-1], len(d.columns)))
    _, acc, f1 = baseline(pack)
    print(f"로지스틱 회귀 검증 정확도 {acc:.2%}  Macro F1 {f1:.4f}")
    write_json("data_check.json", dict(features=d.columns, classes=d.classes, sha256=d.digest,
               split=[len(tr), len(va), len(te)], batch_sizes=sizes, ml_acc=acc, ml_f1=f1))
    save_csv("split.csv", [dict(row_id=int(i), split=name)
             for name, ids in [("train", tr), ("valid", va), ("test", te)] for i in ids])
