"""12/23 검토본의 네 파일을 읽기 전용으로 대조합니다. 운영 승인 상태는 바꾸지 않습니다."""
import csv
import hashlib
import json
import numpy as np
import config as C

EXPECTED = "af60566fc5a311f15a3367484232f60efae463cff688e25faf7f3a99a3b14f89"
FEATURES = ['Area', 'Perimeter', 'MajorAxisLength', 'MinorAxisLength', 'AspectRation', 'Eccentricity', 'ConvexArea', 'EquivDiameter', 'Extent', 'Solidity', 'roundness', 'Compactness', 'ShapeFactor1', 'ShapeFactor2', 'ShapeFactor3', 'ShapeFactor4']
COUNTS = {'BARBUNYA': 1322, 'BOMBAY': 522, 'CALI': 1630, 'DERMASON': 3546, 'HOROZ': 1860, 'SEKER': 2027, 'SIRA': 2636}


def require(ok, msg):
    if not ok:
        raise SystemExit("12/23 인계 검증 실패 · " + msg + " / data/custom의 원본 네 파일과 config.py를 확인하세요.")


def verify(path):
    folder = path.parent
    try:
        m = json.loads((folder / "day28_manifest.json").read_text(encoding="utf-8-sig"))
        require(m["mode"] in ("live_review", "offline_preview") and
                m["quality_status"] == "review_required" and m["training_approved"] is False,
                "검토 상태가 수업용 사본과 다릅니다.")
        require([m[k] for k in ("input_rows", "excluded_rows", "candidate_rows")] == [13611, 68, 13543]
                and m["features"] == FEATURES and m["classes"] == COUNTS and m["label"] == "target",
                "행 수, 열 순서 또는 품종별 수량 불일치")
        require(m["files"]["dry_bean.csv"] == EXPECTED and
                m["files"]["duplicate_pairs.csv"] == "1b4421eb6584af79f5ea2316e103fbbf28ef03f835bfeddc7e72d78484f3b204", "수업 기준 지문 불일치")
        for name in ("dry_bean.csv", "duplicate_pairs.csv", "README.md"):
            require(hashlib.sha256((folder / name).read_bytes()).hexdigest() == m["files"][name],
                    name + " SHA-256 불일치")
        with (folder / "duplicate_pairs.csv").open(encoding="utf-8-sig", newline="") as f:
            pairs = list(csv.DictReader(f))
        require(len(pairs) == 68 and len({p["excluded_sample_id"] for p in pairs}) == 68 and
                all(int(p["kept_sample_id"]) < int(p["excluded_sample_id"]) for p in pairs), "중복 처리 이력 오류")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        require(False, str(exc))
    print("12/23 → 12/28", m["mode"], "교육용 사본 · 13,611 − 68 = 13,543 · 운영 학습 승인 없음")


def check_table(cols, keys, x, y, duplicates):
    require(C.TARGET_COLUMN == "target" and not C.EXCLUDE_COLUMNS and cols == FEATURES
            and x.shape == (13543, 16) and np.isfinite(x).all() and duplicates == 0,
            "입력 열 또는 중복 수 오류")
    require(dict(zip(keys, np.bincount(y).tolist())) == COUNTS, "정답 분포 오류")
