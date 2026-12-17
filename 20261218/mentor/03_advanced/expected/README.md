# 강사용 결과 예시

실습 결과는 각 교시의 `outputs/`에서 찾습니다. 이 폴더는 결과를 비교할 때 사용하는 강사용 참고본입니다. 실행 ID와 경로는 실행할 때마다 달라질 수 있습니다.

- 1교시　`statistics/statistics.json`에서 원래 측정값과 두 가지 변경 실험의 결과를 비교합니다.
- 2교시　`inspection/inspection.json`에서 원천별 행 수와 기본 구조를 확인합니다. 응용·심화에서는 `catalog_inspection/`도 살펴봅니다.
- 3~5교시　`collection_*/`에서 오프라인 실행의 증빙을 확인합니다. 날씨와 지진을 호출하지 않고 HTML과 Iris만 처리했으므로 전체 상태는 partial입니다.

선택 과제를 포함한 동작 검사는 난이도 폴더에서 `python check.py --all`로 다시 실행할 수 있습니다.

## 이번 검수의 실행 기록

- [통계 분석 실행 결과](statistics/statistics.json)와 [제공 파일 검사 결과](inspection/inspection.json)
- [개별 실행 기록 재사용](collection_ybfb_mlb/run_summary.json)과 [오프라인 원천 이력](collection_h59b5say/collection_manifest.json)
- [선택 과제를 포함한 검사 로그](test_console.txt)에서 50건을 확인할 수 있습니다.
- 수집 결과보고서와 카탈로그는 오프라인 실행 ID `collection_h59b5say`를 사용합니다. 두 실행 모두 API를 실제로 호출하지 않았습니다.
