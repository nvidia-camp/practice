"""python architectures.py 로도 5교시의 구조 검사를 실행할 수 있습니다."""
from torch import nn
from utils.core import output, save_csv


def inspect_layers(model, x, d):
    import torch
    from utils.visualization import structure
    rows, hooks = [], []
    def capture(name):
        def hook(layer, args, out):
            rows.append(dict(layer=name, operation=type(layer).__name__,
                             input=str(list(args[0].shape)), output=str(list(out.shape)),
                             params=sum(p.numel() for p in layer.parameters(recurse=False))))
        return hook
    for name, layer in model.named_modules():
        if not list(layer.children()):
            hooks.append(layer.register_forward_hook(capture(name)))
    try:
        with torch.no_grad():
            model(x)
    finally:
        for hook in hooks:
            hook.remove()
    count = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(model)
    print("학습 파라미터", count)
    save_csv("layer_shapes.csv", rows)
    text = f"{model}\n\n학습 파라미터 {count:,}개\n\n"
    for r in rows:
        text += "{layer:<20} {operation:<14} {input} → {output}  {params:,}개\n".format(**r)
    (output() / "model_summary.txt").write_text(text, encoding="utf8")
    linear = [(r["layer"], int(r["output"].split(",")[-1].strip(" ]"))) for r in rows if r["operation"] == "Linear"]
    structure(linear, len(d.columns), count)


if __name__ == "__main__":
    from s05_model import audit
    audit()
