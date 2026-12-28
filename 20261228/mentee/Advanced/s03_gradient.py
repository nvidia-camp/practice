"""3교시 | python s03_gradient.py"""
import torch
from utils.core import device as selected_device
device = selected_device()

# 0차원 텐서 한 개가 학습할 숫자 하나다.
def weight(v):
    return torch.tensor(v, device=device, requires_grad=True)

x, target = 2., 1.
w1, b1 = weight(0.5), weight(0.)
w2, b2 = weight(1.5), weight(0.)
params = [w1, b1, w2, b2]

def forward():
    z = w1 * x + b1
    a = torch.relu(z)
    pred = w2 * a + b2
    # TODO 20261228-A-03-01 · 얼마나 틀렸는지 계산 [필수]
    # 할 일  pred에서 target을 뺀 차이를 제곱하고 절반을 곱해 loss에 저장하세요.
    # 힌트   제곱은 ** 2입니다. 기울기를 구할 때까지 .item()으로 숫자를 꺼내지 마세요.
    # 확인   첫 예측은 1.5, 목표는 1입니다. 손실은 0.125입니다.
    raise NotImplementedError("TODO 20261228-A-03-01 · 얼마나 틀렸는지 계산 — 이 줄 전체를 바꾸세요.")
    return z, a, pred, loss

z, a, pred, loss = forward()
print("forward", [t.item() for t in (z, a, pred, loss)])
# TODO 20261228-A-03-02 · 기울기 계산 [필수]
# 할 일  loss 텐서에서 역전파 메서드를 한 번 호출하세요.
# 힌트   .backward()는 각 파라미터의 .grad를 채웁니다. 반환값을 loss에 넣지 마세요.
# 확인   w1의 기울기는 1.5입니다. 아래의 작은 수 변화로 구한 값과 비교하세요.
raise NotImplementedError("TODO 20261228-A-03-02 · 기울기 계산 — 이 줄 전체를 바꾸세요.")
print("grad", [p.grad.item() for p in params])

# 손실의 기울기를 아주 작은 차이로 검산한다.
eps = 0.001
def probe(v):
    return 0.5 * (1.5 * max(0., v * x) - target) ** 2

slope = (probe(0.5 + eps) - probe(0.5 - eps)) / (2 * eps)
print("finite difference", round(slope, 4))

# 네 숫자를 같은 시점의 기울기로 한 번씩 바꾼다.
lr = 0.1
with torch.no_grad():
    for p in params:
        # TODO 20261228-A-03-03 · 경사하강 한 걸음 [필수]
        # 할 일  반복문 안에서 현재 p에서 학습률 lr과 p.grad의 곱을 빼서 p 자체를 갱신하세요.
        # 힌트   제자리 뺄셈 연산자 -=를 사용합니다. no_grad 문맥과 다음 줄은 유지하세요.
        # 확인   lr이 0.1일 때 첫 가중치는 0.35, 갱신 뒤 손실은 약 0.010332입니다.
        raise NotImplementedError("TODO 20261228-A-03-03 · 경사하강 한 걸음 — 이 줄 전체를 바꾸세요.")
        p.grad = None
    z, a, pred, loss = forward()
print("updated", [round(p.item(), 4) for p in params])
print("after", round(pred.item(), 5), round(loss.item(), 6))

# 세 클래스 분류에서 점수에 대한 손실의 기울기
logits = torch.tensor([[2., 1., 0.]], device=device, requires_grad=True)
y = torch.tensor([1], device=device, dtype=torch.long)
ce = torch.nn.CrossEntropyLoss()(logits, y)
ce.backward()
print("prob", [round(v, 4) for v in logits.softmax(1)[0].tolist()])
print("CE", round(ce.item(), 4))
print("dlogits", [round(v, 4) for v in logits.grad[0].tolist()])
