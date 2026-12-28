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
# TODO 20261228-A-01-01 · 한 뉴런의 가중합 [필수]
# 할 일  parts의 원소를 모두 더하고 편향 b를 한 번 더해 z에 저장하세요.
# 힌트   텐서의 .sum()은 여러 칸을 한 숫자로 합칩니다. parts는 이미 x와 w를 곱한 값입니다.
# 확인   1과 −1이 상쇄되어 z는 0.25입니다. b를 두 번 더하지 마세요.
raise NotImplementedError("TODO 20261228-A-01-01 · 한 뉴런의 가중합 — 이 줄 전체를 바꾸세요.")
# TODO 20261228-A-01-02 · 음수만 가리기 [필수]
# 할 일  z에 torch.relu를 적용한 결과를 a에 저장하세요.
# 힌트   양수는 통과하고 0 이하는 0이 됩니다. z도 그대로 남겨 두세요.
# 확인   기본값에서 a는 0.25입니다. 첫 가중치를 0.2로 바꿨을 때는 0입니다.
raise NotImplementedError("TODO 20261228-A-01-02 · 음수만 가리기 — 이 줄 전체를 바꾸세요.")
print("parts", parts.tolist())
print("z, a", z.item(), a.item())

# 입력 두 개와 동일한 뉴런 한 개
X = torch.stack([x, torch.tensor([1., 2.], device=device)])
# TODO 20261228-A-01-03 · 두 사례를 한 번에 계산 [필수]
# 할 일  X의 각 행과 w를 내적하고 b를 더해 대문자 Z에 저장하세요.
# 힌트   @는 행마다 곱한 뒤 합칩니다. 편향 하나가 두 행에 같은 크기로 더해집니다.
# 확인   Z는 길이 2입니다. 기본값은 0.25와 −1.25입니다.
raise NotImplementedError("TODO 20261228-A-01-03 · 두 사례를 한 번에 계산 — 이 줄 전체를 바꾸세요.")
A = torch.relu(Z)
print("shapes", list(X.shape), list(w.shape))
print("Z", Z.tolist(), "A", A.tolist())
