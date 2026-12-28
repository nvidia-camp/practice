"""8교시 · CPU에서 기준 모델, 첫 신경망과 직접 만든 B를 복원하고 검증값이 맞을 때만 시험합니다."""
import numpy as np
import torch
from sklearn.metrics import confusion_matrix
import config as C
from s05_model import Model
from utils.core import save_csv, output, write_json
from utils.data_validator import read_table
from utils.data_loader import macro, split_rows
from utils.evidence import final_evidence
from utils.visualization import heatmap


@torch.no_grad()
def evaluate():
    file = output() / "frozen.pt"
    if not file.exists():
        raise SystemExit("같은 데이터와 RUN_NAME으로 7교시를 먼저 완료하세요.")
    ck = torch.load(file, map_location="cpu", weights_only=True)
    d = read_table()
    if (ck["level"] != C.LEVEL or d.columns != ck["columns"] or d.classes != ck["classes"]
            or d.digest != ck["digest"] or C.TARGET_COLUMN != ck["target"]):
        raise SystemExit("모델과 원본 또는 열 순서가 다릅니다. 7교시 환경을 복원하세요.")
    _, val, test = split_rows(d)
    if val.tolist() != ck["val_ids"] or test.tolist() != ck["test_ids"]:
        raise SystemExit("저장한 행 번호와 분할이 다릅니다.")
    net = Model(len(d.columns), len(d.classes), ck["config"]["drop"])
    # TODO 20261228-A-08-01 · 첫 신경망 복원 [필수]
    # 할 일  net의 load_state_dict 메서드에 ck의 "state" 항목을 전달하세요.
    # 힌트   net은 구조만 있는 모델입니다. ck 전체 대신 ck["state"]를 넘기세요.
    # 확인   저장한 층 이름과 모양이 맞으면 복원되고 이어서 평가 모드로 들어갑니다.
    raise NotImplementedError("TODO 20261228-A-08-01 · 첫 신경망 복원 — 이 줄 전체를 바꾸세요.")
    net.eval()
    def standardized(ids):
        return (d.X[ids] - ck["mean"].numpy()) / ck["std"].numpy()

    def infer(ids):
        raw = standardized(ids) if ck["config"]["scaled"] else d.X[ids]
        return net(torch.tensor(raw, dtype=torch.float32))

    logits = infer(val)
    saved = ck["val_logits"]
    # TODO 20261228-A-08-02 · 모든 행의 예측 대조 [필수]
    # 할 일  logits와 saved에서 각각 행별 최고 점수의 열 번호를 구한 뒤 torch.equal로 비교해 same에 저장하세요.
    # 힌트   각 텐서에 .argmax(1)을 씁니다. 마지막 결과는 참이나 거짓 하나여야 합니다.
    # 확인   Dry Bean에서는 2,709행 모두 같아야 합니다. 이어서 원점수도 비교합니다.
    raise NotImplementedError("TODO 20261228-A-08-02 · 모든 행의 예측 대조 — 이 줄 전체를 바꾸세요.")
    if not same or not torch.allclose(logits, saved, atol=1e-4, rtol=1e-4):
        raise SystemExit("복원 검증 실패. 모델 코드, 저장 파일과 입력 기준을 확인하세요. 시험은 중단합니다.")
    print("reload OK", len(val), "점수 개수", logits.numel())

    # 8교시 ② 직접 만든 B도 다시 조립합니다. 저장 당시의 안쪽 너비를 읽습니다.
    from s07_compare import MyNet
    if "project" not in ck:
        raise SystemExit("v6 실험 결과가 필요합니다. 새 RUN_NAME으로 4교시부터 실행하세요.")
    own = ck["project"]
    my_net = MyNet(len(d.columns), len(d.classes), own["width"], True)
    my_net.load_state_dict(own["state"])
    # TODO 20261228-A-08-03 · 내 신경망을 채점 상태로 전환 [필수]
    # 할 일  복원한 my_net 전체를 평가 모드로 바꾸는 메서드를 한 번 호출하세요.
    # 힌트   첫 모델의 net.eval()을 참고하세요. 이번 대상은 my_net입니다.
    # 확인   MyNet reload OK 뒤에 2709가 표시됩니다. 검증 통과 뒤에만 시험을 채점합니다.
    raise NotImplementedError("TODO 20261228-A-08-03 · 내 신경망을 채점 상태로 전환 — 이 줄 전체를 바꾸세요.")
    if my_net.training or any(layer.training for layer in my_net.modules()):
        raise SystemExit("B 모델 전체를 평가 모드로 바꿔 주세요. Dropout과 배치 정규화를 확인하세요.")

    def my_scores(ids):
        values = torch.tensor(standardized(ids), dtype=torch.float32)
        return torch.cat([my_net(batch) for batch in values.split(1024)])

    again = my_scores(val)
    reference = own["val_logits"]
    if not torch.equal(again.argmax(1), reference.argmax(1)) or not torch.allclose(
            again, reference, atol=1e-4, rtol=1e-4):
        raise SystemExit("직접 만든 B의 복원 검증 실패. 시험 채점을 중단합니다.")
    print("MyNet reload OK", len(val), "점수 개수", again.numel())


    # 시험 데이터에서 계산은 하되 이미 고른 설정이나 모델은 바꾸지 않습니다.
    scores = infer(test)
    # TODO 20261228-A-08-04 · 원점수를 확률로 바꾸기 [필수]
    # 할 일  scores에 softmax를 적용해 행별 품종 확률을 probs에 저장하세요.
    # 힌트   품종은 열에 있으므로 dim=1을 지정합니다. 각 행은 서로 다른 콩입니다.
    # 확인   각 행에 있는 일곱 확률을 더하면 약 1입니다.
    raise NotImplementedError("TODO 20261228-A-08-04 · 원점수를 확률로 바꾸기 — 이 줄 전체를 바꾸세요.")
    pred = probs.argmax(1).numpy()
    decision = standardized(test) @ ck["ml_w"].numpy().T + ck["ml_b"].numpy()
    # 이진 로지스틱 회귀는 결정 점수 하나의 부호로 클래스를 정합니다.
    ix = (decision[:, 0] > 0).astype(int) if decision.shape[1] == 1 else decision.argmax(axis=1)
    base = np.asarray(ck["ml_class"])[ix]
    truth = d.y[test]
    metrics = []
    for name, y_hat in [("ML", base), ("DNN", pred)]:
        row = dict(model=name, selected=ck["selected"] == name, n=len(test),
                   correct=int((truth == y_hat).sum()), accuracy=float(np.mean(truth == y_hat)),
                   macro_f1=macro(truth, y_hat, len(d.classes)))
        metrics.append(row)
        print(name, "시험 정확도", f"{row['accuracy']:.2%}", "Macro F1", f"{row['macro_f1']:.4f}")
    details = []
    for i, idx in enumerate(test):
        details.append(dict(row_id=int(idx), actual=d.classes[truth[i]], ML=d.classes[base[i]],
                            DNN=d.classes[pred[i]], dnn_correct=bool(pred[i] == truth[i]),
                            confidence=round(float(probs[i].max()), 6)))
    cm = confusion_matrix(truth, pred, labels=np.arange(len(d.classes)))
    save_csv("test.csv", metrics)
    save_csv("predictions.csv", details)
    write_json("class_map.json", dict(labels=d.classes, confusion_matrix=cm.tolist()))
    heatmap(cm, d.classes)
    final_evidence(metrics, details, ck, logits.numel())
    # 두 신경망의 복원 검사가 모두 끝난 뒤에만 B의 시험 결과를 확인합니다.
    from utils.evidence import write
    my_probs = my_scores(test).softmax(dim=1)
    guesses = my_probs.argmax(1).numpy()
    hits = int((guesses == truth).sum())
    measure = dict(model="MyNet_B", width=own["width"], seed=own["seed"],
                   n=len(test), correct=hits, accuracy=hits / len(test),
                   macro_f1=macro(truth, guesses, len(d.classes)))
    cases = [dict(row_id=int(idx), actual=d.classes[truth[j]], predicted=d.classes[guesses[j]],
                  confidence=float(my_probs[j].max()), correct=bool(guesses[j] == truth[j]))
             for j, idx in enumerate(test)]
    matrix = confusion_matrix(truth, guesses, labels=np.arange(len(d.classes)))
    save_csv("residual_confusion.csv", [dict(actual=label, **{"pred_" + name: int(value)
            for name, value in zip(d.classes, row)}) for label, row in zip(d.classes, matrix)])
    save_csv("residual_test.csv", [measure])
    save_csv("residual_predictions.csv", cases)
    wrong = [case for case in cases if not case["correct"]]
    example = max(wrong, key=lambda v: v["confidence"]) if wrong else min(cases, key=lambda v: v["confidence"])
    title = "높은 확률을 준 오답" if wrong else "오답 없음 · 확률이 가장 낮은 정답"
    print(f"직접 만든 B | 정답 {hits}/{len(test)} | 정확도 {measure['accuracy']:.2%} | Macro F1 {measure['macro_f1']:.4f}")
    print(title, example)
    write(f"\n### 내가 만든 잔차 신경망 B · 너비 {own['width']}\n\n"
          f"복원 {len(val):,}건 · {again.numel():,}개 점수 일치(허용오차 적용)\n\n"
          f"시험 정답 {hits}/{len(test)} · 정확도 {measure['accuracy']:.2%} · Macro F1 {measure['macro_f1']:.4f}\n\n"
          f"{title} · row_id {example['row_id']} · 실제 {example['actual']} → "
          f"예측 {example['predicted']} · 확률 {example['confidence']:.2%}\n", "a")


    # 이미 훈련에 쓰인 한 행을 통신 형식 검사에만 사용합니다. 시험 평가에는 넣지 않습니다.
    if file.parents[1].name == "dry_bean":
        import hashlib
        train_ids, _, _ = split_rows(d)
        i = int(train_ids[0])
        write_json("dry_bean.json", dict(zip(d.columns, d.X[i].tolist())))
        write_json("day30_manifest.json", dict(
            purpose="classroom", training_approved=False, level=C.LEVEL, selected=ck["selected"],
            columns=d.columns, classes=d.classes, dataset_sha256=d.digest, train_row_id=i,
            files={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in (file, output() / "dry_bean.json")}))
        print("12/30 연동용 frozen.pt와 dry_bean.json · 해시 확인은 day30_manifest.json")
    print("채택 모델", ck["selected"], "결과", output())
    print("실험노트 C에 시험 결과와 오답 한 건을 적으세요. 오답이 없으면 확신이 가장 낮았던 정답을 쓰세요.")


if __name__ == "__main__":
    evaluate()
