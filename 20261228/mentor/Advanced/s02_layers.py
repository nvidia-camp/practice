"""2교시 | python s02_layers.py"""
import torch
from torch import nn

from utils.core import device as selected_device
device = selected_device()
X = torch.tensor([[0., 0.], [0., 1.], [1., 0.], [1., 1.]], device=device)
y = torch.tensor([0, 1, 1, 0], device=device)

# 두 입력이 어느 방향으로 다른지 나누어 본다.
W1 = torch.tensor([[1., -1.], [-1., 1.]], device=device)
b1 = torch.zeros(2, device=device)
W2 = torch.tensor([[1., 1.]], device=device)
b2 = torch.tensor([-0.5], device=device)
Z = X @ W1.T + b1
# 해설 20261228-A-02-01 · 두 은닉 뉴런 켜기 [필수]
# 원리   두 뉴런은 서로 반대 방향의 차이를 검출합니다. 음수를 그대로 두면 두 차이가 합쳐져 상쇄되지만 ReLU를 거치면 양의 차이 하나가 살아남습니다.
# 지도   한 행씩 반복할 필요 없이 [4, 2] 텐서 전체를 넘깁니다.
# 확인   첫 행과 마지막 행은 [0, 0]입니다. 두 값이 다르면 한 뉴런만 1입니다.
H = torch.relu(Z)
# 해설 20261228-A-02-02 · 출력층 점수 [필수]
# 원리   마지막 뉴런은 두 방향의 차이를 더해 두 스위치가 다른지 판단합니다. 편향 −0.5는 가능한 합 0과 1 사이에 결정 경계를 만듭니다.
# 지도   W2.T는 [2, 1]입니다. H의 열 수가 오른쪽 행렬의 행 수와 맞아야 합니다.
# 확인   score는 [4, 1]이고 첫 점수는 −0.5입니다. 아직 참·거짓으로 바꾸지 마세요.
score = H @ W2.T + b2
pred = (score[:, 0] > 0).long()
print("Z", Z.tolist())
print("H", H.tolist())
print("score", score[:, 0].tolist())
print("pred", pred.tolist())

# 활성화 함수를 제거하면 두 아핀 변환은 하나로 합쳐진다.
linear = Z @ W2.T + b2
# 해설 20261228-A-02-03 · 두 선형층 합치기 [필수]
# 원리   두 아핀 변환을 연속 적용하면 하나의 아핀 변환으로 정리됩니다. 이 예에서 방향이 반대인 W1의 두 행을 W2가 더하므로 입력 정보가 상쇄됩니다.
# 지도   열벡터 기준으로 먼저 작용한 W1이 오른쪽, 다음 W2가 왼쪽입니다. @를 씁니다.
# 확인   W는 [1, 2]이고 두 값 모두 0입니다. same True를 확인하세요.
W = W2 @ W1
b = W2 @ b1 + b2
merged = X @ W.T + b
print("without relu", linear[:, 0].tolist())
print("same", torch.allclose(linear, merged))

# PyTorch의 Linear와 직접 계산한 결과를 대조한다.
hidden = nn.Linear(2, 2).to(device)
with torch.no_grad():
    hidden.weight.copy_(W1)
    hidden.bias.copy_(b1)
print("linear check", torch.allclose(hidden(X), Z))
print("correct", (pred == y).sum().item())
