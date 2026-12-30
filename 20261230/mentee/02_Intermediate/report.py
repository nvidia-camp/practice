# 8교시 · 학습·검증·교환 기록으로 보고서 초안 생성  |  수강생 · Intermediate
# Git Bash 실행 경로 · C:\workspace에 압축을 푼 예시입니다. 다른 위치라면 /c/workspace만 바꾸세요.
# 12/29 실습용 Python으로 새 Git Bash를 여세요. 첫 준비는 lab.py 상단을 따르고 명령 앞의 #은 빼세요.
# cd "/c/workspace/Day08/mentee/02_Intermediate"
# 5교시 최종 시험과 8교시 통합 검사·동료 모델 검증을 마친 뒤 실행하세요.
# python report.py --run run4
# 다른 폴더로 학습했다면 --run 뒤에 그 이름을 쓰세요. outputs/report_*.md에서 새로 생성한 초안을 확인합니다.

"""개별 실행 기록만 읽어 보고서 초안을 생성합니다. 학생이 편집한 파일은 보존합니다."""
import argparse, datetime, json
from pathlib import Path
from lab import ROOT
from sequence import result_dir

def load(folder,name):
    p=folder/name
    return json.loads(p.read_text("utf8")) if p.exists() else {}

def report(run):
    out=ROOT/"outputs"
    out.mkdir(exist_ok=True)
    scores=load(run,"scores.json")
    end=load(run,"test.json")
    v=load(out,"verification.json")
    examples=load(out,"predictions.json")
    share=load(out,"handoff.json")
    # 이력에서 교환별 근거를 찾되 원본 요청과 가중치는 보고서에 넣지 않습니다.
    exchanges = []
    for path in sorted((out / "handoff_history").glob("*.json")):
        proof = load(path.parent, path.name)
        exchanges.append(dict(record=path.name, folder=proof["folder"], model=proof["received"]["model"],
                              difference=proof["difference"], restored=proof["restored_ok"]))
    if end and scores.get("winner") != end.get("winner"):
        raise SystemExit("선정 기록과 시험 결과가 다릅니다. --run으로 같은 실행을 지정하세요.")
    if not scores or not end:
        print("학습 또는 시험 결과가 없습니다. 미확인 항목은 빈칸으로 남깁니다.", run)
    rows=["# Day 08 실험 결과 보고서", "", "이름 ______　팀 ______　담당 직무 ______　난이도 "+ROOT.name,
          "", "각 절의 관찰과 판단을 직접 채우세요. 최근 실행한 기록을 불러오므로 실험 폴더와 모델 설정이 일치하는지 확인하세요.","",
          "## 1. 환경과 데이터", "", "입력 28일 · 다음 하루 예측 · GWh　/　학습 폴더 "+run.name,
          "","장치 "+str(scores.get("device","미실행"))+"　PyTorch "+str(scores.get("version","미기록"))+"　표본 "+str(scores.get("sizes","미기록")),
          "", "첫 검증 입력에 2014년 12월 관측값을 써도 되는 이유를 적으세요.","",
          "## 2. 모델 선정", "", "| 모델 | 최적 회차 | 검증 MAE | 검증 RMSE | 파라미터 | GPU MiB | 초 |","|---|---:|---:|---:|---:|---:|---:|"]
    for x in scores.get("models",[]):
        rows.append("| {kind} | {epoch} | {mae:.3f} | {rmse:.3f} | {params} | {peak} | {seconds:.3f} |".format(**{**x,"peak":x["peak"] or "CPU"}))
    rows+=["", "검증 MAE 최저 모델　"+str(scores.get("winner","미확인")),"","비용을 고려해도 이 모델을 고를지 설명하세요."]
    def part(h,n,question):
        rows.extend(["","## "+h,""])
        if n:rows.extend(["\x60\x60\x60json",json.dumps(n,ensure_ascii=False,indent=2),"\x60\x60\x60"])
        else:rows.append("해당 실행 기록 없음")
        rows.extend(["",question,"","직접 작성　______"])
    part("3. 시험 오차와 7일 기준선",end,"어떤 모델을 언제 확정했나요? 검증 최대 오차의 원인 가설과 더 필요한 자료는 무엇인가요?")
    part("4. 표와 사진",examples[:2] if examples else None,"열 순서를 바꾸면 어떻게 되나요? 사진의 실제 대상과 예측 라벨을 대조하세요.")
    part("5. 모델 교체 및 인수인계",dict(swaps=v.get("swaps"), handoff=share, history=exchanges) if share or v or exchanges else None,"교체 전후 모델과 값, 보존한 날짜와 단위, 전달자 및 원복 결과를 적으세요.")
    part("6. 호출 경로와 오류",dict(paths=list(v["paths"]),invalid_422=v["invalid"],unavailable=v["unavailable"],restored=v["restored"]) if v else None,"실제 HTTP 대조 결과도 적으세요. 422와 503을 각각 어느 팀에 어떤 증거와 함께 전달하나요?")
    part("7. 실제 HTTP 응답",load(out,"http.json"),"서버와 로컬이 같은 입력과 모델로 응답했나요?")
    path=out/("report_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".md")
    with path.open("x",encoding="utf8") as fp:fp.write("\n".join(rows)+"\n")
    print(path)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--run", type=Path, help="보고할 학습 폴더. 기본 POWER_DIR 또는 run4")
    report(result_dir(p.parse_args().run))
