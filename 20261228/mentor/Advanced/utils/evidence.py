"""운영 중에는 VS Code에서 이 파일의 출력만 읽습니다. 실험노트는 별도 파일입니다."""
from pathlib import Path
import config as C
from utils.core import output, settings


def write(text, mode="w"):
    with (output() / "실행근거.md").open(mode, encoding="utf-8") as fp:
        fp.write(text)


def progress(pack, status, history=None, best=None, plan=None):
    d, train, valid, test, _ = pack
    env = settings()
    intro = f"""# {C.LEVEL} · 실험 근거

이 문서는 자동으로 갱신됩니다. 직접 쓸 문서는 난이도 폴더의 **실험노트.md**입니다.

- 파일명 {Path(C.DATA_PATH).name} · 입력 {len(d.columns)}개 · 분류 {len(d.classes)}종
- 훈련 {len(train)}건 · 검증 {len(valid)}건 · 시험 {len(test)}건
- 실행 환경 {env['gpu'] or 'CPU'} · PyTorch {env['torch']}
- 대표 시드 {C.SEED} · 배치 {C.BATCH_SIZE} · 최대 {C.EPOCHS}회 · 학습률 {C.LEARNING_RATE}

"""
    text = "## " + status + "\n\n"
    if history is not None:
        text += "| 회차 | 훈련 정확도 | 검증 정확도 | 검증 손실 | 검증 Macro F1 |\n|---:|---:|---:|---:|---:|\n"
        points = {0, 1, 10, best['epoch'], history[-1]['epoch']}
        for row in history:
            if row["epoch"] in points:
                text += "| {epoch} | {train_acc:.2%} | {val_acc:.2%} | {val_loss:.5f} | {val_f1:.4f} |\n".format(**row)
        text += f"\n최저 검증 손실 회차는 {best['epoch']}회입니다. 원본은 `training_log.csv`입니다.\n"
    if plan:
        text += f"로지스틱 회귀 검증 Macro F1은 {plan['ml_f1']:.4f}입니다. 시드는 {plan['seeds']}입니다.\n\n"
        if 'summary' in plan:
            for name, row in plan['summary'].items():
                text += f"- {name} · 평균 검증 Macro F1 {row['mean_f1']:.5f} · 평균 검증 손실 {row['mean_loss']:.5f}\n"
            text += f"\nDNN 조건 {plan['dnn']} · 대표 회차 {plan['best_epoch']} · 채택 {plan['selected']}\n"
    if plan and (output() / "실행근거.md").exists():
        old = (output() / "실행근거.md").read_text(encoding="utf8")
        if old.startswith(intro) and "## 6교시 완료" in old:
            intro = old.split("## 7교시")[0].split("## 8교시")[0].rstrip() + "\n\n"
    write(intro + text)


def final_evidence(metrics, details, ck, total):
    p = output() / "실행근거.md"
    prev = p.read_text(encoding="utf8").split("## 8교시")[0] if p.exists() else ""
    text = f"## 8교시 · 고정된 두 모델의 시험 결과\n\n검증 {len(ck['val_ids'])}건, 총 {total}개 점수 재현. 채택 {ck['selected']}.\n\n"
    for row in metrics:
        text += "- {model} · {correct}/{n}건 · 정확도 {accuracy:.2%} · Macro F1 {macro_f1:.4f}\n".format(**row)
    wrong = [r for r in details if not r['dnn_correct']]
    r = wrong[0] if wrong else min(details, key=lambda v: v['confidence'])
    text += "\n" + ("DNN 오답" if wrong else "오답 없음 · 가장 확신이 낮은 DNN 정답")
    text += " · 사본 row_id {row_id} · 실제 {actual} → 예측 {DNN} · 예측 확률 {confidence:.2%}\n".format(**r)
    write(prev.rstrip() + "\n\n" + text)
