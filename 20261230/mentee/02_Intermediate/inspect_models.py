# 6교시 선택 · 모델별 층 구조와 출력 크기 확인  |  수강생 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentee/02_Intermediate"
# 6교시 python ai_core.py가 성공한 뒤 실행하세요.
# python inspect_models.py
# 터미널에서 층별 크기를 확인하고 outputs/model_structure.json을 여세요.

"""6교시 뒤 선택 실행. 현재 가중치에 기준 입력을 실제로 흘려 층별 모양과 파라미터 수를 기록합니다."""
from lab import require, save_result


def inspect(core):
    import torch
    from ai_core import samples

    def shape(x):
        if isinstance(x, torch.Tensor):
            return list(x.shape)
        return [shape(t) for t in x]

    def record(model, req, groups):
        rows, hooks = [], []
        # forward hook은 계산값을 바꾸지 않고 해당 층의 실제 입력·출력을 확인합니다.
        def capture(name):
            def hook(module, inputs, output):
                rows.append(dict(name=name, layer=type(module).__name__, input=shape(inputs[0]),
                                 output=shape(output), params=sum(p.numel() for p in module.parameters())))
            return hook
        try:
            for name, module in groups:
                hooks.append(module.register_forward_hook(capture(name)))
            pred = core.invoke(req)
        finally:
            for handle in hooks:
                handle.remove()
        total = sum(p.numel() for p in model.parameters())
        return dict(params=total, steps=rows, prediction=pred, structure=str(model))

    table, image, power = samples()
    records = {}
    if core.table_kind == "project":
        groups = [("stem", core.tab.stem), ("blocks.0", core.tab.blocks[0]),
                  ("blocks.1", core.tab.blocks[1]), ("head", core.tab.head)]
    else:
        groups = list(core.tab.named_children())
    if core.table_kind != "ml":
        records["table"] = record(core.tab, table, groups)
    else:
        records["table"] = dict(params=core.info()["table"]["params"], steps=[],
                                prediction=core.invoke(table), structure="LogisticRegression")
    records["image"] = record(core.cnn, image, list(core.cnn.named_children()))
    records["power"] = record(core.seq, power, list(core.seq.named_children()))
    if core.p["kind"] == "transformer":
        # 위치 파라미터는 독립적인 층 호출 없이 입력 투영값에 더해집니다.
        records["power"]["steps"].insert(1, dict(name="pos",layer="위치값 더하기",
                input=[1,28,32],output=[1,28,32],params=core.seq.pos.numel()))
    return records


if __name__ == "__main__":
    require(6)
    from ai_core import Core
    import torch
    torch.set_num_threads(2)
    items = inspect(Core())
    for task, item in items.items():
        print(task, f"{item['params']:,}개", item["prediction"])
        for step in item["steps"]:
            print(step["name"],step["layer"], step["input"], "→", step["output"],step["params"])
    save_result("model_structure", items)
    print("outputs/model_structure.json에서 내부 구성도 확인하세요.")
