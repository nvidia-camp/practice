"""6교시: 파일 기반 계획과 실제 PostgreSQL DML을 구분한다."""
from common.database import *
from common.config import module

def input_sets(rows):
    docs={d['record_id']:d['source_sha256'] for d in rows['document_records']}
    pdf={r['source_sha256'] for r in rows['source_files'] if r['kind']=='pdf'}
    all_rows=rows['document_chunks']; first=[r for r in all_rows if docs[r['record_id']] in pdf]
    return [('PDF first',first),('PDF + other documents',all_rows),('Same input',all_rows)]

def plan_incremental(rows):
    seen=set(); result=[]
    for name,records in input_sets(rows):
        ids=[r['chunk_id'] for r in records]
        # 해설 20261223-A-06-01 · 아직 보지 않은 신규 Key 집합 [필수]
        # 1. 차집합은 아직 처리하지 않은 키만 남깁니다. seen은 아래 단계에서 갱신합니다.
        # 2. 이번 ids에서 중복을 없앤 뒤 이미 처리한 seen을 제외한 집합을 new에 넣으세요.
        # 3. 동일 입력을 다시 주면 신규 후보는 0개입니다.
        # BEGIN 20261223-A-06-01
        new=set(ids)-seen
        # END 20261223-A-06-01
        result.append({'run':name,'attempted':len(ids),'insert_candidate':len(new),'skip_candidate':len(ids)-len(new),'total_after':len(seen|new),'evidence':'input_key_plan'})
        seen.update(new)
    return result

def isolated_incremental(conn,rows):
    # 앞 교시의 본 테이블을 지우지 않고 동일한 실제 Chunk ID로 SQL INSERT를 실험한다.
    # 이 임시 테이블은 벡터를 넣지 않는 Key DML 실험이며 전체 ETL 적재를 대신하지 않는다.
    report=[]
    with conn.transaction(),conn.cursor() as cur:
        cur.execute('CREATE TEMP TABLE day04_incremental_keys(chunk_id TEXT PRIMARY KEY,payload_sha256 TEXT NOT NULL) ON COMMIT DROP')
        for name,records in input_sets(rows):
            inserted=0
            for r in records:
                cur.execute('INSERT INTO pg_temp.day04_incremental_keys VALUES(%s,%s) ON CONFLICT(chunk_id) DO NOTHING RETURNING chunk_id',(r['chunk_id'],r['payload_sha256']))
                inserted+=int(cur.fetchone() is not None)
            cur.execute('SELECT count(*) FROM pg_temp.day04_incremental_keys');total=cur.fetchone()[0]
            report.append({'run':name,'attempted':len(records),'inserted':inserted,'skipped':len(records)-inserted,'total_after':total,'evidence':'postgresql_temp_key_table'})
        plan=plan_incremental(rows)
        # 해설 20261223-A-06-03 · 실제 SQL 수치와 파일 기반 계획 대조 [필수]
        # 1. inserted와 insert_candidate, skipped와 skip_candidate, total_after를 실행별로 대조합니다.
        # 2. 실제 SQL과 파일 계획을 순서대로 짝지어 신규·생략·최종 누적 건수가 모두 같은지 require로 확인하세요.
        # 3. 최종 반복은 신규 0건이며 누적 427건입니다.
        # BEGIN 20261223-A-06-03
        require(all(a['inserted']==b['insert_candidate'] and a['skipped']==b['skip_candidate'] and a['total_after']==b['total_after'] for a,b in zip(report,plan)),'증분 DML/계획 불일치')
        # END 20261223-A-06-03
    return report

def assert_replay(rel,vec=None):
    # 해설 20261223-A-06-02 · 동일 입력에서 모든 신규 수가 0인지 검사 [필수]
    # 1. 이미 적재한 같은 입력에 새 행이 생기면 키 생성이나 충돌 처리가 달라졌다는 신호입니다.
    # 2. rel의 stats 내 모든 표에서 inserted가 0이고 attempted가 skipped와 같은지 require로 확인하세요.
    # 3. 한 테이블만 어긋나도 재실행 검사가 실패해야 합니다.
    # BEGIN 20261223-A-06-02
    require(all(v['inserted']==0 and v['attempted']==v['skipped'] for v in rel['stats'].values()),'동일 입력 관계형 재실행 신규 삽입 발생')
    # END 20261223-A-06-02
    if vec is not None:
        s=vec['stats'];require(s['inserted']==0 and s['attempted']==s['skipped'] and vec['encoded']==0,'동일 계약 벡터 재실행 오류')
    return True

def change_policy(old,new):
    # 변경 관리 설계: 자동 삭제 대신 검토 정책을 반환한다. 실제 DB를 변경하지 않는다.
    # 해설 20261223-A-06-04 · 변경된 원천/규칙/모델 계약 항목 감지 [필수]
    # 1. source_sha256, rules_version, schema_sha256, chunk_contract, model_key를 get으로 읽어 변화 범위를 결정합니다.
    # 2. 원천 해시·규칙 버전·스키마 해시·청크 계약·모델 키 중 old와 new의 값이 달라진 키만 changes 집합에 모으세요.
    # 3. 모델 키만 바뀌면 해당 키만 남습니다.
    # BEGIN 20261223-A-06-04
    changes={k for k in ('source_sha256','rules_version','schema_sha256','chunk_contract','model_key') if old.get(k)!=new.get(k)}
    # END 20261223-A-06-04
    return {'changed':sorted(changes),'action':'new_version_review' if changes else 'reuse','delete_old':False}

def change_evidence(rows,model_key=None):
    current={'source_sha256':digest(sorted(r['source_sha256'] for r in rows['source_files'])),'rules_version':digest(sorted({r['rules_version'] for t in ('iris_records','structured_records') for r in rows[t]})),'schema_sha256':digest(sorted({r['schema_sha256'] for t in ('iris_records','structured_records') for r in rows[t]})),'chunk_contract':digest(sorted(r['chunk_id'] for r in rows['document_chunks'])),'model_key':model_key}
    return {'current':current,'same_input_policy':change_policy(current,current),'hypothetical_model_change_policy':change_policy(current,{**current,'model_key':'example_changed_contract'}),'hypothetical_note':'변경 영향 설명용 정책 예시. 실제 모델 교체/DB 변경 아님.'}
