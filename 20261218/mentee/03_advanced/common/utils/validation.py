"""Manifest의 원천 파일 무결성 검사; 보고서 작성 전 실행."""

from common.support import digest, safe_relative


def validate_manifest(run_dir, records):
    findings = []
    for r in records:
        status = r.get("status")
        path = r.get("raw_path")
        ok = True
        detail = "no raw body"
        if path:
            try:
                content = safe_relative(run_dir, path).read_bytes()
                # TODO 20261218-A-05-04 · 원천 파일 내용과 기록된 SHA-256 비교하기 [필수]
                # 1. content에는 검증 대상 파일에서 다시 읽은 바이트가 있습니다. r은 그 파일을 수집할 당시의 기록 사전입니다.
                # 2. digest에 원본 바이트를 전달해 현재 SHA-256을 계산하고 r의 sha256 값과 같은지 비교하세요.
                # 3. 일치 여부를 불리언 ok에 저장하세요. 해시가 없거나 다르면 거짓입니다. 기존 기록과 원본을 수정하지 마세요.
                # 확인 · 같은 파일은 integrity_ok가 참이어야 합니다. 임시 복사본에서 한 바이트만 달라져도 거짓이며 원천 누락도 별도로 기록됩니다.
                # BEGIN 20261218-A-05-04
                raise NotImplementedError("20261218-A-05-04 · 원천 파일 내용과 기록된 SHA-256 비교하기")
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
