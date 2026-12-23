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
            # TODO 20261223-B-03-04 · 실제 RETURNING 행이 있을 때만 신규 1건 추가 [필수]
            # 입력과 수행 · RETURNING의 다음 행을 한 번만 읽고 반환 행이 있으면 inserted에 1을 누적하세요.
            # 판단 기준 · ON CONFLICT가 건너뛴 행은 반환되지 않습니다. 입력 행 수로 신규 건수를 세면 재실행 때 틀립니다.
            # 확인 · 기본 난이도에서 동일 자료 두 번째 삽입은 0건입니다.
            # BEGIN 20261223-B-03-04
            raise NotImplementedError("20261223-B-03-04 · 실제 RETURNING 행이 있을 때만 신규 1건 추가")
            # END 20261223-B-03-04
    elif level=='intermediate':
        # 100행씩 한 SQL에 넣는다. RETURNING으로 실제 신규 건수를 셈.
        for start in range(0,len(values),100):
            batch=values[start:start+100]
            stmt=sql.SQL('INSERT INTO {} ({}) VALUES ').format(target,cols)+sql.SQL(',').join([placeholders]*len(batch))+conflict  # 제공 코드: 다중 VALUES SQL 조립 (제공 placeholder 재사용)
            cur.execute(stmt,[v for row in batch for v in row])
            inserted+=len(cur.fetchall())  # 제공 코드: Batch RETURNING 행 수 합산
    else:
        # Advanced: 실제 임시 staging 테이블. 트랜잭션 종료 시 자동 제거된다.
        name='day04_stage_'+table
        stage=sql.Identifier('pg_temp',name)
        cur.execute(sql.SQL('CREATE TEMP TABLE {} (LIKE {} INCLUDING DEFAULTS) ON COMMIT DROP').format(sql.Identifier(name),target))
        with cur.copy(sql.SQL('COPY {} ({}) FROM STDIN').format(stage,cols)) as copy:
            for row in values:
                copy.write_row(row)
        cur.execute(sql.SQL('INSERT INTO {} ({}) SELECT {} FROM {} WHERE TRUE').format(target,cols,cols,stage)+conflict)  # 제공 코드: Staging의 컬럼을 대상 테이블로 옮기고 충돌은 생략
        inserted=len(cur.fetchall())
    return {'attempted':len(records),'inserted':inserted,'skipped':len(records)-inserted}

def load_relational(conn,rows,level):
    rid=new_run(conn,'relational'); stats={}
    try:
        with conn.transaction(),conn.cursor() as cur:
            for table in TABLES:  # FK 부모 먼저 적재
                # TODO 20261223-B-03-05 · 각 테이블의 적재 함수 연결 [필수]
                # 입력과 수행 · 현재 cur, table, rows의 해당 목록과 level을 insert_rows에 전달해 통계를 stats의 테이블별 항목으로 저장하세요.
                # 판단 기준 · 부모 테이블을 먼저 순회해야 외래 키 오류가 생기지 않습니다. 난이도별 적재 방식은 같은 함수가 분기합니다.
                # 확인 · 각 표에서 시도 수는 신규와 생략의 합입니다.
                # BEGIN 20261223-B-03-05
                raise NotImplementedError("20261223-B-03-05 · 각 테이블의 적재 함수 연결")
                # END 20261223-B-03-05
                record_stats(cur,rid,table,stats[table])
            # 같은 키인데 내용이 바뀌었거나 실제 DB의 값이 다르면 commit 전에 중단한다.
            module(7,'validator').verify_db(conn,rows)  # 제공 코드: COMMIT 전 실제 저장값 재검증
            finish_run(cur,rid,'completed')
    except Exception as exc:
        record_failure(conn,rid,'relational',exc)
        raise
    return {'run_id':rid,'stats':stats,'evidence':run_items(conn,[rid])}
