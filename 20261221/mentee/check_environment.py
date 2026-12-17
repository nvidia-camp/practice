"""Day02 실행 전 점검. TODO는 실행하지 않고 환경 및 파일만 검사합니다."""

import sys
import os
import hashlib
from dotenv import dotenv_values
import importlib
from pathlib import Path
from zipfile import ZipFile

ROLE = Path(__file__).resolve().parent
ROOT = ROLE.parent


def main():
    errors = []
    print("Python:", sys.version.split()[0], "실행 파일:", sys.executable)
    if sys.version_info < (3, 10):
        errors.append("Python 3.10 이상 필요")
    for name in ["numpy", "pandas", "matplotlib", "openpyxl"]:
        try:
            mod = importlib.import_module(name)
            print(name, getattr(mod, "__version__", "version unknown"))
            version = tuple(int(part) for part in mod.__version__.split(".")[:2] if part.isdigit())
            minimum = {
                "numpy": (1, 26),
                "pandas": (2, 1),
                "matplotlib": (3, 7),
                "openpyxl": (3, 1),
            }[name]
            maximum = {"numpy": 3, "pandas": 4, "matplotlib": 4, "openpyxl": 4}[name]
            if version < minimum or version[0] >= maximum:
                errors.append(f"{name} 버전이 requirements.txt 범위 밖입니다.")
        except Exception as exc:
            errors.append(f"{name}: {exc}")
    config = dotenv_values(Path.cwd() / ".env", encoding="utf-8-sig", interpolate=False)
    if config.get("DATASETS_ROOT") and not os.getenv("DATASETS_ROOT"):
        os.environ["DATASETS_ROOT"] = config["DATASETS_ROOT"]
    data = (
        Path(os.environ.get("DATASETS_ROOT", str(ROOT / "semester_02_datasets")))
        .expanduser()
        .resolve()
    )
    try:
        lines = (data / "metadata/checksums.sha256").read_text(encoding="utf-8-sig").splitlines()
        if len(lines) != 15 or not (data / "02_semi_structured/json/cities.geojson").is_file():
            errors.append("12/18 v4 공통 원천 15개가 필요합니다. ZIP에 포함된 폴더를 확인하세요.")
        for line in lines:
            expected, rel = line.split("  ", 1)
            path = data / rel
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                errors.append(f"공통 원천 해시 불일치: {rel}")
        print("공통 데이터 검사 대상:", len(lines), "파일", data)
    except Exception as exc:
        errors.append(f"공통 데이터 경로/파일 확인: {exc}")
    for level in ["01_basic", "02_intermediate", "03_advanced"]:
        folder = ROLE / level / "reports"
        docs = list(folder.glob("*.docx")) + list(folder.glob("*.xlsx"))
        if len(docs) != 9:
            errors.append(f"{level}: 문서 9종 확인 필요")
        for doc in docs:
            try:
                with ZipFile(doc) as z:
                    if z.testzip() is not None:
                        errors.append(f"문서 손상: {doc}")
            except Exception as exc:
                errors.append(f"문서 열기 실패: {doc}: {exc}")
    if errors:
        print("환경 점검 실패:")
        for error in errors:
            print(" -", error)
        print(
            "VS Code 인터프리터를 확인하고 python -m pip install -r requirements.txt 를 실행하세요 (mentee/mentor 폴더 기준)."
        )
        return 1
    print(
        "환경·공통 데이터·문서 파일 점검 통과. Word/Excel GUI 설치 및 실제 열기는 별도 확인하세요."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
