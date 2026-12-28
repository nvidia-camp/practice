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
    # 해설 20261228-A-03-01 · 얼마나 틀렸는지 계산 [필수]
    # 원리   제곱하면 부호에 상관없이 오차가 커질수록 벌점이 커집니다. 절반을 곱한 덕분에 예측에 대한 손실의 기울기가 예측과 목표의 차이가 됩니다.
    # 지도   제곱은 ** 2입니다. 기울기를 구할 때까지 .item()으로 숫자를 꺼내지 마세요.
    # 확인   첫 예측은 1.5, 목표는 1입니다. 손실은 0.125입니다.
    loss = 0.5 * (pred - target) ** 2
    return z, a, pred, loss

z, a, pred, loss = forward()
print("forward", [t.item() for t in (z, a, pred, loss)])
# 해설 20261228-A-03-02 · 기울기 계산 [필수]
# 원리   역전파는 계산에 참여한 연산을 거꾸로 따라가며 각 변수의 영향을 구합니다. 이 시점에는 기울기만 생기고 파라미터 자체는 변하지 않습니다.
# 지도   .backward()는 각 파라미터의 .grad를 채웁니다. 반환값을 loss에 넣지 마세요.
# 확인   w1의 기울기는 1.5입니다. 아래의 작은 수 변화로 구한 값과 비교하세요.
loss.backward()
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
        # 해설 20261228-A-03-03 · 경사하강 한 걸음 [필수]
        # 원리   양의 기울기는 값을 조금 올릴 때 손실이 증가한다는 뜻입니다. 기울기의 반대 방향으로 이동하는 크기를 학습률이 정합니다. 너무 멀리 가면 손실이 커질 수 있습니다.
        # 지도   제자리 뺄셈 연산자 -=를 사용합니다. no_grad 문맥과 다음 줄은 유지하세요.
        # 확인   lr이 0.1일 때 첫 가중치는 0.35, 갱신 뒤 손실은 약 0.010332입니다.
        p -= lr * p.grad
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
