# 기대 결과 (교육용 기준)
201 신규 등록, 200 목록/상세/수정, stale revision 409, 삭제 200 및 상세 GET 404를 확인한다. 부모/상세/연관 데이터 검사와 기존 데이터 hash 비교를 확인한다. 기존 ID는 수정하지 않는다. Fixture 결과와 실제 HTTP 결과를 분리한다.

`outputs/lab_01_checks.json` 및 Live 가능한 단계의 `outputs/lab_01_live.json`에서 status와 개별 검사 결과를 확인한다. 실제 ID/수치/처리시간/호출 횟수는 환경에 따라 달라진다. 이 문서는 실행 결과가 아니다.
