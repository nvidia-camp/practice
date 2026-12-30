# 8교시 · 전력 모델 내보내기와 동료 모델 검증  |  수강생 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentee/02_Intermediate"
# 8교시 과제를 저장하고 통합 검사를 마치세요. 이미 통과했다면 ①로 이동합니다.
# python test_work.py 8
# ① 내보내기 · transformer를 지정한 예시입니다. run4를 바꿨으면 --source도 맞추세요.
# python handoff.py export --source run4 --model transformer --folder outputs/share01
# python handoff.py verify --folder outputs/share01
# share01이 이미 있다면 두 명령의 폴더를 모두 새 이름으로 바꾸세요. --model을 빼면 검증 1위 모델을 내보냅니다.
# ② 교환 · share01 안의 manifest.json과 .pt 하나만 전달하세요. 동료의 두 파일을 outputs/received01에 넣은 뒤 실행합니다.
# python handoff.py verify --folder outputs/received01
# cat outputs/handoff.json
# restored_ok가 true인지 확인하고 report.py로 넘어가세요.

"""다른 팀이 준 같은 수업 규격의 전력 모델 한 개를 검사합니다. 파이썬 코드를 교환하지 않습니다."""
from pathlib import Path
import argparse,hashlib,json,math,shutil
from ai_core import Core, samples, KINDS, ROOT
from lab import require,save_result
from sequence import FEATURES, N, result_dir
from datetime import datetime, timezone
import torch

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def export(folder,source,kind):
    if not (source / "scores.json").is_file():
        raise SystemExit(f"{source}/scores.json이 없습니다. 학습 폴더를 --source로 지정하세요.")
    scores = json.loads((source / "scores.json").read_text("utf8"))
    name=kind or scores["winner"]
    if name not in KINDS:raise ValueError("모델 이름 확인")
    path=source/(name+".pt")
    if not path.is_file() or sha(path) != scores["files"].get(path.name):
        raise SystemExit("선택한 후보의 가중치와 학습 기록을 대조하세요.")
    model=Core(kind=name,folder=source)
    query=samples()[2]
    ref=model.invoke(query)
    if folder.exists():raise FileExistsError("기존 파일을 보호합니다. 새 --folder 이름을 지정하세요.")
    folder.mkdir(parents=True)
    target=folder/path.name
    shutil.copyfile(path,target)
    if sha(target) != scores["files"][path.name]:
        raise ValueError("복사한 파일이 원본과 다릅니다. 새 폴더에 다시 내보내세요.")
    meta=dict(model=name,sha256=sha(target),window=N,features=FEATURES,unit="GWh",
              selected=scores["winner"], data_sha256=scores["data_sha256"],
              input=query.model_dump(mode="json"),expected=ref)
    (folder/"manifest.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),"utf8")
    print("전달할 폴더",folder,"· SHA-256",meta["sha256"])

def receive(folder):
    from ai_core import Power
    manifest = folder / "manifest.json"
    if not manifest.is_file() or manifest.is_symlink():
        raise SystemExit(f"{folder} 폴더에 전달받은 manifest.json과 가중치를 나란히 두세요.")
    meta=json.loads(manifest.read_text("utf8"))
    name=meta["model"]
    if name not in KINDS:raise ValueError("지원하지 않는 모델")
    path=folder/(name+".pt")
    if meta.get("data_sha256") and meta["data_sha256"] != sha(ROOT / "power.csv"):
        raise ValueError("두 팀의 전력 자료가 다릅니다. 같은 수업 자료인지 확인하세요.")
    if not path.is_file() or path.is_symlink() or sha(path)!=meta["sha256"]:
        raise ValueError("파일 손상 또는 버전 불일치. 전달자와 원본을 대조하세요.")
    if (meta["window"],meta["features"],meta["unit"])!=(N,FEATURES,"GWh"):
        raise ValueError("입력 길이, 특성 순서, 단위를 확인하세요.")
    query=Power.model_validate(meta["input"])
    if query!=samples()[2]:raise ValueError("공통 검증 입력과 다릅니다.")
    original=Core()
    before=original.invoke(query)
    from model_slot import forecast
    active=original
    candidate=Core(kind=name,folder=folder)
    # 호출자에게는 같은 요청을 넘기고 모델 객체만 바꿉니다. 예외가 나도 원본을 다시 연결합니다.
    try:
        active=candidate
        observed=forecast(active,query)
    finally:
        active=original
    ref=meta["expected"]
    for key in ("date","task","unit"):
        if not (observed[key]==ref[key]==before[key]):raise ValueError(key+" 불일치")
    if not (observed["model"]==name==ref["model"] and math.isclose(observed["value"],ref["value"],rel_tol=1e-5,abs_tol=.01)):
        raise ValueError("기준 응답과 다릅니다. 전달 모델과 실행 환경을 대조하세요.")
    after=forecast(active,query)
    if before!=after:raise ValueError("원복 실패")
    # 자기 점검과 동료 교환 결과를 모두 보관합니다. 공유 폴더에는 두 파일만 남깁니다.
    now = datetime.now(timezone.utc)
    record = dict(before=before, received=observed, restored=after, sha256=meta["sha256"],
                  folder=folder.name, checked_at=now.isoformat(), expected=ref,
                  difference=abs(observed["value"] - ref["value"]), restored_ok=(before == after))
    directory = ROOT / "outputs" / "handoff_history"
    directory.mkdir(parents=True, exist_ok=True)
    archive = directory / now.strftime("%Y%m%dT%H%M%S_%fZ.json")
    with archive.open("x", encoding="utf8") as dest:
        json.dump(record, dest, ensure_ascii=False, indent=2, allow_nan=False)
    save_result("handoff", record)
    print("교차 검증 PASS", record)
    print("검증 이력", archive)

if __name__=="__main__":
    require(8)
    torch.set_num_threads(2)
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["export","verify"])
    p.add_argument("--source", type=Path, help="내보낼 학습 폴더. 기본 POWER_DIR 또는 run4")
    p.add_argument("--model",choices=KINDS)
    p.add_argument("--folder",type=Path,default=ROOT/"outputs"/"share")
    arg=p.parse_args()
    if arg.action=="export":export(arg.folder,result_dir(arg.source),arg.model)
    else:receive(arg.folder)
