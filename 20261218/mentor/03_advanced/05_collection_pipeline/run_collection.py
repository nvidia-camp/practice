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
    # 해설 20261218-A-05-02 · 날씨와 지진의 처리 기록을 차례로 누적하기 [필수]
    # 1. 같은 실행 폴더를 사용해야 한 번의 결과를 한 묶음으로 검증할 수 있습니다. 두 API는 설정과 파서가 서로 다릅니다.
    # 2. append는 한 사전을 한 건으로 추가합니다. 사전에 extend를 사용하면 키만 들어가서 후속 상태 조회가 실패합니다.
    # 3. 처리 기록을 누락하면 수집을 시도하지 않은 경우와 0건인 경우를 구별할 수 없습니다. 정상적인 빈 응답은 empty와 0으로 표시합니다.
    # 확인 · 최종 목록은 날씨·지진·웹·파일 순서로 네 건입니다. offline에서 앞 두 건은 not_run이고 건수는 None입니다.
    # BEGIN 20261218-A-05-02
    records.append(collect_api("weather", folder, mode))
    records.append(collect_api("usgs", folder, mode))
    # END 20261218-A-05-02
    records.append(collect_web(folder, html, html_id))
    records.append(collect_file(folder, dataset_id))
    # 해설 20261218-A-05-03 · 수집 기록을 실행별 Manifest로 저장하기 [필수]
    # 1. Path의 / 연산으로 현재 실행 폴더에 파일을 둡니다. 고정된 위치를 쓰면 재실행 결과와 이전 원천을 함께 추적하기 어렵습니다.
    # 2. write_json은 파이썬 객체를 UTF-8 JSON으로 변환합니다. 미리 직렬화하면 목록 대신 JSON 문자열 하나가 저장됩니다.
    # 3. 아래 CSV는 사람이 비교할 요약이고 Manifest는 검증의 기준입니다. 무결성 검사를 통과해도 소스별 수집 상태를 따로 확인합니다.
    # 확인 · 저장한 JSON의 최상위 값은 길이 4의 목록이어야 합니다. verify_outputs.py로 원천 경로와 해시 일치 여부를 확인하세요.
    # BEGIN 20261218-A-05-03
    write_json(folder / "collection_manifest.json", records)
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
    # 모든 소스의 상태를 확인합니다. 성공 또는 정상 0건이 일부뿐이면 partial로 남기고 빠진 원인을 보고합니다.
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
