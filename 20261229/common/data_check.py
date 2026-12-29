"""12/29 공통 자료를 출처표와 대조합니다. 개인 자료는 기존 분할·중복 검사로 확인합니다."""
import csv
from collections import Counter
from pathlib import Path

REFERENCE = "2c93c91cc0958a3823961472a69b61fd4e3cc2ae237c39ae6ddbf3251652cc78"
LABELS = "Bear Bird Cat Dog Elephant Frog Horse Lion Monkey Tiger".split()


def verify(root, signature, observed):
    # 수업용 사진만 출처표와 대조합니다. 개인 자료는 --root로 별도 지정합니다.
    source = root / "sources.csv"
    if root.resolve() != (Path(__file__).resolve().parent / "data").resolve() and signature != REFERENCE:
        print("개인 자료 · 공통 2,000장 기준과 별도로 검사합니다.")
        return
    if not source.is_file():
        raise ValueError("data/sources.csv가 없습니다. 제공한 폴더 전체를 다시 풀어 주세요.")
    with source.open(encoding="utf-8-sig", newline="") as fp:
        rows = list(csv.DictReader(fp))
    expected = Counter({(s, label): size for s, size in
                        [("train", 120), ("valid", 40), ("test", 40)] for label in LABELS})
    if len(rows) != 2000 or Counter((r.get("split"), r.get("class")) for r in rows) != expected:
        raise ValueError("출처표는 범주마다 훈련 120장, 검증 40장, 시험 40장이어야 합니다.")
    for key in ("path", "ImageID", "AuthorProfileURL", "sha256"):
        if len({r.get(key) for r in rows if r.get(key)}) != 2000:
            raise ValueError("출처표의 중복 또는 누락 항목을 확인하세요. " + key)
    for r in rows:
        rel = f"{r['split']}/{r['class']}/{r['ImageID']}.jpg"
        if (r["path"] != rel or observed.get(r["sha256"]) != rel
                or not all(r.get(k) for k in ("Author", "OriginalLandingURL", "change"))
                or r.get("License") != "https://creativecommons.org/licenses/by/2.0/"):
            raise ValueError("출처표와 사진의 경로, 지문 또는 출처 정보가 다릅니다. " + rel)
    if signature != REFERENCE:
        raise ValueError("수업 자료의 분할이나 내용이 바뀌었습니다. 원본을 다시 풀어 주세요.")
    print("출처표와 파일 대조 통과 · 10개 범주 × 200장 · 중복 파일 0장")
