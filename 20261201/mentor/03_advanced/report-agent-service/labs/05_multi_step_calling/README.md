# 실습 05 — Multi-step Calling

프로젝트 루트에서 실행. 앞 단계 TODO를 완료하세요.

## 구현 위치
- D32-A05-01 · `tools/verify.py`: 선행 검색 첫 ID를 추출하세요.
- D32-A05-02 · `tools/verify.py`: 후속 상세 조회의 ID를 대조하세요.
- D32-A05-03 · `tools/verify.py`: 반복 검색 대상 변경을 검사하세요.
- D32-A05-04 · `tools/verify.py`: 응답 Trace에서 선행 결과 순서를 검사하세요. 서버는 Model 라운드도 별도로 검사합니다.

## 실행
```bash
python -m tools.run_lab 05 --live --allow-paid-llm
```
실제 실행에 실패하면 정상 완료로 기록하지 않습니다. Fixture 검사와 Live 실행은 별개입니다. `--report-id`, `--keyword`, `--missing-id`로 실제 DB에 맞게 조정합니다.

## 강의 대응
32페이지 · 15분.

## 실행 결과 확인
`outputs/live_05_T06.json, live_05_T07.json, lab_05_live.json`

T06 제목 첫 ID와 후속 상세 ID 일치; T07 rag_search + lookup_status 모두 found. T07의 순서는 고정하지 않는다.

## 현업 포인트
Scope는 선행 ToolMessage와 Ledger가 다음 Model 호출에 반영된 뒤 ID를 허용한다. HTTP Trace 순서만으로 모델 라운드를 증명할 수 없고 서버 Validator가 별도 검사한다.
