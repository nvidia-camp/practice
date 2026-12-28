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
# 해설 20261228-A-01-01 · 한 뉴런의 가중합 [필수]
# 원리   가중치는 단서마다 영향의 크기와 방향을 정하고, 편향은 모든 입력에 공통으로 작용하는 기준입니다. 합이 0일 때 남는 값으로 편향의 역할을 분리해 볼 수 있습니다.
# 지도   텐서의 .sum()은 여러 칸을 한 숫자로 합칩니다. parts는 이미 x와 w를 곱한 값입니다.
# 확인   1과 −1이 상쇄되어 z는 0.25입니다. b를 두 번 더하지 마세요.
z = parts.sum() + b
# 해설 20261228-A-01-02 · 음수만 가리기 [필수]
# 원리   비선형 함수가 들어가면 어떤 입력에서는 뉴런이 켜지고 다른 입력에서는 꺼집니다. 서로 다른 영역에 다른 계산을 적용할 수 있는 출발점입니다.
# 지도   양수는 통과하고 0 이하는 0이 됩니다. z도 그대로 남겨 두세요.
# 확인   기본값에서 a는 0.25입니다. 첫 가중치를 0.2로 바꿨을 때는 0입니다.
a = torch.relu(z)
print("parts", parts.tolist())
print("z, a", z.item(), a.item())

# 입력 두 개와 동일한 뉴런 한 개
X = torch.stack([x, torch.tensor([1., 2.], device=device)])
# 해설 20261228-A-01-03 · 두 사례를 한 번에 계산 [필수]
# 원리   사례를 여러 개 묶어도 뉴런의 가중치는 하나입니다. 행마다 따로 처리한 결과와 같은지 대조하면 배치 축과 특징 축을 구분할 수 있습니다.
# 지도   @는 행마다 곱한 뒤 합칩니다. 편향 하나가 두 행에 같은 크기로 더해집니다.
# 확인   Z는 길이 2입니다. 기본값은 0.25와 −1.25입니다.
Z = X @ w + b
A = torch.relu(Z)
print("shapes", list(X.shape), list(w.shape))
print("Z", Z.tolist(), "A", A.tolist())
