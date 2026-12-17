# 데이터 사전 (Data Dictionary)

2026.12.16 검수 · 12/18 강사용 완성 예시 · Dry Bean · v1.0  
작성 주체　데이터 엔지니어　/　실습 기록 위치　`reports/data_dictionary.md`

**파일의 열 이름과 순서를 보존하고, 모델 입력과 정답·식별자를 구분한다.**

| 구분 | 작성 내용 |
|---|---|
| Area / ConvexArea | 콩과 볼록 껍질의 면적. 첫 행의 Area는 28,395다. |
| Perimeter / MajorAxisLength / MinorAxisLength / EquivDiameter | 둘레, 장축·단축 길이, 등가 지름. 첫 행의 Perimeter는 약 610.291이다. |
| AspectRation / Eccentricity | 원본의 축 비율과 이심률. AspectRation은 원본 철자를 그대로 사용한다. |
| Extent / Solidity / roundness / Compactness | 면적 비율과 모양을 나타내는 실수형 특성. roundness의 소문자 표기를 유지한다. |
| ShapeFactor1~4 | 형상 관련 실수 4개. 각 열을 독립적인 입력으로 유지한다. |
| Class | 문자열 정답. 첫 행은 SEKER다. 학습 CSV에서만 target으로 바꾼다. |
| sample_id | 12/21에 생성하는 본문 순번이다. 1부터 시작하므로 Excel 행 번호는 이 값에 1을 더한다. 모델 입력에서 제외한다. |

모델의 입력 열은 총 16개다. 원본 헤더의 순서는 [inspection.json](../01_basic/expected/inspection/inspection.json)의 columns에서 대조한다.

[다른 문서 보기](README.md) · [원본과 이용 조건](../../semester_02_datasets/licenses/Dry_Bean.md) · [실측 근거](../01_basic/expected/inspection/inspection.json)
