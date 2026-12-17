"""Manifest의 원천 파일 무결성 검사; 보고서 작성 전 실행."""

from common.support import digest, safe_relative


def validate_manifest(run_dir, records):
    findings = []
    # 한 번에 한 소스의 상태, 원천 경로와 해시를 확인합니다. 비교 결과는 별도 목록에 남깁니다.
    for r in records:
        status = r.get("status")
        path = r.get("raw_path")
        ok = True
        detail = "no raw body"
        if path:
            try:
                content = safe_relative(run_dir, path).read_bytes()
                # 해설 20261218-A-05-04 · 원천 파일 내용과 기록된 SHA-256 비교하기 [필수]
                # 1. 파일명과 크기가 같아도 내용은 달라질 수 있습니다. 수집 시점의 해시와 현재 파일에서 독립적으로 계산한 값을 비교합니다.
                # 2. 원천을 디코딩하면 개행이나 인코딩이 바뀔 수 있어 read_bytes의 결과를 그대로 사용합니다. get은 기록 누락 시 None을 줍니다.
                # 3. 아래에서 파일 읽기 실패와 내용 불일치를 구분합니다. 요청 자체를 하지 않은 기록은 비교할 파일이 없으므로 상태를 함께 읽습니다.
                # 확인 · 같은 파일은 integrity_ok가 참이어야 합니다. 임시 복사본에서 한 바이트만 달라져도 거짓이며 원천 누락도 별도로 기록됩니다.
                # BEGIN 20261218-A-05-04
                ok = digest(content) == r.get("sha256")
                # END 20261218-A-05-04
                detail = "hash matched" if ok else "hash mismatch"
            except (OSError, ValueError, KeyError):
                ok = False
                detail = "file missing or invalid path"
        elif status == "success":
            ok = False
            detail = "success without raw path"
        if status in ("success", "empty") and (type(r.get("count")) is not int or r["count"] < 0):
            ok = False
            detail = "invalid count"
        findings.append(
            {"source": r.get("source"), "status": status, "integrity_ok": ok, "detail": detail}
        )
    return findings
