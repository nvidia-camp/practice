"""1교시: 이전 수집·전처리 결과가 신뢰할 수 있는 입력인지 확인한다."""
from common.storage import *

def inspect_count(path):
    # CSV를 읽어 레코드 개수를 확인한다. Header는 행 수에 포함하지 않는다.
    # TODO 20261223-A-01-01 · CSV 레코드 개수 반환 [필수]
    # 입력과 수행 · path의 CSV에서 머리글을 제외한 데이터 행 수를 정수로 반환하세요.
    # 판단 기준 · read_csv가 열 이름을 이미 분리하므로 결과 목록의 길이에서 1을 빼면 안 됩니다.
    # 확인 · Iris 150행, Dry Bean 13,611행입니다.
    # BEGIN 20261223-A-01-01
    raise NotImplementedError("20261223-A-01-01 · CSV 레코드 개수 반환")
    # END 20261223-A-01-01

def check_bundle(c):
    s,u=Path(c['structured']),Path(c['unstructured'])
    sm,um=read_json(s/'preprocessing_manifest.json'),read_json(u/'preprocessing_manifest.json')
    require(sm.get('status') in ('review_required','approved','pass') and um.get('status') in ('review_required','approved','pass'), '선행 전처리 실패/미완료')
    # 선행 결과의 실제 필드명: Day02 files, Day03 outputs
    for fn in ['processed.csv','quality_report.json']:
        require(fn in sm['files'], 'Day02 manifest에 필수 파일 누락: '+fn)
    for fn in ['documents.jsonl','chunks.jsonl','excel_records.jsonl','extracted_tables.csv','image_manifest.json','labels.csv','quality_report.json']:
        require(fn in um['outputs'], 'Day03 manifest에 필수 파일 누락: '+fn)
    check_hashes(s,sm['files'])
    # TODO 20261223-A-01-03 · Day03 Manifest의 outputs 해시 전체 검사 [필수]
    # 입력과 수행 · check_hashes로 u 아래 파일과 um의 outputs 해시 목록을 대조하세요.
    # 판단 기준 · Day03은 결과 해시를 outputs에 두므로 Day02의 files를 그대로 참조할 수 없습니다.
    # 확인 · 누락되거나 1바이트라도 바뀌면 중단합니다.
    # BEGIN 20261223-A-01-03
    raise NotImplementedError("20261223-A-01-03 · Day03 Manifest의 outputs 해시 전체 검사")
    # END 20261223-A-01-03
    sq,uq=read_json(s/'quality_report.json'),read_json(u/'quality_report.json')
    require(sq['status']==sm['status'] and uq['status']==um['status'], '품질 상태 불일치')
    require(sm.get('stage')=='completed' and sq.get('source_unchanged') is True and not um.get('errors'), '선행 품질 검사 실패')
    require(all(r.get('status') in ('pass','review_required','approved','not_applicable','not_checked') for r in sq.get('checks',[])), 'Day02 필수 검사 실패')
    require(um['quality']==uq,'Day03 Manifest/품질보고서 불일치')
    # TODO 20261223-A-01-05 · 기술검사 실패 입력 차단 [필수]
    # 입력과 수행 · uq의 trace_errors와 empty_chunks가 0이고 raw_unchanged가 참인지 require로 확인하세요.
    # 판단 기준 · 출처 추적 실패, 빈 청크, 원본 변경 중 하나라도 있으면 후속 품질검증의 근거가 사라집니다.
    # 확인 · 세 조건을 모두 만족할 때만 진행합니다.
    # BEGIN 20261223-A-01-05
    raise NotImplementedError("20261223-A-01-05 · 기술검사 실패 입력 차단")
    # END 20261223-A-01-05
    catalog={r['sha256']:r for r in read_csv(Path(c['datasets_root'])/'metadata/dataset_catalog.csv')}
    get_source_path(c,sm['source_sha256'],catalog)
    for r in um['sources']:
        if r.get('required'): get_source_path(c,r['sha256'],catalog)
    collection=read_json(c['collection'])
    require(isinstance(collection,list) and bool(collection),'Day01 Manifest 형식 오류')
    for item in collection:
        if item.get('status')=='success':
            p=inside(Path(c['collection']).parent,item['raw_path'])
            # TODO 20261223-A-01-04 · 수집 성공 파일의 SHA-256 비교 [필수]
            # 입력과 수행 · p가 실제 파일이고 sha로 계산한 해시와 item의 sha256이 같은지 require로 검사하세요.
            # 판단 기준 · 수집 성공 기록만 원본 파일이 필요합니다. 미실행 기록을 임의로 성공 처리하지 않습니다.
            # 확인 · 파일 누락과 내용 변경을 모두 검출합니다.
            # BEGIN 20261223-A-01-04
            raise NotImplementedError("20261223-A-01-04 · 수집 성공 파일의 SHA-256 비교")
            # END 20261223-A-01-04
    # 수집 이력의 not_run은 실제 미실행이다. 성공으로 바꾸지 않는다.
    return s,u,sm,um,catalog,collection


def input_files(config):
    # DB에 연결하지 않는 입력 확인. 최종 매핑/원천 추적 검사는 transformer에서 수행.
    s,u,sm,um,catalog,collection=check_bundle(config)
    # TODO 20261223-A-01-02 · JSONL의 Chunk 개수 계산 [필수]
    # 입력과 수행 · u 아래 chunks.jsonl을 읽고 전체 레코드 수를 count에 넣으세요.
    # 판단 기준 · JSONL은 한 줄이 한 객체입니다. 빈 줄을 제외하는 read_jsonl로 파싱하면 줄바꿈 형태의 영향을 받지 않습니다.
    # 확인 · 문서 59건과 청크 427개를 구분하세요.
    # BEGIN 20261223-A-01-02
    raise NotImplementedError("20261223-A-01-02 · JSONL의 Chunk 개수 계산")
    # END 20261223-A-01-02
    return {'structured_rows':inspect_count(s/'processed.csv'),'documents':len(read_jsonl(u/'documents.jsonl')),'chunks':count,'collection_manifest_sha256':sha(config['collection']),'status':'verified_files'}

def audit_inputs(config,out):
    from common.plotting import plot_counts
    s,u,sm,um,catalog,collection=check_bundle(config)
    measured=input_files(config)
    require(measured['structured_rows']==sm['processed_rows'],'정형 건수 불일치')
    counts={'source_files':len({sm['source_sha256']}|{r['sha256'] for r in um['sources'] if r.get('required')}),'structured_rows':measured['structured_rows'],'document_records':measured['documents'],'document_chunks':measured['chunks'],'pdf_table_rows':len(read_csv(u/'extracted_tables.csv')),'excel_records':len(read_jsonl(u/'excel_records.jsonl')),'image_assets':len(read_json(u/'image_manifest.json'))}
    report={'input_status':'verified_files','scope':'manifest hashes and row counts; typed mapping and offsets in period 3','counts':counts,'collection_status':dict(Counter(r['status'] for r in collection)),'quality_status':'review_required','training_approved':False,'db_status':'not_run','embedding_status':'not_run','collection_manifest_sha256':measured['collection_manifest_sha256'],'structured_manifest_sha256':sha(s/'preprocessing_manifest.json'),'unstructured_manifest_sha256':sha(u/'preprocessing_manifest.json')}
    write_json(out/'input_audit.json',report);plot_counts(out/'figures/input_counts.png',counts)
    return report
