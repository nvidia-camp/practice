# 데이터 수집 결과보고서 (Data Collection Report)

2026.12.16 검수 · 12/18 강사용 완성 예시 · Dry Bean · v1.0  
작성 주체　데이터 엔지니어　/　실습 기록 위치　`reports/collection_report.md`

**제공 원본 1개를 확인하고 13,611행을 보존했다. 동일값 후보 136행은 12/21 검토 대상으로 전달한다.**

| 구분 | 작성 내용 |
|---|---|
| 실행 범위 | 12/18 실습 2교시 · 제공 원천 검사 · 외부 네트워크 요청 0회 |
| 실행 명령 | `python 02_data_exploration/02_data_source.py` |
| 계획 대비 | 원본 1/1개, 데이터 13,611/13,611행, 17/17열 확인. 통합 문서의 시트 2개 중 데이터 시트는 1개다. |
| 완전성 | 측정값 16열과 정답 1열에서 빈 셀 0개. 품종 7개를 확인했다. |
| 특이사항 | 같은 값 68쌍, 검토 후보 136행, 한 행씩 남길 때의 초과분 68행. 수집에서 삭제한 행은 0개다. |
| 5교시 별도 기록 | 오프라인으로 HTML 1건·Iris 150행 확인. 날씨와 지진은 미호출로 not_run, 전체 partial이다. 원천 검사와 API 건수를 합산하지 않는다. |
| 후속 조치 | 12/21에 원본 해시를 다시 확인하고 동일값 행의 처리 기준을 기록한다. |

[실행 기록](../01_basic/expected/exploration_console.txt)에서 작업 경로를 확인했다. 5교시 결과는 [기본 난이도 결과보고서](../01_basic/reports/collection_report.md)에서 따로 확인한다.

[다른 문서 보기](README.md) · [원본과 이용 조건](../../semester_02_datasets/licenses/Dry_Bean.md) · [실측 근거](../01_basic/expected/inspection/inspection.json)
