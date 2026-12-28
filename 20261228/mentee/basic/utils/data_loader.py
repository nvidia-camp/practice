"""훈련 60%, 검증 20%, 시험 20%. 같은 원본 행을 실험마다 재사용합니다."""
import numpy as np
import torch
from torch.utils.data import DataLoader
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score


def split_rows(d):
    try:
        pool, test = train_test_split(d.row_ids, test_size=0.2, random_state=42, stratify=d.y)
        train, val = train_test_split(pool, test_size=0.25, random_state=42, stratify=d.y[pool])
    except ValueError as exc:
        raise SystemExit(f"세 집합을 나눌 수 없습니다. 클래스별 표본을 늘리세요. {exc}") from exc
    if any(len(np.unique(d.y[part])) != len(d.classes) for part in (train, val, test)):
        raise SystemExit("빠진 클래스가 있습니다. 표본 수를 늘리고 분할을 다시 점검하세요.")
    if not np.array_equal(np.sort(np.concatenate([train, val, test])), d.row_ids):
        raise RuntimeError("행 번호가 누락되거나 겹쳤습니다.")
    return train, val, test


def batches(ds, size, seed):
    # 마지막 한 건도 버리지 않고 앞 묶음과 합칩니다. BatchNorm은 훈련 시 두 사례 이상이 필요합니다.
    if size < 2:
        raise SystemExit("BATCH_SIZE를 2 이상으로 설정하세요.")
    gen = torch.Generator().manual_seed(seed)
    if len(ds) % size != 1:
        return DataLoader(ds, batch_size=size, shuffle=True, generator=gen, num_workers=0)

    def groups():
        order = torch.randperm(len(ds), generator=gen).tolist()
        parts = [order[i:i + size] for i in range(0, len(order), size)]
        if len(parts) > 1 and len(parts[-1]) == 1:
            parts[-2].extend(parts.pop())
        return parts
    class Sampler:
        def __iter__(self):
            yield from groups()
        def __len__(self):
            n, last = divmod(len(ds), size)
            return n + int(last > 1)
    return DataLoader(ds, batch_sampler=Sampler(), num_workers=0)


def macro(y, pred, k):
    return float(f1_score(y, pred, labels=np.arange(k), average="macro", zero_division=0))
