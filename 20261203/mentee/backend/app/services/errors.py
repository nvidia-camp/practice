"""Day33 오류 envelope를 CRUD 범위로 재사용한다. 원문·접속 정보를 반환하지 않는다."""
ERRORS = {
    'REPORT_NOT_FOUND': (404, '보고서를 찾을 수 없습니다.'),
    'REPORT_CONFLICT': (409, '보고서 Revision 또는 유형이 변경되었습니다. 다시 조회하세요.'),
    'WRITE_SCOPE_DENIED': (403, '현재 프로젝트에서 등록한 실습 보고서만 변경할 수 있습니다.'),
    'DB_SCHEMA_MISMATCH': (503, '기존 DB 스키마와 Day33 ERD의 쓰기 계약이 일치하지 않습니다.'),
    'INTERNAL_ERROR': (500, '서버 내부 처리 오류입니다.'),
    'VALIDATION_ERROR': (422, '입력 형식과 범위를 확인하세요.'),
    'DB_UNAVAILABLE': (503, 'DB 연결·스키마·권한을 확인하세요.'),
    'CONFIG_INVALID': (503, '환경 설정 범위를 확인하세요.'),
}
class ServiceError(Exception):
    def __init__(self,code,reason=None,retryable=False,*,diagnostic=None):
        self.code=code
        self.http_status,self.message=ERRORS[code]
        self.reason=reason; self.retryable=retryable; self.diagnostic=diagnostic
        super().__init__(code)
    def envelope(self):
        details={'reason':self.reason,'retryable':self.retryable} if self.reason else {}
        return {'error':{'code':self.code,'message':self.message,'details':details}}
