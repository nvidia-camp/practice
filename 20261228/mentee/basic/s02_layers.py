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
# TODO 20261228-B-02-01 · 두 은닉 뉴런 켜기 [필수]
# 할 일  네 입력의 가중합 Z에 torch.relu를 적용해 대문자 H에 저장하세요.
# 힌트   한 행씩 반복할 필요 없이 [4, 2] 텐서 전체를 넘깁니다.
# 확인   첫 행과 마지막 행은 [0, 0]입니다. 두 값이 다르면 한 뉴런만 1입니다.
raise NotImplementedError("TODO 20261228-B-02-01 · 두 은닉 뉴런 켜기 — 이 줄 전체를 바꾸세요.")
score = H @ W2.T + b2
pred = (score[:, 0] > 0).long()
print("Z", Z.tolist())
print("H", H.tolist())
print("score", score[:, 0].tolist())
print("pred", pred.tolist())

# 활성화 함수를 제거하면 두 아핀 변환은 하나로 합쳐진다.
linear = Z @ W2.T + b2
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
