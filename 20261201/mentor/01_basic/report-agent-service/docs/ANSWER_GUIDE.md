# 강사용 TODO 해설
실습 순서에 따른 정답 표현. 수강생용 ZIP에는 이 파일을 포함하지 않습니다.

## D32-B02-01 · `app/schemas/tool_inputs.py`
제목 검색어의 제한 타입을 지정하세요.
```python
Keyword
```
모델에게 공개하는 입력 계약과 서버의 strict 검증을 일치시킨다. 필수 인수와 허용 범위를 코드로 명확히 제한한다.

## D32-B02-02 · `app/schemas/tool_inputs.py`
상세 조회 ID 타입을 지정하세요.
```python
ReportId
```
모델에게 공개하는 입력 계약과 서버의 strict 검증을 일치시킨다. 필수 인수와 허용 범위를 코드로 명확히 제한한다.

## D32-B03-01 · `app/tools/title_tool.py`
제목 검색의 조회 상한을 전달하세요.
```python
a['limit']
```
Tool Factory는 공통 실행 경계를 통해 검증된 요청 값을 Repository에 전달한다. 모델이 생성한 임의 SQL이 아니라 고정 SELECT와 bind parameter를 사용한다.

## D32-B03-02 · `app/tools/detail_tool.py`
상세 조회 ID를 전달하세요.
```python
a['report_id']
```
Tool Factory는 공통 실행 경계를 통해 검증된 요청 값을 Repository에 전달한다. 모델이 생성한 임의 SQL이 아니라 고정 SELECT와 bind parameter를 사용한다.

## D32-B03-03 · `app/tools/count_tool.py`
API Category를 집계 함수에 전달하세요.
```python
cat
```
Tool Factory는 공통 실행 경계를 통해 검증된 요청 값을 Repository에 전달한다. 모델이 생성한 임의 SQL이 아니라 고정 SELECT와 bind parameter를 사용한다.

## D32-B04-01 · `app/agent.py`
제목 검색 Tool Factory를 등록하세요.
```python
make_title_search_tool(self.repo,scope,meter)
```
모든 Tool을 한 Agent에 등록하되 현재 요청의 Scope를 독립적으로 구성한다. 모델의 호출 제안과 실제 허용 여부는 별개이다.

## D32-B04-02 · `app/agent.py`
상세 조회 Tool Factory를 등록하세요.
```python
make_report_detail_tool(self.repo,scope,meter)
```
모든 Tool을 한 Agent에 등록하되 현재 요청의 Scope를 독립적으로 구성한다. 모델의 호출 제안과 실제 허용 여부는 별개이다.

## D32-B05-01 · `tools/verify.py`
선행 검색 첫 ID를 추출하세요.
```python
titles[0].data.rows[0].report_id
```
선행 검색에서 확인한 첫 ID와 후속 상세 ID를 대조한다. HTTP Trace는 응답 요약이며 서버에서 Model round 검증을 별도로 수행한다.

## D32-B05-02 · `tools/verify.py`
후속 상세 조회의 ID를 대조하세요.
```python
x.data.report_id == first_id
```
선행 검색에서 확인한 첫 ID와 후속 상세 ID를 대조한다. HTTP Trace는 응답 요약이며 서버에서 Model round 검증을 별도로 수행한다.

## D32-B06-01 · `tools/verify.py`
Tool 호출 예약 수와 상한을 비교하세요.
```python
summary['tool_calls'] <= settings.max_tool_calls
```
예약 수를 기준으로 상한을 검사한다. LLM 실제 성공 횟수, Token usage, 전체 요청 deadline은 각각 다른 지표이다.

## D32-B06-02 · `tools/verify.py`
Model 호출 예약 수와 상한을 비교하세요.
```python
summary['model_calls'] <= settings.max_model_calls
```
예약 수를 기준으로 상한을 검사한다. LLM 실제 성공 횟수, Token usage, 전체 요청 deadline은 각각 다른 지표이다.

## D32-B07-01 · `app/api/agent.py`
Agent Service에 현재 요청과 Meter를 전달하세요.
```python
runtime.agent.ask(request_id, body, meter)
```
FastAPI는 요청의 ID와 Meter를 생성하고 기존 Runtime의 Agent를 호출한다. 검증된 응답만 반환하며 잘못된 ID는 Runtime 호출 전에 검사한다.

## D32-B07-02 · `app/api/agent.py`
검증된 Agent 결과를 반환하세요.
```python
result
```
FastAPI는 요청의 ID와 Meter를 생성하고 기존 Runtime의 Agent를 호출한다. 검증된 응답만 반환하며 잘못된 ID는 Runtime 호출 전에 검사한다.

## D32-B08-01 · `tools/verify.py`
HTTP 200과 별도로 업무 완료 상태를 검사하세요.
```python
out.status == 'completed'
```
HTTP 200만으로 업무 완료를 인정하지 않는다. 실제 Tool과 Source ID, 결과 및 call ID의 대응을 검사한다.

## D32-B08-02 · `tools/verify.py`
필요한 Tool 실행을 검사하세요.
```python
required <= found and out.validation.required_tools_observed
```
HTTP 200만으로 업무 완료를 인정하지 않는다. 실제 Tool과 Source ID, 결과 및 call ID의 대응을 검사한다.
