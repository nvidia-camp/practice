"""8교시 · Advanced · 79쪽 실습. 실행 전 guides/08_복원과_평가.md를 읽으세요."""

# 검증값으로 후보를 고르고, 복원한 모델이 검증 예측을 재현한 다음 시험 결과를 읽습니다.
# 실제 호출은 pick → check_reload → analyze입니다. analyze는 예시 행렬로 먼저 점검한 뒤 시험 행렬을 받습니다.

import torch
from torch import nn


def check_reload(z, saved):
    # 해설 20261229-A-08-01 · 시험 전 복원 대조 [필수]
    # 이유　같은 검증 사진과 전처리로 복원한 모델이 동일한 클래스를 고르는지 시험 전에 확인합니다.
    # 사용법　dim=1은 클래스 축입니다. equal은 모든 사진의 예측 번호를 비교하고
    # 　　　assert_close는 원점수도 절대·상대 오차 1e-4 범위에서 검사합니다.
    # 확인　same은 True여야 합니다. 이어지는 점수 허용 오차 검사도 통과해야 합니다.
    same = torch.equal(z.argmax(dim=1), saved.argmax(dim=1))
    if not same:
        raise ValueError("검증 예측 불일치. 클래스 순서와 입력 변환을 확인하세요.")
    torch.testing.assert_close(z, saved, atol=1e-4, rtol=1e-4)


def analyze(cm):
    # 행은 실제 클래스, 열은 예측 클래스입니다.
    # 해설 20261229-A-08-02 · 정답 수 [필수]
    # 이유　대각선에는 각 클래스에서 올바르게 분류한 사진 수가 들어 있습니다.
    # 사용법　diagonal()은 여러 값을 반환합니다. sum()으로 한 값을 만든 다음 item()으로 정수
    # 　　　하나를 꺼냅니다.
    # 확인　[[3,1],[2,4]]에서는 correct가 정수 7이어야 합니다.
    correct = cm.diagonal().sum().item()

    # 해설 20261229-A-08-03 · 정밀도와 재현율 [필수]
    # 이유　정밀도는 특정 이름으로 예측한 사진 중 맞은 비율이고 재현율은 실제 그 종류를 얼마나 찾았는지
    # 　　　나타냅니다.
    # 사용법　sum(0)은 열 합이고 sum(1)은 행 합입니다. 예측이 없는 열은 분모를 1로 제한하면 분자도
    # 　　　0이므로 정밀도를 0으로 처리할 수 있습니다.
    # 확인　두 행이 [3,1]과 [2,4]라면 첫 종류의 정밀도는 3/5, 재현율은 3/4입니다.
    precision = cm.diagonal() / cm.sum(0).clamp_min(1)
    recall = cm.diagonal() / cm.sum(1).clamp_min(1)

    return correct, precision, recall


def pick(rows):
    # 해설 20261229-A-08-04 · 최종 채택 [필수]
    # 이유　시험 점수에 맞춰 모델을 바꾸면 마지막 평가의 독립성이 깨집니다. 후보의 검증값만 사용합니다.
    # 사용법　sorted의 key에서 첫 값은 F1의 부호를 바꿔 높은 순으로, 둘째는 손실을 그대로 두어 낮은
    # 　　　순으로 정렬합니다.
    # 확인　최고 점수가 같으면 손실이 작은 실험이 선택됩니다. 두 값이 모두 같으면 입력 순서를 유지합니다.
    return sorted(rows, key=lambda r: (-r["val_f1"], r["val_loss"]))[0]


if __name__ == "__main__":
    import sys
    from vision import main

    # 여기서는 검증표까지만 만듭니다. 채택한 이름을 확인한 뒤 안내된 시험 명령을 한 번 실행하세요.
    main(["compare", *sys.argv[1:]])
