"""실습 05 · Data Collection Pipeline (강의 58~66쪽). API + Web + File."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import argparse
from common.support import PIPELINE_OUTPUT as OUTPUT, run_folder, write_json, write_csv, utc
from importlib import import_module

collector = import_module("05_collection_pipeline.collector")
collect_api, collect_web, collect_file = (
    collector.collect_api,
    collector.collect_web,
    collector.collect_file,
)
from common.utils.validation import validate_manifest


def run(mode="reuse", html="provided", dataset_id=None, html_id=None):
    folder = run_folder(OUTPUT, "collection_")
    records = []
    # TODO 20261218-A-05-02 · 날씨와 지진의 처리 기록을 차례로 누적하기 [필수]
    # 1. folder는 이번 실행 폴더, mode는 현재 수집 방식, records는 소스별 기록을 담을 빈 목록입니다.
    # 2. collect_api에 weather와 usgs를 한 번씩 이 순서로 지정하세요. 두 호출 모두 같은 folder와 mode를 전달하세요.
    # 3. 각 반환 사전을 records의 한 항목으로 추가하세요. 실패하거나 요청하지 않은 경우도 남깁니다. 이후 웹과 파일은 제공 코드가 추가합니다.
    # 확인 · 최종 목록은 날씨·지진·웹·파일 순서로 네 건입니다. offline에서 앞 두 건은 not_run이고 건수는 None입니다.
    # BEGIN 20261218-A-05-02
    raise NotImplementedError("20261218-A-05-02 · 날씨와 지진의 처리 기록을 차례로 누적하기")
    # END 20261218-A-05-02
    records.append(collect_web(folder, html, html_id))
    records.append(collect_file(folder, dataset_id))
    # TODO 20261218-A-05-03 · 수집 기록을 실행별 Manifest로 저장하기 [필수]
    # 1. 현재 folder는 실행마다 새로 만든 디렉터리입니다. records에는 네 소스의 처리 기록이 순서대로 들어 있습니다.
    # 2. folder 아래 collection_manifest.json 경로를 만들고 위에서 가져온 write_json에 저장 경로와 records 목록을 넘기세요.
    # 3. 목록 자체를 한 번만 저장합니다. 별도 사전으로 감싸거나 문자열로 미리 바꾸지 말고 아래 요약 생성으로 이어가세요.
    # 확인 · 저장한 JSON의 최상위 값은 길이 4의 목록이어야 합니다. verify_outputs.py로 원천 경로와 해시 일치 여부를 확인하세요.
    # BEGIN 20261218-A-05-03
    raise NotImplementedError("20261218-A-05-03 · 수집 기록을 실행별 Manifest로 저장하기")
    # END 20261218-A-05-03
    # 결과보고서 작성 근거: 한 행당 소스 1개, 실제 상태와 파일 위치.
    write_csv(
        folder / "catalog_evidence.csv",
        ["source", "mode", "status", "count", "source_url", "raw_path", "sha256", "error_type"],
        [
            [
                r.get(k)
                for k in (
                    "source",
                    "mode",
                    "status",
                    "count",
                    "source_url",
                    "raw_path",
                    "sha256",
                    "error_type",
                )
            ]
            for r in records
        ],
    )
    checks = validate_manifest(folder, records)
    write_json(folder / "integrity_checks.json", checks)
    states = [r["status"] for r in records]
    summary = (
        "success"
        if all(s in ("success", "empty") for s in states)
        else "partial"
        if any(s in ("success", "empty") for s in states)
        else "incomplete"
    )
    write_json(
        folder / "run_summary.json",
        {
            "run_id": folder.name,
            "mode": mode,
            "status": summary,
            "states": states,
            "finished_at": utc(),
        },
    )
    if not all(r["integrity_ok"] for r in checks):
        raise ValueError("원천 무결성 검사 실패 · Manifest 확인")
    print("Run ID:", folder.name, "상태:", summary)
    for r in records:
        print(r["source"], r["status"], r.get("count"), r.get("error_type", ""))
    print(
        "결과보고서:",
        folder / "collection_manifest.json",
        "를 근거로 reports/collection_report.md 작성",
    )
    return folder, records


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=["reuse", "live", "snapshot", "offline"], default="reuse")
    p.add_argument("--html", choices=["provided", "usgs", "own"], default="provided")
    p.add_argument("--dataset-id", help="직접 등록한 파일 ID")
    p.add_argument("--html-id", help="직접 등록한 HTML ID")
    args = p.parse_args()
    _, rows = run(args.mode, args.html, args.dataset_id, args.html_id)
    return int(any(r["status"] == "failed" for r in rows))


if __name__ == "__main__":
    from common.progress import require

    require("20261218-A-04-01", "20261218-A-04-02", "20261218-A-04-03", "20261218-A-05-01", "20261218-A-05-02", "20261218-A-05-03", "20261218-A-05-04")
    if any(a in ("live", "snapshot", "--mode=live", "--mode=snapshot") for a in sys.argv):
        require("20261218-A-03-01", "20261218-A-03-04", "20261218-A-03-05", "20261218-A-03-02", "20261218-A-03-03")
    raise SystemExit(main())
