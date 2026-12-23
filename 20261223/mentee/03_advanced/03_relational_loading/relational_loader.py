"""3교시: INSERT → Batch → Staging을 같은 매핑 계약으로 비교한다."""
from common.database import *
from common.config import module

# SQL의 식별자와 데이터 값은 별도로 바인딩한다. 임의 테이블명은 받지 않는다.
def _parts(table,records):
    from psycopg import sql
    from psycopg.types.json import Jsonb
    require(table in TABLES,'허용되지 않은 테이블')
    keys=list(records[0]); pk=keys[0]
    require(all(list(r)==keys for r in records),'레코드별 컬럼 구조 불일치')
    cols=sql.SQL(',').join(map(sql.Identifier,keys))
    values=[[Jsonb(r[k]) if isinstance(r[k],(dict,list)) else r[k] for k in keys] for r in records]
    return sql,keys,pk,cols,values

def insert_rows(cur,table,records,level='basic'):
    if not records:
        return {'attempted':0,'inserted':0,'skipped':0}
    sql,keys,pk,cols,values=_parts(table,records)
    target=sql.Identifier('day04_lab',table)
    placeholders=sql.SQL('(')+sql.SQL(',').join(sql.Placeholder() for _ in keys)+sql.SQL(')')
    conflict=sql.SQL(' ON CONFLICT ({}) DO NOTHING RETURNING {}').format(sql.Identifier(pk),sql.Identifier(pk))
    inserted=0
    if level=='basic':
        stmt=sql.SQL('INSERT INTO {} ({}) VALUES ').format(target,cols)+placeholders+conflict
        for v in values:
            cur.execute(stmt,v)
            # TODO 20261223-A-03-04 · 실제 RETURNING 행이 있을 때만 신규 1건 추가 [필수]
            # 입력과 수행 · RETURNING의 다음 행을 한 번만 읽고 반환 행이 있으면 inserted에 1을 누적하세요.
            # 판단 기준 · ON CONFLICT가 건너뛴 행은 반환되지 않습니다. 입력 행 수로 신규 건수를 세면 재실행 때 틀립니다.
            # 확인 · 기본 난이도에서 동일 자료 두 번째 삽입은 0건입니다.
            # BEGIN 20261223-A-03-04
            raise NotImplementedError("20261223-A-03-04 · 실제 RETURNING 행이 있을 때만 신규 1건 추가")
            # END 20261223-A-03-04
    elif level=='intermediate':
        # 100행씩 한 SQL에 넣는다. RETURNING으로 실제 신규 건수를 셈.
        for start in range(0,len(values),100):
            batch=values[start:start+100]
            # TODO 20261223-A-03-07 · 다중 VALUES SQL 조립 (제공 placeholder 재사용) [필수]
            # 입력과 수행 · sql.SQL과 format으로 target, cols를 지정한 INSERT를 만들고 batch 길이만큼의 placeholders를 쉼표로 연결한 뒤 conflict까지 붙여 stmt에 담으세요.
            # 판단 기준 · 식별자와 값의 자리를 분리하고 여러 행을 한 SQL로 묶어 통신 횟수를 줄입니다.
            # 확인 · 마지막 묶음이 100행 미만이어도 값의 수와 자리가 맞아야 합니다.
            # BEGIN 20261223-A-03-07
            raise NotImplementedError("20261223-A-03-07 · 다중 VALUES SQL 조립 (제공 placeholder 재사용)")
            # END 20261223-A-03-07
            cur.execute(stmt,[v for row in batch for v in row])
            # TODO 20261223-A-03-08 · Batch RETURNING 행 수 합산 [필수]
            # 입력과 수행 · 현재 배치에서 cur.fetchall로 받은 실제 반환 행 수를 inserted에 누적하세요.
            # 판단 기준 · 건너뛴 키는 RETURNING 결과에 없습니다. 건수를 덮어쓰면 마지막 배치만 남습니다.
            # 확인 · 모든 배치를 처리한 뒤 시도 수 이하입니다.
            # BEGIN 20261223-A-03-08
            raise NotImplementedError("20261223-A-03-08 · Batch RETURNING 행 수 합산")
            # END 20261223-A-03-08
    else:
        # Advanced: 실제 임시 staging 테이블. 트랜잭션 종료 시 자동 제거된다.
        name='day04_stage_'+table
        stage=sql.Identifier('pg_temp',name)
        cur.execute(sql.SQL('CREATE TEMP TABLE {} (LIKE {} INCLUDING DEFAULTS) ON COMMIT DROP').format(sql.Identifier(name),target))
        with cur.copy(sql.SQL('COPY {} ({}) FROM STDIN').format(stage,cols)) as copy:
            for row in values:
                copy.write_row(row)
        # TODO 20261223-A-03-11 · Staging의 컬럼을 대상 테이블로 옮기고 충돌은 생략 [필수]
        # 입력과 수행 · cur.execute로 stage의 cols를 SELECT하여 target의 같은 열에 삽입하세요. sql.SQL과 format을 사용하고 WHERE TRUE 다음에 conflict를 붙이세요.
        # 판단 기준 · 임시 표에서 본 표로 옮길 때 WHERE TRUE로 SELECT와 ON CONFLICT의 경계를 명확히 합니다.
        # 확인 · 반환된 신규 행만 다음 줄에서 집계합니다.
        # BEGIN 20261223-A-03-11
        raise NotImplementedError("20261223-A-03-11 · Staging의 컬럼을 대상 테이블로 옮기고 충돌은 생략")
        # END 20261223-A-03-11
        inserted=len(cur.fetchall())
    return {'attempted':len(records),'inserted':inserted,'skipped':len(records)-inserted}

def load_relational(conn,rows,level):
    rid=new_run(conn,'relational'); stats={}
    try:
        with conn.transaction(),conn.cursor() as cur:
            for table in TABLES:  # FK 부모 먼저 적재
                # TODO 20261223-A-03-05 · 각 테이블의 적재 함수 연결 [필수]
                # 입력과 수행 · 현재 cur, table, rows의 해당 목록과 level을 insert_rows에 전달해 통계를 stats의 테이블별 항목으로 저장하세요.
                # 판단 기준 · 부모 테이블을 먼저 순회해야 외래 키 오류가 생기지 않습니다. 난이도별 적재 방식은 같은 함수가 분기합니다.
                # 확인 · 각 표에서 시도 수는 신규와 생략의 합입니다.
                # BEGIN 20261223-A-03-05
                raise NotImplementedError("20261223-A-03-05 · 각 테이블의 적재 함수 연결")
                # END 20261223-A-03-05
                record_stats(cur,rid,table,stats[table])
            # 같은 키인데 내용이 바뀌었거나 실제 DB의 값이 다르면 commit 전에 중단한다.
            # TODO 20261223-A-03-12 · COMMIT 전 실제 저장값 재검증 [필수]
            # 입력과 수행 · module로 7교시 validator를 가져와 verify_db에 conn과 rows를 전달하세요.
            # 판단 기준 · 현재 트랜잭션 안에서 키와 저장값을 비교해야 불일치 때 커밋을 막을 수 있습니다. 이 함수는 제공됩니다.
            # 확인 · 틀린 저장값이 하나라도 있으면 트랜잭션을 취소합니다.
            # BEGIN 20261223-A-03-12
            raise NotImplementedError("20261223-A-03-12 · COMMIT 전 실제 저장값 재검증")
            # END 20261223-A-03-12
            finish_run(cur,rid,'completed')
    except Exception as exc:
        record_failure(conn,rid,'relational',exc)
        raise
    return {'run_id':rid,'stats':stats,'evidence':run_items(conn,[rid])}
