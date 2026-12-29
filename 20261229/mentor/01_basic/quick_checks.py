"""5·8교시의 자주 발생하는 실수를 점검합니다. 실제 훈련 데이터나 시험 결과는 사용하지 않습니다."""

import math
import torch


def check_step(step):
    # 임시 CPU 모델만 사용합니다. 이 검사가 실제 모델의 초기 가중치나 사진 순서를 바꾸지 않습니다.
    with torch.random.fork_rng(devices=[]):
        net = torch.nn.Sequential(torch.nn.Flatten(1), torch.nn.Linear(12, 2))
        with torch.no_grad():
            net[1].weight.zero_()
            net[1].bias.copy_(torch.tensor([1.0, -1.0]))
        optimizer = torch.optim.AdamW(net.parameters(), lr=0.001, weight_decay=0.0)
        x = torch.arange(36, dtype=torch.float32).view(3, 3, 2, 2) / 36
        y = torch.tensor([1, 1, 0])
        try:
            loss, correct = step(net, optimizer, x, y)
        except Exception as exc:
            raise ValueError("20261229-B-05-01 및 20261229-B-05-02 실행 실패. 원점수, 손실과 갱신 순서를 확인하세요.") from exc
        expected_loss = math.log1p(math.exp(-2)) + 4 / 3
        if not math.isclose(float(loss), expected_loss, abs_tol=1e-5) or correct != 1:
            raise ValueError("20261229-B-05-01에서 원점수와 정답 번호의 순서, Softmax 중복 여부를 확인하세요.")
        weight = net[1].weight
        updates = optimizer.state.get(weight, {}).get("step", 0)
        if int(updates) != 1 or not torch.isfinite(weight).all() or not weight.any():
            raise ValueError("20261229-B-05-02에서 기울기를 구한 뒤 optimizer.step()을 한 번 호출하세요.")
    print("5교시 간이 검사 통과 · 손실과 첫 가중치 갱신")


def check_analysis(module):
    # 검증 점수 동점, 예측 수 0인 열, 행과 열의 구별을 작은 정수 예시로 검사합니다.
    rows = [
        {"run": "A", "val_f1": 0.7, "val_loss": 0.1},
        {"run": "B", "val_f1": 0.9, "val_loss": 0.4},
        {"run": "C", "val_f1": 0.9, "val_loss": 0.2},
        {"run": "D", "val_f1": 0.9, "val_loss": 0.2},
    ]
    expected_best = rows[2].copy()
    if module.pick(rows) != expected_best:
        raise ValueError("8교시 pick에서 F1과 손실의 정렬 방향, 동점 처리와 반환값을 확인하세요.")
    cm = torch.tensor([[3, 1, 0], [2, 4, 0], [1, 0, 0]])
    total, precision, recall = module.analyze(cm)
    if total != 7:
        raise ValueError("20261229-B-08-02에서 혼동행렬 대각선 합을 다시 계산하세요.")
    for name, values, expected in [
        ("정밀도", precision, [0.5, 0.8, 0.0]),
        ("재현율", recall, [0.75, 4 / 6, 0.0]),
    ]:
        values = torch.as_tensor(values, dtype=torch.float32)
        if values.shape != (3,) or not torch.allclose(values, torch.tensor(expected)):
            raise ValueError(f"{name}의 분모가 맞는지, 0으로 나누는 경우를 처리했는지 확인하세요.")
    print("8교시 간이 검사 통과 · 후보 선택과 혼동행렬")

