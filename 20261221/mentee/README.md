# 12월 21일 · 정형 데이터 처리 · 수강생용

압축을 전부 풀고 `semester_02_datasets` 위치를 유지합니다. 아래에서 한 난이도를 골라 해당 폴더의 `README.md`와 `TODO_목록.md`를 엽니다.

| 난이도 | 과제 | 중점 |
|---|---:|---|
| `01_basic` | 23개 | 원천 탐색부터 정제·결합·검증과 인계까지 |
| `02_intermediate` | 33개 | Excel 자동 추출, 결측·이상치 처리 비교, 도시 GeoJSON과 표준화 |
| `03_advanced` | 43개 | 복수 위반 사유, 식별자 보존, 수치 허용오차와 파일 무결성 |

코드에서 `# TODO 20261221-B-01-01`처럼 날짜·난이도·교시·일련번호로 표시된 주석을 찾습니다. 같은 번호의 BEGIN과 END 사이에서 `raise NotImplementedError(...)`를 직접 작성한 코드로 교체합니다. 선택한 난이도의 해당 교시만 순서대로 채웁니다.

## 실행 환경

Windows 11의 VS Code에서 선택한 난이도 폴더를 열고 터미널 프로필을 **Git Bash**로 선택합니다. Python 3.10~3.13 가상환경을 권장합니다. 기존 가상환경을 활성화했다면 설치 단계로 넘어가세요. 처음이라면 이 폴더에서 다음 두 줄을 실행합니다.

```bash
python -m venv .venv
source .venv/Scripts/activate
```

VS Code의 `Python: Select Interpreter`에서 같은 가상환경을 선택하세요. 다음 명령으로 위치와 패키지, 공통 데이터 15개, Word·Excel 양식을 확인합니다.

```bash
python -c "import sys; print(sys.executable)"
python -m pip install -r ../requirements.txt
python ../check_environment.py
```

설치 후 필수 실습은 오프라인으로 가능합니다. `dotenv`를 찾지 못하면 같은 터미널에서 위 설치 명령을 다시 실행하세요. `python-dotenv`가 설치됩니다. API 키와 `.env` 없이도 진행할 수 있습니다.

## 두 데이터의 역할

Iris로 1~8교시 전처리 과정을 완성합니다. 1·3·8교시에는 같은 절차를 Dry Bean에 적용해 12/23의 검토 자료를 만듭니다. 기존 `project.json`이나 Iris 결과를 교체하지 않습니다.

| 교시 | Dry Bean에서 할 일 | 확인할 결과 |
|---|---|---|
| 1 | `python dry_bean.py inspect`로 출처와 품종별 건수 확인 | 13,611행 × 17열, 품종 7개 |
| 3 | `python dry_bean.py review`로 같은 행 표시 | 후보 136행, 초과 68행, 삭제 0행 |
| 8 | `python dry_bean.py handoff` 실행 후 `python dry_bean.py verify`로 검증 | 13,611행 × 18열, `review_required`, `approved=false` |

각 행은 해당 교시의 TODO를 완료한 뒤 실행합니다. `outputs/dry_bean/latest.json`에 적힌 `handoff_…` 폴더 전체가 전달 단위입니다. 표의 `sample_id`는 추적용입니다. 학습 입력에는 16개 측정값만 들어갑니다. 12/28에 동일값 한 건씩 남기기로 검토를 마치면 별도 학습용 사본은 13,543행입니다. 12/21에는 13,611행을 보존합니다.

12/18 개인 실행 이력을 연결하려면 난이도별 `README.md`의 `--day18` 예시를 확인하세요. 기본 설정은 동일한 12/18 v4 원본을 사용합니다.

## 실행과 제출 확인

매 교시 `check_progress.py`로 미완성 위치를 찾고 해당 교시의 과제와 대표 명령을 마칩니다. 예를 들어 3교시는 `python check_progress.py --through 3`을 실행하고 해당 교시 코드를 완성한 뒤 대표 명령과 `python dry_bean.py review`를 실행합니다. 마지막에 `python check_submission.py --through 3`으로 확인합니다.

8교시까지 마친 뒤 아래 두 명령을 실행합니다. 단위 테스트 32개에는 별도 임시 폴더에서 새로 실행하는 통합 검사도 포함됩니다.

```bash
python check_submission.py
python -m unittest discover -s tests -v
```

Word 6종과 Excel 3종 및 `reports/Dry_Bean_검토기록.md`의 수치와 해석은 직접 확인합니다. `문서작성안내.md`와 난이도별 `Dry_Bean_인계.md`를 참고하세요.
