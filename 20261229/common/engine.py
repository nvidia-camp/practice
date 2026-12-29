"""5~8교시 공통 실행부. 학생이 작성한 모듈을 불러와 기록과 검증을 관리합니다."""

import time, platform, copy, shutil
from pathlib import Path
import torch, torchvision
import numpy as np
from course import STRATEGIES, MODEL, LEVEL
from support import (
    ROOT,
    new_model,
    save_csv,
    read_json,
    write_json,
    evaluate,
    chart,
    digest,
    TRANSFORM,
)
from quick_checks import check_analysis


def snapshots(net):
    return {
        "conv1": net.conv1.weight,
        "bn1": net.bn1.running_mean,
        "layer3_bn": net.layer3[0].bn1.running_mean,
        "layer4_bn": net.layer4[0].bn1.running_mean,
        "layer4": net.layer4[0].conv1.weight,
        "fc": net.fc.weight,
    }


def flags(net):
    return {
        "trainable": [n for n, p in net.named_parameters() if p.requires_grad],
        "train_mode": {
            n: m.training
            for n, m in net.named_modules()
            if n in ("", "bn1", "layer3", "layer4", "fc")
        },
    }


def train(args, sets, signature, folder):
    import s05_train as s5
    mode = args.mode
    scratch = mode in (MODEL, "project")
    tr, val, _ = sets
    classes = tr.dataset.classes
    k = len(classes)
    device = torch.device(args.device)
    gpu = device.type == "cuda"
    name = torch.cuda.get_device_name(0) if gpu else "CPU"
    print("학습 장치", name)
    net = new_model(k, mode, args.weights)
    info = {}
    if not scratch:
        import s06_head as s6
        info["before"] = flags(net)
        s6.freeze(net)
        if mode != "head":
            import s07_finetune as s7
            s7.open_blocks(net, mode)
            s7.set_training(net, mode)
        info["after"] = flags(net)
        allowed = {
            "head": ["fc"],
            "last": ["layer4", "fc"],
            "two": ["layer3", "layer4", "fc"],
        }.get(mode)
        for n, p in net.named_parameters():
            assert p.requires_grad == (not allowed or n.split(".")[0] in allowed), n
        if allowed:
            assert not net.bn1.training and net.layer4.training == ("layer4" in allowed)
            assert net.layer3.training == ("layer3" in allowed)
        else:
            assert net.bn1.training and net.layer3.training and net.layer4.training
        assert net.fc.in_features == 512 and net.fc.out_features == k
    if gpu:
        torch.cuda.reset_peak_memory_stats()
    net.to(device)
    trainable = sum(p.numel() for p in net.parameters() if p.requires_grad)
    if scratch or mode == "head":
        opt = torch.optim.AdamW(
            [p for p in net.parameters() if p.requires_grad], lr=1e-3
        )
    else:
        opt = s7.fine_optimizer(net)
        assert [g["lr"] for g in opt.param_groups] == [1e-4, 1e-3]
        assert {id(p) for p in opt.param_groups[-1]["params"]} == {
            id(p) for p in net.fc.parameters()
        }
    if not scratch:
        s6.check_optimizer(net, opt)
    # 3회가 끝나면 기존 학습률에 0.5를 곱합니다. 첫 변경은 4회부터 적용됩니다.
    scheduler = torch.optim.lr_scheduler.StepLR(opt, step_size=3, gamma=0.5)
    print("전체 / 학습 대상", sum(p.numel() for p in net.parameters()), trainable)
    folder.mkdir(parents=True, exist_ok=False)
    cfg = dict(
        classes=classes,
        transform=TRANSFORM,
        digest=signature,
        seed=args.seed,
        batch=args.batch,
        epochs=args.epochs,
        flip=not args.no_flip,
        device=name,
        level=LEVEL,
        torch=str(torch.__version__),
        torchvision=str(torchvision.__version__),
    )
    write_json(folder / "config.json", cfg)
    if gpu:
        torch.cuda.synchronize()
    t0 = time.perf_counter()
    best = float("inf")
    history = []
    # 평가 전용 0회입니다. 시작점을 관찰하되 선택 대상에는 넣지 않습니다.
    for epoch in range(args.epochs + 1):
        seen = hits = 0
        total = 0.0
        if epoch:
            if scratch:
                net.train()
            elif mode == "head":
                net.eval()
                net.fc.train()
            else:
                s7.set_training(net, mode)
            for j, (x, y) in enumerate(tr):
                x, y = x.to(device), y.to(device)
                # 첫 배치 전후 같은 텐서를 비교합니다. clone이 없으면 이전 값까지 함께 바뀝니다.
                initial = j == 0 and epoch == 1
                if initial and scratch:
                    key, param = next((n, p) for n, p in net.named_parameters()
                                      if p.requires_grad and p.ndim == 4)
                    start = param.detach().clone()
                first = initial and not scratch
                if first:
                    before = {n: p.detach().clone() for n, p in snapshots(net).items()}
                loss, correct = s5.train_step(net, opt, x, y)
                if initial and scratch:
                    end = param.detach()
                    change = end - start
                    # 변화가 가장 큰 한 원소를 골라 부호 있는 차이와 최대 절댓값을 구분합니다.
                    idx = int(change.abs().argmax().item())
                    old, new = float(start.flatten()[idx]), float(end.flatten()[idx])
                    step = dict(epoch=epoch, batch=1, loss=float(loss), lr=opt.param_groups[0]["lr"],
                                parameter=key, shape=list(start.shape), flat_index=idx,
                                before=old, after=new, delta=new-old, max_abs_change=abs(new-old))
                    write_json(folder / "first_step.json", step)
                    print("첫 갱신", key, idx, old, "→", new, "Δ", new-old)
                seen += len(y)
                hits += correct
                # 사례 수를 곱한 뒤 전체 seen으로 나누면 마지막 소형 배치도 같은 비중으로 반영됩니다.
                total += loss * len(y)
                if first:
                    diff = {
                        n: (p.detach() - before[n]).abs().max().item()
                        for n, p in snapshots(net).items()
                    }
                    info["max_abs_change"] = diff
                    if mode == "head":
                        assert diff["fc"] > 0, (
                            "새 분류기의 기울기와 optimizer.step 호출을 확인하세요."
                        )
                        assert all(v == 0 for n, v in diff.items() if n != "fc")
                    if mode != "all":
                        assert diff["conv1"] == diff["bn1"] == 0
                    if mode in ("head", "last"):
                        assert diff["layer3_bn"] == 0
                    if mode != "head" and hasattr(s7, "audit_update"):
                        s7.audit_update(diff, mode)
                    print("첫 갱신", diff, flush=True)
                    write_json(folder / "freeze.json", info)
        metrics, z, _ = evaluate(net, val, device)
        row = dict(
            epoch=epoch,
            train_loss=total / seen if seen else None,
            train_acc=hits / seen if seen else None,
            **metrics,
            lr="/".join(f"{g['lr']:.6g}" for g in opt.param_groups) if epoch else "",
        )
        history.append(row)
        print(
            f"{epoch:02d}회 | 검증 손실 {row['loss']:.4f} | 정확도 {row['acc']:.2%} | Macro F1 {row['f1']:.4f}",
            flush=True,
        )
        save_csv(folder / "history.csv", history)
        if epoch and row["loss"] < best:
            best = row["loss"]
            # CPU 복사본을 만들면 다음 갱신이 이미 저장한 상태를 바꾸지 않습니다.
            state = {
                key: param.detach().cpu().clone()
                for key, param in net.state_dict().items()
            }
            ck = dict(state=state, mode=mode, epoch=epoch, config=cfg, val_logits=z)
            if mode == "project":
                ck.update(architecture="MyCNN_v4", width=int(state["0.weight"].shape[0]), blocks=2)
            torch.save(ck, folder / "best.tmp")
            (folder / "best.tmp").replace(folder / "best.pt")
            del state, ck
        if epoch:
            scheduler.step()
    if gpu:
        torch.cuda.synchronize()
    elapsed = time.perf_counter() - t0
    best_epoch, gain = s5.summarize(history)
    actual = min(history[1:], key=lambda r: r["loss"])
    assert (
        best_epoch == actual["epoch"]
        and abs(gain - (actual["acc"] - history[0]["acc"]) * 100) < 1e-5
    )
    peak = torch.cuda.max_memory_allocated() / 2**20 if gpu else None
    chart(history, folder / "curves.png")
    record = dict(
        mode=mode,
        config=cfg,
        seconds=elapsed,
        peak_mib=peak,
        history=history,
        trainable=trainable,
        best_epoch=best_epoch,
        gain_pp=gain,
        checkpoint_hash=digest(folder / "best.pt"),
    )
    write_json(folder / "history.json", record)
    print(
        "선택 회차",
        best_epoch,
        "훈련 구간 초",
        round(elapsed, 2),
        "최대 MiB",
        peak,
        "결과",
        folder,
    )


def lockfile(out, signature):
    return out / ("test_" + signature + ".json")


def _pending(out, signature):
    return out / (".pending_" + signature + ".json")


def _check_name(name):
    if not isinstance(name, str) or not name or not all(c.isalnum() or c in "_-" for c in name):
        raise ValueError("실행 이름에는 글자, 숫자, 밑줄과 하이픈만 쓸 수 있습니다.")


def _selection(out, names, project_run):
    """모든 실험의 입력 조건을 검사하되 project는 검증 순위에 넣지 않습니다."""
    import s08_evaluate as s8
    check_analysis(s8)
    names = list(names or STRATEGIES)
    if len(names) != len(STRATEGIES):
        raise ValueError("실행 이름의 수와 순서를 확인하세요. " + str(STRATEGIES))
    rows, hashes = [], {}
    config = None
    for mode, run in zip([*STRATEGIES, "project"], [*names, project_run], strict=True):
        _check_name(run)
        folder = out / run
        if not (folder / "history.json").is_file():
            raise ValueError(f"{run} 실행 기록이 없습니다. {mode} 학습과 --out 경로를 확인하세요.")
        record = read_json(folder / "history.json")
        if record["mode"] != mode or record["config"]["level"] != LEVEL:
            raise ValueError(f"{run} 폴더의 전략 또는 난이도가 다릅니다. 필요한 전략은 {mode}입니다.")
        if config is None:
            config = record["config"]
        if record["config"] != config:
            raise ValueError("분할·시드·배치·회차·장치·전처리·버전을 모든 후보와 project에 동일하게 적용하세요.")
        hashes[run] = digest(folder / "best.pt")
        if hashes[run] != record["checkpoint_hash"]:
            raise ValueError(f"{run}의 best.pt와 학습 기록이 일치하지 않습니다.")
        # 0회는 비교를 위한 기준이며 학습한 체크포인트가 없습니다.
        best = min(record["history"][1:], key=lambda x: x["loss"])
        if best["epoch"] != record["best_epoch"]:
            raise ValueError("기록된 회차가 검증 손실 최저 회차와 다릅니다.")
        rows.append(dict(run=run, mode=mode, epoch=best["epoch"], val_acc=best["acc"],
                         val_loss=best["loss"], val_f1=best["f1"], gain_pp=record["gain_pp"],
                         seconds=record["seconds"], peak_mib=record["peak_mib"], trainable=record["trainable"]))
    # 뒤에 별도로 붙인 MyCNN은 비교 학습용입니다. 시험 점수로 채택을 번복하지 않습니다.
    project = rows.pop()
    chosen = s8.pick(rows)
    if chosen != min(rows, key=lambda row: (-row["val_f1"], row["val_loss"])):
        raise ValueError("Macro F1 내림차순, 손실 오름차순을 확인하세요.")
    plan = dict(config=config, runs=names, best=chosen, project=project, hashes=hashes)
    return plan, rows


def compare(out, names=None, *, project_run="project", root=None):
    import shlex
    plan, rows = _selection(out, names, project_run)
    signature = plan["config"]["digest"]
    if lockfile(out, signature).exists():
        raise ValueError("이미 시험을 마쳤습니다. comparison.csv와 기존 결과를 확인하세요.")
    pending = _pending(out, signature)
    if pending.exists() and read_json(pending)["plan"] != plan:
        raise ValueError("저장 중이던 평가가 있습니다. 기존 후보와 같은 test 명령을 사용하세요.")
    for r in [*rows, plan["project"]]:
        group = "개별 실습" if r["mode"] == "project" else "채택 후보"
        print(group, r["run"], f"검증 F1 {r['val_f1']:.4f} · 손실 {r['val_loss']:.5f}")
    save_csv(out / "comparison.csv", rows)
    write_json(out / "selection.json", plan)
    cmd = ["python", "vision.py", "test", "--run", plan["best"]["run"]]
    if out.resolve() != (ROOT / "runs").resolve():
        cmd += ["--out", out.as_posix()]
    if root is not None:
        cmd += ["--root", root.as_posix()]
    if project_run != "project":
        cmd += ["--project-run", project_run]
    print("채택", plan["best"]["run"], "· 함께 평가할 내 CNN", project_run)
    print(shlex.join(cmd))
    return plan["best"]


def _restore(out, row, plan, valid):
    """두 모델 모두 검증이 재현된 후에만 시험 데이터에 접근합니다."""
    import s08_evaluate as s8
    cfg = plan["config"]
    ck = torch.load(out / row["run"] / "best.pt", map_location="cpu", weights_only=True)
    if ck["mode"] != row["mode"] or ck["config"] != cfg or ck["epoch"] != row["epoch"]:
        raise ValueError("선정 기록과 모델 정보가 다릅니다.")
    if row["mode"] == "project" and (
        ck.get("architecture") != "MyCNN_v4" or ck.get("width") not in (16, 24) or ck.get("blocks") != 2
    ):
        raise ValueError("프로젝트의 구조, 너비, 잔차 블록 수를 확인하세요.")
    net = new_model(len(cfg["classes"]), row["mode"], restore=True, width=ck.get("width"))
    net.load_state_dict(ck["state"], strict=True)
    _, z, _ = evaluate(net, valid, "cpu")
    s8.check_reload(z, ck["val_logits"])
    distance = (z - ck["val_logits"]).abs().max().item()
    print(row["run"], "검증 재현 통과 · 최대 점수 차이", distance)
    return net, distance


def _score(model, test, labels, row, distance):
    import s08_evaluate as s8
    metrics, z, y = evaluate(model, test, "cpu")
    conf, pred = z.softmax(1).max(1)
    wrong = torch.where(y != pred)[0]
    j = int(wrong[conf[wrong].argmax()] if len(wrong) else conf.argmin())
    k = len(labels)
    cm = torch.bincount(k * y + pred, minlength=k * k).reshape(k, k)
    correct, precision, recall = s8.analyze(cm)
    if correct != int((y == pred).sum()):
        raise ValueError("혼동행렬 대각선 합이 실제 정답 수와 다릅니다.")
    classes = [dict(label=t, support=int(cm[i].sum()), precision=float(precision[i]),
                    recall=float(recall[i])) for i, t in enumerate(labels)]
    choices = [
        dict(id=f"T{n+1:05}", truth=labels[int(t)], predicted=labels[int(p)], confidence=float(c),
             file=Path(test.dataset.samples[n][0]).relative_to(test.dataset.root).as_posix())
        for n, (t, p, c) in enumerate(zip(y, pred, conf))
    ]
    result = dict(**metrics, correct=correct, total=len(y), labels=labels, cm=cm.tolist(),
                  example=choices[j], case_type="wrong" if len(wrong) else "least_confident_correct",
                  lowest_recall=labels[int(recall.argmin())], max_logit_diff=distance, best=row)
    return dict(result=result, classes=classes, predictions=choices, index=j)


def _save_result(folder, test, report):
    result = report["result"]
    labels = result["labels"]
    for basename, rows in [
        ("class_metrics", report["classes"]), ("predictions", report["predictions"]),
        ("confusion", [{"actual/predicted": label, **dict(zip(labels, values))}
                       for label, values in zip(labels, result["cm"])])
    ]:
        dest = folder / (basename + ".csv")
        tmp = dest.with_suffix(".csv.tmp")
        save_csv(tmp, rows)
        tmp.replace(dest)
    src = Path(test.dataset.samples[report["index"]][0])
    review = folder / ("review" + src.suffix.lower())
    tmp = review.with_suffix(".tmp")
    shutil.copyfile(src, tmp)
    tmp.replace(review)
    write_json(folder / "test.json", result)
    print(folder.name, f"시험 {result['correct']}/{result['total']} · 정확도 {result['acc']:.2%} · Macro F1 {result['f1']:.4f}")
    print("재현율 최저", result["lowest_recall"], result["case_type"], result["example"])


def final(args, sets, signature):
    # 두 터미널의 동시 채점을 막습니다. 프로세스가 종료되면 운영체제가 잠금을 해제합니다.
    if not args.out.is_dir():
        raise ValueError("결과 폴더가 없습니다. --out 경로를 확인하세요.")
    with (args.out / ".evaluation.lock").open("a+b") as handle:
        handle.seek(0)
        try:
            if platform.system() == "Windows":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise ValueError("다른 터미널에서 평가 중이거나 쓰기 권한이 없습니다.") from exc
        _final(args, sets, signature)


def _final(args, sets, signature):
    from handoff import export_selected
    out = args.out
    lock = lockfile(out, signature)
    if lock.exists():
        raise ValueError("같은 분할의 최종 평가가 끝났습니다. 기존 test.json을 사용하세요.")
    if not (out / "selection.json").is_file():
        raise ValueError("먼저 compare를 실행하고 채택된 이름을 확인하세요.")
    plan = read_json(out / "selection.json")
    if "project" not in plan or "hashes" not in plan:
        raise ValueError("이전 선정 기록입니다. 새 결과 폴더에서 project까지 학습하고 compare를 실행하세요.")
    actual, _ = _selection(out, args.runs or plan["runs"], args.project_run or plan["project"]["run"])
    if actual != plan or args.run != plan["best"]["run"]:
        raise ValueError("후보·가중치·채택 이름이 선정 기록과 다릅니다. 시험은 시작하지 않습니다.")
    _, valid, test = sets
    cfg = plan["config"]
    if cfg["digest"] != signature or valid.dataset.classes != cfg["classes"] or cfg["transform"] != TRANSFORM:
        raise ValueError("평가 데이터 또는 전처리가 다릅니다. 학습 때의 --root, --out을 확인하세요.")
    rows = (plan["best"], plan["project"])
    pending = _pending(out, signature)
    if pending.exists():
        journal = read_json(pending)
        if journal["plan"] != plan:
            raise ValueError("중단된 시험의 채택 내역을 바꿀 수 없습니다.")
    else:
        if any((out / row["run"] / "test.json").exists() for row in rows):
            raise ValueError("이미 평가된 결과가 있습니다. 해당 폴더를 확인하세요.")
        journal = {"plan": plan, "scores": {}}
        write_json(pending, journal)
    # 두 모델을 먼저 복원합니다. 도중에 실패하면 시험 점수를 만들지 않습니다.
    restored = [_restore(out, row, plan, valid) for row in rows]
    for row, (model, distance) in zip(rows, restored):
        run = row["run"]
        if run not in journal["scores"]:
            journal["scores"][run] = _score(model, test, cfg["classes"], row, distance)
            write_json(pending, journal)
        else:
            print(run, "저장된 시험 결과를 사용해 중단된 파일 저장을 계속합니다.")
    # CSV가 잠겼을 때도 같은 명령으로 재개합니다. 완료 표시는 모든 파일을 쓴 뒤에만 남깁니다.
    for row in rows:
        _save_result(out / row["run"], test, journal["scores"][row["run"]])
    export_selected(out, committing=True)
    write_json(lock, dict(run=plan["best"]["run"], project=plan["project"]["run"], hashes=plan["hashes"]))
    pending.unlink(missing_ok=True)
