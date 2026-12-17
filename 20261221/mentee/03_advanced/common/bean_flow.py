"""12/18 원천을 대조하고 검토 자료를 12/23에 전달합니다. 외부 접속은 없습니다."""
import sys
import shutil
import tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from common.config import ROOT, PERIODS, DRY_BEAN, read_json, write_json, save_csv, sha256

# 제공 코드. 원천의 파일 이름과 SHA-256을 모두 고정하여 다른 버전이 섞이는 것을 막습니다.
EXPECTED = "a9efa69741c6c5d95167c962a13da23a456f7e940402a5add12639790e01f714"
COUNTS = {"BARBUNYA": 1322, "BOMBAY": 522, "CALI": 1630, "DERMASON": 3546,
          "HOROZ": 1928, "SEKER": 2027, "SIRA": 2636}
SCHEMA = ROOT / PERIODS[1] / "schema.drybean.json"
PROJECT = ROOT / "project.drybean.json"
SAVE = ROOT / "outputs/dry_bean"
RAW = ROOT / "data/raw/own/Dry_Bean_Dataset.xlsx"
MAP = ROOT / PERIODS[7] / "mapping.drybean.json"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load_step(period):
    # 필요한 교시만 그 시점에 가져옵니다. 뒤 교시의 빈 답은 앞 교시를 막지 않습니다.
    sys.path.insert(0, str(ROOT / PERIODS[period - 1]))


def read_source():
    require(RAW.is_file(), "원천 사본이 없습니다. python dry_bean.py inspect부터 실행하세요.")
    require(sha256(RAW) == EXPECTED, "Dry Bean 원천 사본의 SHA-256이 달라졌습니다. 원본을 확인하세요.")
    schema = read_json(SCHEMA)
    with pd.ExcelFile(RAW, engine="openpyxl") as book:
        require(book.sheet_names == ["Dry_Beans_Dataset", "Citation_Request"], "시트 구성이 다릅니다.")
        frame = book.parse("Dry_Beans_Dataset")
    # Class까지 포함해야 필드가 17개입니다. 식별자는 비교가 끝날 때까지 따로 둡니다.
    require(frame.shape == (13611, 17) and list(frame) == schema["required"], "원본 열 순서와 행 수를 확인하세요.")
    require(list(frame)[:-1] == schema["numeric"] and schema["label"] == "Class", "16개 수치열과 Class를 대조하세요.")
    require(schema["duplicate_policy"] == "review" and schema["features"] == [], "검토 단계의 중복·파생 규칙을 확인하세요.")
    require(not frame.isna().any().any() and frame.Class.value_counts().to_dict() == COUNTS, "결측 또는 품종 수가 다릅니다.")
    values = frame[schema["numeric"]].to_numpy(float)
    require(np.isfinite(values).all() and (values > 0).all(), "유한한 양수 조건을 확인하세요.")
    return frame


def import_source(day18):
    source, record = DRY_BEAN, None
    origin = "bundled_12_18_v4"
    if day18 is not None:
        # 사용자가 선택한 원천에 문제가 있다면 다른 파일로 조용히 대체하지 않습니다.
        folder = day18.expanduser().resolve()
        source = folder / "data/raw/files/Dry_Bean_Dataset.xlsx"
        logs = list((folder / "01_data_exploration/outputs").glob("*/inspection.json"))
        require(source.is_file() and logs, "12/18 난이도 폴더에 원천 사본과 1교시 inspection.json이 모두 필요합니다.")
        path = max(logs, key=lambda p: p.stat().st_mtime_ns)
        info = read_json(path)["dry_bean"]
        require(info["sha256"] == EXPECTED and info["rows"] == 13611 and info["feature_count"] == 16
                and info["label"] == "Class" and info["class_counts"] == COUNTS
                and info["missing_cells"] == 0 and info["duplicate_candidates"] == 136
                and info["duplicate_excess"] == 68, "12/18 최신 검사 기록이 배포 원천과 다릅니다.")
        record = sha256(path)
        origin = "day18_working_copy"
    require(sha256(source) == EXPECTED, "12/18 원천 해시가 일치하지 않습니다. 수정하지 않은 파일을 선택하세요.")
    RAW.parent.mkdir(parents=True, exist_ok=True)
    if RAW.exists():
        require(sha256(RAW) == EXPECTED, "기존 사본을 덮어쓰지 않습니다. 사본을 보존한 뒤 원인을 확인하세요.")
    else:
        with source.open("rb") as src, RAW.open("xb") as dst:
            shutil.copyfileobj(src, dst)
    return origin, record


def inspect(day18):
    load_step(1)
    from bean_profile import describe_beans
    origin, record = import_source(day18)
    frame = read_source()
    rows, missing, counts = describe_beans(frame)
    require((rows, missing, counts) == (13611, 0, COUNTS), "1교시 행 수, 결측 셀 수, 품종별 빈도를 확인하세요.")
    report = {"origin": origin, "inspection_sha256": record, "source_sha256": EXPECTED,
              "schema_sha256": sha256(SCHEMA), "source_url": read_json(PROJECT)["source_url"],
              "sheet": "Dry_Beans_Dataset", "columns": list(frame), "rows": int(rows),
              "missing_cells": int(missing), "class_counts": {k: int(v) for k,v in counts.items()}}
    write_json(SAVE / "profile.json", report)
    print("1교시 ·", origin, "· 13,611행 × 17열 · 결측 0 · 7품종")
    print("원본 SHA-256", EXPECTED)


def candidates(frame):
    load_step(3)
    from bean_duplicates import mark_duplicates
    mask, extra = mark_duplicates(frame)
    require(isinstance(mask, pd.Series) and mask.equals(frame.duplicated(keep=False)),
            "3교시 · 식별자를 빼고 전체 17열을 비교하세요. 첫 행도 후보에 포함합니다.")
    group = frame.loc[mask].copy()
    group.insert(0, "sample_id", group.index + 1)
    require(len(group) == 136 and extra == 68, "후보 행과 각 묶음의 초과 행을 구분하세요.")
    return group


def review():
    frame = verify_stage(1)
    group = candidates(frame)
    save_csv(group, SAVE / "candidates.csv")
    write_json(SAVE / "review.json", {"profile_sha256": sha256(SAVE / "profile.json"),
        "candidates_sha256": sha256(SAVE / "candidates.csv"), "duplicate_candidates": len(group),
        "duplicate_excess": 68, "deleted": 0, "status": "review_required"})
    print("3교시 · 동일한 68쌍 · 후보 136행 · 초과 68행 · 삭제 0행")


def verify_stage(period):
    frame = read_source()
    report = read_json(SAVE / "profile.json")
    require(report["source_sha256"] == EXPECTED and report["schema_sha256"] == sha256(SCHEMA)
            and report["rows"] == len(frame) and report["columns"] == list(frame)
            and report["class_counts"] == COUNTS and report["missing_cells"] == 0
            and report["sheet"] == "Dry_Beans_Dataset" and report["source_url"] == read_json(PROJECT)["source_url"]
            and ((report["origin"] == "day18_working_copy" and len(report["inspection_sha256"]) == 64)
                 or (report["origin"] == "bundled_12_18_v4" and report["inspection_sha256"] is None)),
            "1교시 Dry Bean 검사 기록을 다시 확인하세요.")
    if period >= 3:
        info = read_json(SAVE / "review.json")
        require(info["profile_sha256"] == sha256(SAVE / "profile.json") and info["deleted"] == 0
                and info["candidates_sha256"] == sha256(SAVE / "candidates.csv")
                and (info["duplicate_candidates"],info["duplicate_excess"]) == (136,68)
                and info["status"] == "review_required", "3교시 review를 다시 실행하세요.")
        compare(pd.read_csv(SAVE / "candidates.csv", float_precision="round_trip"), candidates(frame).reset_index(drop=True))
    if period == 8:
        pointer = read_json(SAVE / "latest.json")
        pack = SAVE / pointer["folder"]
        require(pack.resolve().parent == SAVE.resolve() and pack.name.startswith("handoff_"), "전달 위치 오류")
        require(sha256(pack / "handoff.json") == pointer["sha256"], "전달 기록 변경")
        verify_pack(pack, frame)
    return frame


def compare(actual, expected):
    # 이진 실수를 CSV로 다시 읽을 때 생기는 반올림만 허용합니다. ID와 품종은 정확히 대조합니다.
    pd.testing.assert_frame_equal(actual, expected, check_dtype=False, check_exact=False, rtol=1e-12, atol=1e-12)
    require(list(actual.sample_id) == list(expected.sample_id) and actual.Class.equals(expected.Class),
            "식별자와 품종을 원본 순서대로 유지하세요.")


def verify_pack(pack, frame):
    load_step(8)
    from verify_outputs import verify
    from bean_transfer import select_columns
    run = pack / "drybean"
    verify(run)
    manifest = read_json(run / "preprocessing_manifest.json")
    quality = read_json(run / "quality_report.json")
    info = read_json(pack / "handoff.json")
    for obj in [manifest, quality]:
        require(obj["source_sha256"] == EXPECTED and obj["schema_sha256"] == sha256(SCHEMA)
                and obj["status"] == "review_required" and obj["approved"] is False
                and obj["processed_rows"] == len(frame) and obj["processed_columns"] == 18
                and obj["rejected_rows"] == 0 and obj["duplicate_candidates"] == 136, "전달 상태·건수·해시 불일치")
    require(quality["duplicate_excess"] == 68 and manifest["delivery"] == "review_only", "검토용으로만 전달하세요.")
    require(sha256(pack / "data/raw/own" / RAW.name) == EXPECTED and sha256(RAW)==EXPECTED, "원천 파일이 다릅니다.")
    require(info["review_sha256"] == sha256(SAVE / "review.json") and info["source_sha256"] == EXPECTED
            and info["processed_sha256"] == sha256(run / "processed.csv")
            and info["manifest_sha256"] == sha256(run / "preprocessing_manifest.json")
            and info["mapping_sha256"] == sha256(pack / "data/mapping.drybean.json") == sha256(MAP)
            and info["project_sha256"] == sha256(pack / "project.drybean.json")
            and info["approved"] is False, "인수인계 파일이 변경되었습니다.")
    mapping = read_json(MAP)
    cols = ["sample_id", *frame.columns]
    require(mapping["id_field"]=="sample_id" and list(mapping["fields"])==cols and
            list(mapping["fields"].values()) == ["int"] + ["float"]*16 + ["str"], "12/23 매핑을 확인하세요.")
    actual = pd.read_csv(run / "processed.csv", float_precision="round_trip")
    expected = frame.copy()
    expected.insert(0, "sample_id", np.arange(1, len(frame)+1))
    require(list(actual)==cols and pd.api.types.is_integer_dtype(actual.sample_id), "전달 표의 18열 순서 및 정수 ID 확인")
    compare(actual,expected)
    selected = select_columns(actual, read_json(SCHEMA))
    require(isinstance(selected,pd.DataFrame) and list(selected)==cols[1:-1] and selected.shape==(len(frame),16),
            "8교시 · 입력 특성 16개만 원본 순서대로 선택하세요.")
    pd.testing.assert_frame_equal(selected,actual[cols[1:-1]])
    print("검증 통과 · 원천과 13,611행 × 18열 일치 · 학습 입력 16개 · review_required · approved=false")


def handoff():
    frame = verify_stage(3)
    load_step(8)
    from run_preprocessing import run
    pack = Path(tempfile.mkdtemp(prefix="handoff_", dir=SAVE))
    # 기본 Iris의 6교시 산출물과 비교하지 않습니다. Dry Bean은 원본 13,611행과 직접 대조합니다.
    run_dir, manifest = run(PROJECT, destination=pack)
    require(manifest["status"] != "failed", manifest.get("error", "전처리 실패"))
    dest = pack / "drybean"
    run_dir.rename(dest)
    (pack / "data/raw/own").mkdir(parents=True)
    shutil.copyfile(RAW, pack / "data/raw/own" / RAW.name)
    shutil.copyfile(MAP, pack / "data/mapping.drybean.json")
    shutil.copyfile(ROOT / PERIODS[7] / "project.day23.json", pack / "project.drybean.json")
    shutil.copyfile(ROOT / "Dry_Bean_인계.md", pack / "README.md")
    write_json(pack / "handoff.json", {"source_sha256": EXPECTED, "review_sha256": sha256(SAVE / "review.json"),
        "manifest_sha256": sha256(dest / "preprocessing_manifest.json"), "processed_sha256": sha256(dest / "processed.csv"),
        "mapping_sha256": sha256(pack / "data/mapping.drybean.json"), "project_sha256": sha256(pack / "project.drybean.json"),
        "profile":read_json(SAVE / "profile.json"), "status": "review_required", "approved": False})
    verify_pack(pack, frame)
    # 검증을 마친 폴더만 최근 성공 결과로 등록합니다. 앞선 실행은 지우지 않습니다.
    temp = SAVE / (pack.name + ".tmp")
    write_json(temp, {"folder": pack.name, "sha256": sha256(pack / "handoff.json")})
    temp.replace(SAVE / "latest.json")
    print("12/23 검토용 폴더",pack.relative_to(ROOT).as_posix())
