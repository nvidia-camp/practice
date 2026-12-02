"""로컬 산출물 및 안전한 출력 및 실행 계약."""
from pathlib import Path
import json
import re
from app.services.errors import ServiceError, ERRORS, reason_key, safe_diagnostic

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'outputs'

def save(name, value):
    path = OUTPUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    print('저장:', path.relative_to(ROOT))
    return path

def require(condition, reason):
    if not condition:
        raise ServiceError('OUTPUT_CONTRACT_ERROR', reason)

def safe_error(exc):
    if isinstance(exc, ServiceError):
        return exc.envelope()
    # 원본 예외와 DB URL/키/본문은 외부 출력에 포함하지 않는다.
    return {'error': {'code': 'LOCAL_EXECUTION_ERROR', 'type': type(exc).__name__}}


# 테스트용 출력: HTTP 계약은 그대로 두고 로컬 결과 JSON에 진단 정보만 추가한다.
def failure(exc, **context):
    if 'required_tools' in context and 'response' in context:
        found = {t['tool'] for t in context['response'].get('tool_trace', []) if t['status']=='found'}
        context['required_tools_not_found'] = sorted(set(context['required_tools']) - found)
    return {**safe_error(exc), 'diagnostic': {**context, **safe_diagnostic(exc)}}


def print_failure(result):
    print('\n===== D33 오류 진단 =====')
    print(json.dumps({k: result[k] for k in ('error', 'diagnostic') if k in result}, ensure_ascii=False, indent=2))
    print('========================\n')


def raise_remote_error(raw, fallback, http=None):
    """서버가 반환한 안전한 오류 코드와 reason만 보존. 임의 메시지/본문은 복사하지 않는다."""
    error = raw.get('error') if isinstance(raw, dict) else None
    if isinstance(error, dict) and isinstance(error.get('code'), str) and error['code'] in ERRORS:
        details = error.get('details')
        details = details if isinstance(details, dict) else {}
        reason = details.get('reason')
        exc = ServiceError(error['code'], reason if reason_key(reason) else None, details.get('retryable') is True)
    else:
        exc = ServiceError('OUTPUT_CONTRACT_ERROR', fallback)
    if http is not None:
        exc.http_diagnostic = http
    raise exc


def expect_http(response, expected, reason):
    if response.status_code == expected:
        return
    try:
        raw = response.json()
    except (ValueError, TypeError):
        raw = None
    raise_remote_error(raw, reason, {'expected': expected, 'actual': response.status_code, 'check': reason,
                                   'note':'서버 원래 발생 위치와 세부 비교 결과는 서버 터미널에서 확인하세요.'})


def check_response_error(raw):
    # Network에서 복사한 것이 성공 응답 대신 오류 JSON인 경우에도 원래 분류를 보존한다.
    if isinstance(raw, dict) and isinstance(raw.get('error'), dict):
        raise_remote_error(raw, 'capture_error_response')


def response_summary(raw):
    """업무 상태, 필수 검증 flag, Tool 이름/상태만. 보고서 본문과 질문은 제외."""
    if not isinstance(raw, dict):
        return {'body_type': type(raw).__name__}
    tools = {'rag_search','lookup_status','search_by_title','get_report_detail','count_reports_by_category'}
    result = {}
    status = raw.get('status')
    if isinstance(status, str) and status in ('completed','insufficient_evidence','incomplete'):
        result['status'] = status
    flags = raw.get('validation')
    if isinstance(flags, dict):
        result['validation'] = {k: flags[k] for k in ('citations_match_context','required_tools_observed') if type(flags.get(k)) is bool}
    trace = raw.get('tool_trace')
    if isinstance(trace, list):
        result['tool_trace'] = [{'tool': t['tool'], 'status': t['status']} for t in trace[:20]
            if isinstance(t, dict) and isinstance(t.get('tool'), str) and t['tool'] in tools
            and isinstance(t.get('status'), str) and t['status'] in ('found','not_found','error')]
    if isinstance(raw.get('sources'), list):
        result['source_count'] = len(raw['sources'])
    return result
