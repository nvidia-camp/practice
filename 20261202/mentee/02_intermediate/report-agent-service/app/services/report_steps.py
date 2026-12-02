"""D33 핵심 구현. 멘토는 해설, 멘티는 난이도에 맞춘 TODO를 작성한다."""
import hashlib


def common_values(draft):
    # D33-B01: Pydantic에서 검증된 값을 SQL bind parameter로 변환한다.
    # TODO D33-B01: 위 설명에 맞춰 구현하세요.
    raise NotImplementedError("D33-B01")


def next_revision(revision):
    # D33-B02: 문서 내용 변경 시 현재 revision을 하나 증가시킨다.
    # TODO D33-B02: 위 설명에 맞춰 구현하세요.
    raise NotImplementedError("D33-B02")


def passage_text(overview):
    # D33-B03: 검색 질문(query:)과 저장 문서(passage:)의 E5 prefix를 구분한다.
    # TODO D33-B03: 위 설명에 맞춰 구현하세요.
    raise NotImplementedError("D33-B03")


def page_offset(page, page_size):
    # D33-A01: 1부터 시작하는 페이지 번호를 SQL OFFSET으로 변환한다.
    # TODO D33-A01: 위 설명에 맞춰 구현하세요.
    raise NotImplementedError("D33-A01")


def overview_digest(overview):
    # D33-A02: 기존 FRESH의 PostgreSQL sha256(convert_to(...,'UTF8'))와 동일하다.
    # TODO D33-A02: 위 설명에 맞춰 구현하세요.
    raise NotImplementedError("D33-A02")


def vector_literal(vector):
    # D33-A03: 값은 bind parameter로 전달한다. SQL 문자열에 직접 붙이지 않는다.
    # TODO D33-A03: 위 설명에 맞춰 구현하세요.
    raise NotImplementedError("D33-A03")


def same_document(before, after):
    # D33-H01: GPU 연산 중 다른 요청이 문서를 변경했는지 검증한다.
    return before['revision'] == after['revision'] and before['overview'] == after['overview']


def next_prompt_version(active_version, changed):
    # D33-H02: 기존 Prompt 원문을 덮어쓰지 않고 변경된 경우에만 새 버전을 만든다.
    return active_version + 1 if changed else active_version
