# 공통 모듈

`config.py`의 조회 조건과 `support.py`의 원천 복사·경로·해시 처리를 비교하세요. `api_core.py`가 응답 검증과 원천 저장을 맡고 `own_data.py`는 직접 확보한 원천을 등록합니다. `progress.py`는 과제별 작성 구간을 확인합니다.

**직접 작성**　3교시의 `utils/http_policy.py`에 20261218-A-03-01이 있습니다. 5교시의 `utils/validation.py`에 20261218-A-05-04이 있습니다. 난이도 폴더에서 `python check.py 3`와 `python check.py 5`로 각각 확인합니다.

### Dry Bean 원본 확인

`dry_bean.py`는 2교시에서 공통 XLSX의 원본 해시를 확인하고 `Dry_Beans_Dataset` 시트의 품종 수와 동일값을 집계합니다. `support.py`에서 사본의 해시가 다르다고 나오면 현재 사본을 보관한 뒤 새 배포 폴더에서 검사하세요. 원본에서 행을 삭제하지 않습니다.
