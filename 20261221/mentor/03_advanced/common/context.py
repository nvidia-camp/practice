"""프로젝트 설정, 원천 및 중간 산출물의 연결을 관리합니다."""

from dataclasses import dataclass
from pathlib import Path
import json
import hashlib
import pandas as pd
from common.config import (
    ROOT,
    DATA,
    IRIS,
    sha256,
    read_json,
    write_json,
    logical_path,
    save_csv,
    output,
)
from common.loaders import load_table


@dataclass
class Context:
    source: Path
    schema: dict
    raw: pd.DataFrame
    source_hash: str
    schema_hash: str
    source_url: str
    source_note: str

    def evidence(self):
        return {
            "source": logical_path(self.source),
            "source_sha256": self.source_hash,
            "schema_sha256": self.schema_hash,
            "rules_version": self.schema["version"],
            "source_url": self.source_url,
            "source_note": self.source_note,
        }


def get_context(project=None):
    path = Path(project) if project else ROOT / "project.json"
    if not path.is_absolute():
        path = ROOT / path
    cfg = read_json(path)
    source_name = cfg.get("source")
    if source_name:
        source = Path(source_name)
        if not source.is_absolute():
            source = ROOT / source
        if not cfg.get("source_url") or not cfg.get("source_note"):
            raise ValueError(
                "직접 수집 데이터의 출처와 이용조건 검토 내용을 project.json에 기록하세요."
            )
    else:
        source = IRIS
    schema_path = ROOT / cfg["schema"]
    schema = read_json(schema_path)
    check_schema(schema)
    # 파일 이름이 그대로여도 내용은 바뀔 수 있습니다. 원천을 읽기 전과 후의 SHA-256을 대조합니다.
    # 이 해시는 바이트 단위의 변화만 찾습니다. 측정값이 사실인지까지 입증하지는 않습니다.
    source_hash = sha256(source)
    raw = load_table(source, schema["format"], schema.get("records_key"))
    if sha256(source) != source_hash:
        raise ValueError("읽는 중 원천이 변경되었습니다.")
    if raw.empty or list(raw.columns) != schema["required"]:
        raise ValueError(
            f"빈 입력 또는 Schema 불일치. 실제 열: {list(raw.columns)} / 기대 열: {schema['required']}"
        )
    if raw.map(lambda v: isinstance(v, (list, dict))).any().any():
        raise ValueError("중첩 배열/객체 열은 별도 Flattening 후 사용하세요.")
    return Context(
        source.resolve(),
        schema,
        raw,
        source_hash,
        sha256(schema_path),
        cfg.get("source_url", ""),
        cfg.get("source_note", ""),
    )


def check_schema(s):
    cols = s["required"]
    numeric = s["numeric"]
    positive = s["numeric_positive"]
    label = s.get("label")
    lookup = s.get("lookup", [])
    if (
        not cols
        or len(set(cols)) != len(cols)
        or any(not isinstance(c, str) or not c for c in cols)
    ):
        raise ValueError("required 열 목록 확인")
    if set(cols) & {"sample_id", "reject_reason", "_merge"}:
        raise ValueError("예약 열 이름 사용 금지")
    if not set(positive) <= set(numeric) <= set(cols):
        raise ValueError("numeric/positive 열 정의 확인")
    if label is not None and label not in cols:
        raise ValueError("label 열 정의 확인")
    if s.get("allowed_target") is not None and label is None:
        raise ValueError("allowed_target에는 label이 필요합니다.")
    if lookup:
        keys = [r["key"] for r in lookup]
        if any(not isinstance(r.get("name"), str) or not r["name"].strip() for r in lookup):
            raise ValueError("Lookup name은 비어 있지 않은 문자열로 정의하세요.")
        if (
            label is None
            or len(set(keys)) != len(keys)
            or s["lookup_field"] in cols + ["sample_id", "reject_reason", "_merge"]
        ):
            raise ValueError("Lookup key 중복 또는 설정 오류")
        if s.get("allowed_target") is None or set(keys) != set(s["allowed_target"]):
            raise ValueError("Lookup과 허용 라벨이 일치해야 합니다.")
    reserved = set(cols) | {"sample_id", "reject_reason", "_merge", s.get("lookup_field")}
    for f in s["features"]:
        if f["name"] in reserved or f["op"] not in {"mul", "div", "add", "sub"}:
            raise ValueError("Feature 이름 또는 연산 오류")
        if not {f["left"], f["right"]} <= set(numeric) - {label}:
            raise ValueError("Feature는 원천 수치 입력만 사용합니다(라벨 제외).")
        reserved.add(f["name"])
    if s["analysis_column"] not in set(numeric) - {label}:
        raise ValueError("analysis_column은 수치 입력 열이어야 합니다.")
    if s["duplicate_policy"] != "review" or s["invalid_policy"] != "quarantine":
        raise ValueError("오늘의 정책은 중복 후보 검토, 오류 행 격리입니다.")


def record_stage(ctx, folder, names):
    """후속 교시에서 이전 파일이 같은 원천·규칙으로 생성됐는지 검사할 수 있도록 기록."""
    if sha256(ctx.source) != ctx.source_hash:
        raise ValueError("원천 변경 발견: 결과 사용 중단")
    data = {**ctx.evidence(), "files": {n: sha256(folder / n) for n in names}}
    write_json(folder / "stage_manifest.json", data)
    return data


# 4교시 정제본부터 앞 교시의 기록, 현재 원천과 스키마, 요청한 파일의 해시를 순서대로 확인합니다.
# 따라서 스키마를 바꾸고 6교시만 다시 실행하면 5교시 가공본이 거부됩니다.
def load_stage(ctx, period, name):
    folder = output(period)
    try:
        manifest = read_json(folder / "stage_manifest.json")
    except FileNotFoundError as e:
        raise FileNotFoundError(f"먼저 {period}교시 실습을 완료하세요.") from e
    if any(manifest.get(k) != v for k, v in ctx.evidence().items()):
        raise ValueError(
            f"{period}교시 결과의 원천/Schema가 다릅니다. 해당 교시를 다시 실행하세요."
        )
    path = folder / name
    if sha256(path) != manifest["files"].get(name):
        raise ValueError(f"{period}교시 파일 변경 발견: {name}")
    # CSV 재로딩 시 원천 문자열 필드 및 라벨의 선행 0을 보존합니다.
    string_cols = {c: str for c in ctx.schema["required"] if c not in ctx.schema["numeric"]}
    # Lookup의 결과명도 문자열입니다. "001"·"002" 같은 이름이 정수로 변하지 않도록 합니다.
    if ctx.schema.get("lookup"):
        string_cols[ctx.schema["lookup_field"]] = str
    return pd.read_csv(
        path, dtype=string_cols, encoding="utf-8-sig", keep_default_na=False, na_values=[""]
    )


def begin_stage(period):
    """교시를 재실행하면 이전 결과는 보존하되 이후 교시의 연결 증빙은 무효화합니다."""
    from common.config import PERIODS

    # 앞 단계 결과를 다시 만들 때 후속 교시를 재실행하도록 유도합니다.
    # 실패하더라도 이전 manifest를 정상 결과처럼 사용할 수 없습니다.
    for index in range(period, 8):
        manifest = ROOT / PERIODS[index - 1] / "outputs" / "stage_manifest.json"
        if manifest.exists():
            stale = manifest.with_name("stage_manifest.previous.json")
            manifest.replace(stale)
    return output(period)
