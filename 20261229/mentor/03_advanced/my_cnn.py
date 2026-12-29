"""7교시 · Advanced · 71쪽. 두 개의 잔차 블록을 연결해 직접 훈련할 CNN을 만듭니다.

① WIDTH를 16 또는 24로 선택합니다. ② python vision.py design으로 두 크기를 검산합니다.
③ python vision.py project로 학습합니다. 비교·평가까지 같은 설정을 유지하세요.
"""

import torch
from torch import nn

WIDTH = 16
ARCHITECTURE = "MyCNN_v4"
BLOCKS = 2


class Residual(nn.Module):
    """공간 크기와 채널 수를 유지하는 한 개의 잔차 블록입니다."""

    def __init__(self, c):
        super().__init__()
        # 해설 20261229-A-07-05 · 잔차 블록의 수정 경로 만들기 [필수]
        # 이유　두 경로의 같은 위치를 더하려면 높이와 너비가 보존돼야 합니다. 마지막 정규화에서 나온 음수는 입력의
        # 　　　일부 특징을 약하게 만들 수 있습니다.
        # 사용법　padding=1로 3×3 필터가 양쪽 경계를 지나면서 줄이는 두 칸을 보완합니다.
        # 　　　BatchNorm2d(c)가 채널별 이동량을 학습하므로 직전 합성곱의 편향은 생략합니다.
        # 확인　입력과 self.main의 출력은 모두 [B,c,H,W]입니다. 수정량 Δ는 음수도 될 수 있습니다.
        self.main = nn.Sequential(
            nn.Conv2d(c, c, 3, stride=1, padding=1, bias=False),
            nn.BatchNorm2d(c),
            nn.ReLU(),
            nn.Conv2d(c, c, 3, stride=1, padding=1, bias=False),
            nn.BatchNorm2d(c),
        )

    def forward(self, x):
        delta = self.main(x)
        # 해설 20261229-A-07-06 · 입력과 수정량을 더한 뒤 활성화하기 [필수]
        # 이유　처음 입력을 우회 경로로 남겨 두면 합성곱은 입력에 얼마를 더하거나 뺄지 학습합니다. 덧셈 뒤에
        # 　　　ReLU를 두어 음수 수정량도 더해질 수 있게 합니다.
        # 사용법　더하기 전에 수정량만 ReLU에 넣으면 음수 보정이 사라집니다. 원소별 덧셈을 하므로 채널 수가 늘지
        # 　　　않습니다.
        # 확인　한 위치에서 x가 3이고 delta가 −1이면 결과는 2입니다. delta가 −5이면 결과는
        # 　　　0입니다.
        return torch.relu(x + delta)


def transition(c):
    """채널 수를 두 배로 늘리고 짝수인 한 변을 절반으로 줄일 층을 만듭니다."""
    # 해설 20261229-A-07-07 · 전환 구간에서 폭과 해상도 바꾸기 [필수]
    # 이유　같은 모양끼리 더하는 잔차 블록과 모양이 달라지는 구간을 나누면 우회 경로에 추가 합성곱이 필요
    # 　　　없습니다.
    # 사용법　출력의 한 변은 ⌊(H+2−3)/2⌋+1입니다. 정규화의 num_features는 전환 뒤의 채널
    # 　　　수입니다. 호출할 때마다 새 층을 만들어 가중치를 독립적으로 학습합니다.
    # 확인　첫 전환은 [B,w,56,56]을 [B,2w,28,28]로, 다음 전환은 [B,2w,28,28]을
    # 　　　[B,4w,14,14]로 바꿉니다.
    return [
        nn.Conv2d(c, 2 * c, 3, stride=2, padding=1, bias=False),
        nn.BatchNorm2d(2 * c),
        nn.ReLU(),
    ]


def build(k=10, width=None):
    """학습 때는 선택한 WIDTH, 복원할 때는 저장한 width로 같은 구조를 만듭니다."""
    w = WIDTH if width is None else width
    if type(w) is not int or w not in (16, 24):
        raise ValueError("my_cnn.py의 WIDTH에는 정수 16 또는 24를 입력하세요.")
    if type(k) is not int or k < 2:
        raise ValueError("분류할 종류 수 k는 2 이상의 정수여야 합니다.")

    layers = []
    # 해설 20261229-A-07-08 · 이미지를 첫 특징 맵으로 변환하기 [필수]
    # 이유　입구에서 공간 크기를 먼저 줄이면 같은 너비의 특징 맵을 두 번 합성곱하는 첫 잔차 블록의 메모리
    # 　　　부담이 줄어듭니다.
    # 사용법　첫 합성곱과 풀링이 한 변을 각각 절반으로 줄입니다. layers.extend는 층을 하나씩 리스트에
    # 　　　추가하고 마지막 nn.Sequential(*layers)가 이 순서대로 실행합니다.
    # 확인　한 변은 224 → 112 → 56, 또는 128 → 64 → 32가 됩니다. 채널은 두 경우 모두
    # 　　　w입니다.
    layers.extend([
        nn.Conv2d(3, w, 3, stride=2, padding=1, bias=False),
        nn.BatchNorm2d(w),
        nn.ReLU(),
        nn.MaxPool2d(2, stride=2),
    ])

    # 해설 20261229-A-07-09 · 두 잔차 블록과 두 전환 연결하기 [필수]
    # 이유　56×56과 28×28에서 각각 다른 특징을 보정합니다. 전환한 뒤에는 출력 채널 수에 맞춰 새
    # 　　　블록을 만들어야 합니다.
    # 사용법　첫 블록에 w를, 두 번째 블록에 2*w를 전달하세요. append는 모듈 하나를 등록할 위치를
    # 　　　만들고 extend는 전환 층들을 현재 순서 뒤에 풀어 놓습니다.
    # 확인　입력이 224이면 잔차 블록의 한 변은 각각 56과 28입니다. 마지막 전환의 출력은
    # 　　　[B,4w,14,14]입니다.
    layers.append(Residual(w))
    layers.extend(transition(w))
    layers.append(Residual(2 * w))
    layers.extend(transition(2 * w))

    # 해설 20261229-A-07-10 · 공간 평균에서 분류 점수까지 연결하기 [필수]
    # 이유　가로와 세로의 평균을 채널별로 내면 입력 크기가 달라도 선형층의 입력 수가 일정합니다. 수업의
    # 　　　CrossEntropyLoss는 확률 변환 전 점수를 받습니다.
    # 사용법　Flatten(1)은 0번 배치 축을 보존합니다. Linear는 기본 편향을 포함해
    # 　　　(4*w+1)*k개의 파라미터를 갖습니다. k를 10으로 고정하면 개인 자료의 범주 수에 대응할 수
    # 　　　없습니다.
    # 확인　128, 224 두 입력 모두 결과는 [B,k]입니다. 10종에 w가 16이면 입력 특징 64개,
    # 　　　24이면 96개를 사용합니다.
    layers.extend([
        nn.AdaptiveAvgPool2d(1),
        nn.Flatten(1),
        nn.Linear(4 * w, k),
    ])
    return nn.Sequential(*layers)


def _check_add(block):
    # 작은 별도 블록에서 정규화의 스케일을 0으로 만들어 수정량을 일정하게 고정합니다.
    # 음수 수정량이 사라지지 않는지, 합이 음수이면 0이 되는지 따로 확인합니다.
    block.eval()
    x = torch.full((1, 1, 2, 2), 3.0)
    with torch.no_grad():
        block.main[-1].weight.zero_()
        for change, target in [(-1.0, 2.0), (-5.0, 0.0)]:
            block.main[-1].bias.fill_(change)
            torch.testing.assert_close(
                block(x.clone()), torch.full_like(x, target),
                msg="수정량의 부호와 ReLU를 적용하는 순서를 확인하세요.",
            )


def design():
    """실습 사진이나 가중치 파일을 쓰지 않고 CPU에서 모양과 기울기를 검사합니다."""
    # 실제 학습에 쓸 난수 순서를 유지합니다. 검산용 네트워크는 따로 만들어 버립니다.
    with torch.random.fork_rng(devices=[]), torch.enable_grad():
        torch.random.default_generator.manual_seed(42)
        w, k = WIDTH, 10
        model = build(k)
        if len(model) != 15 or not all(isinstance(model[i], Residual) for i in (4, 8)):
            raise ValueError("입구 4개 층과 두 잔차 블록의 위치, 전환 층의 추가 방법을 확인하세요.")
        _check_add(Residual(1))
        count = sum(p.numel() for p in model.parameters() if p.requires_grad)
        expected = 180 * w ** 2 + (53 + 4 * k) * w + k
        if count != expected:
            raise ValueError(f"학습 파라미터 {count:,}개 · 예상 {expected:,}개. 합성곱 편향과 채널 수를 확인하세요.")
        print(ARCHITECTURE, "폭", w, "잔차 블록", BLOCKS, "학습 파라미터", f"{count:,}개")
        # 서로 다른 배치 크기로 검사하여 배치 축을 고정하거나 없앤 경우를 찾습니다.
        for batch, side in ((2, 128), (1, 224)):
            z = torch.randn(batch, 3, side, side)
            print("입력", tuple(z.shape))
            expected_shape = {
                0: (batch, w, side // 2, side // 2),
                3: (batch, w, side // 4, side // 4),
                4: (batch, w, side // 4, side // 4),
                7: (batch, 2*w, side // 8, side // 8),
                8: (batch, 2*w, side // 8, side // 8),
                11: (batch, 4*w, side // 16, side // 16),
                13: (batch, 4*w),
                14: (batch, k),
            }
            model.zero_grad(set_to_none=True)
            for i, layer in enumerate(model):
                z = layer(z)
                if i in expected_shape:
                    if tuple(z.shape) != expected_shape[i]:
                        raise ValueError(f"{i}번 층의 출력 {tuple(z.shape)} · 예상 {expected_shape[i]}")
                    if i in (4, 8, 11, 14):
                        print(" ", i, layer.__class__.__name__, tuple(z.shape))
            loss = nn.functional.cross_entropy(z, torch.arange(batch))
            loss.backward()
            for name, param in model.named_parameters():
                if param.grad is None or not torch.isfinite(param.grad).all():
                    raise ValueError(f"{name}의 기울기 누락 또는 비정상 값. 층 연결을 확인하세요.")
            for i in (4, 8):
                if not model[i].main[0].weight.grad.abs().sum().item():
                    raise ValueError(f"{i}번 잔차 블록의 수정 경로에 기울기가 전달되지 않았습니다.")
        print("두 입력 크기 · 잔차 덧셈 · 기울기 검사 통과")
        return count


if __name__ == "__main__":
    from vision import main

    main(["design"])
