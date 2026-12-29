# Day 07 · 12월 29일 CNN과 전이학습

ZIP 전체를 한 번만 풀어 주세요. **수강생은 `mentee`, 강사는 `mentor`**에서 같은 번호의 난이도 폴더를 엽니다. 사진과 가중치는 `common` 한 곳에서 함께 사용합니다.

- [강의자료 열기](common/docs/20261229_Day07_AI_Core_CNN_강의자료_v5.html) · 파일 탐색기에서 `common/docs`의 HTML을 브라우저로 열어도 됩니다.
- [수강생 시작 안내](common/README_START.md) · 환경 준비와 실습 순서
- [강사 진행 안내](mentor/INSTRUCTOR_GUIDE.md) · 풀이, 실측 예시와 검수 기록

## VS Code에서 열 폴더

| 난이도 | 수강생 | 강사 | 문항 |
|---|---|---|---:|
| Basic | [mentee/01_basic](mentee/01_basic/README.md) | [mentor/01_basic](mentor/01_basic/README.md) | 19 |
| Intermediate | [mentee/02_intermediate](mentee/02_intermediate/README.md) | [mentor/02_intermediate](mentor/02_intermediate/README.md) | 27 |
| Advanced | [mentee/03_advanced](mentee/03_advanced/README.md) | [mentor/03_advanced](mentor/03_advanced/README.md) | 34 |

## 실습 순서

1. [공통 안내](common/README_START.md)를 읽고 선택한 난이도의 `guides/00_자료준비.md`를 따릅니다. Git Bash에서 `python vision.py check`와 `python vision.py weights`로 사진과 가중치를 먼저 확인합니다.
2. 1~4교시는 `s01_image.py`부터 `s04_model.py`까지 한 교시씩 완성하고 `reports/관찰기록.md`에 기록합니다. TODO 번호에는 날짜, 난이도, 교시, 문항 순서가 표시됩니다.
3. 5~6교시는 첫 CNN과 사전학습 모델의 분류기를 훈련합니다. 7교시는 `s07_finetune.py`와 `my_cnn.py` 두 파일을 완성한 뒤 미세조정과 직접 설계한 CNN 훈련을 진행합니다. 명령은 각 난이도 `README.md` 순서를 따릅니다.
4. 8교시는 `s08_evaluate.py`를 완성합니다. `python vision.py compare`가 출력한 시험 명령을 한 번 실행합니다. 검증으로 선정한 모델과 MyCNN을 함께 평가합니다. 각 결과를 `reports/실험결과보고서.md`에 따로 적습니다.
5. 12/30에 사용할 두 폴더를 보관하세요. 직접 만든 CNN은 `runs/day30_project`, 채택 모델은 `runs/day30`입니다. 연결 방법은 선택한 난이도의 `guides/09_AI_Core_인계.md`에 있습니다.

## 경로와 실행 명령

- `common/data`에는 [실습 사진 2,000장과 출처](common/data/README.md)가 있습니다. `common`, `mentor`, `mentee`를 같은 위치에 둡니다.
- 5교시의 모델 이름에는 폴더 번호를 붙이지 않습니다. 예를 들어 `03_advanced`에서는 `python vision.py advanced`를 실행합니다.
- 결과는 선택한 난이도 안의 `runs`에 저장됩니다. 이전 실습의 결과와 섞이지 않도록 새 경로에 압축을 푸세요.
