"""1교시 | python s01_neuron.py"""
import torch

from utils.core import device as selected_device
device = selected_device()
print("장치", device)

# 입력 하나에 두 개의 측정값이 있다.
x = torch.tensor([2., 1.], device=device)
w = torch.tensor([0.5, -1.], device=device)
b = torch.tensor(0.25, device=device)
parts = x * w                   # 같은 위치끼리 곱한다.
# TODO 20261228-B-01-01 · 한 뉴런의 가중합 [필수]
# 할 일  parts의 원소를 모두 더하고 편향 b를 한 번 더해 z에 저장하세요.
# 힌트   텐서의 .sum()은 여러 칸을 한 숫자로 합칩니다. parts는 이미 x와 w를 곱한 값입니다.
# 확인   1과 −1이 상쇄되어 z는 0.25입니다. b를 두 번 더하지 마세요.
raise NotImplementedError("TODO 20261228-B-01-01 · 한 뉴런의 가중합 — 이 줄 전체를 바꾸세요.")
a = torch.relu(z)
print("parts", parts.tolist())
print("z, a", z.item(), a.item())

# 입력 두 개와 동일한 뉴런 한 개
X = torch.stack([x, torch.tensor([1., 2.], device=device)])
Z = X @ w + b
A = torch.relu(Z)
print("shapes", list(X.shape), list(w.shape))
print("Z", Z.tolist(), "A", A.tolist())
