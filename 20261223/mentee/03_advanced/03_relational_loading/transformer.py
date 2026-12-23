"""3교시: 원천 데이터의 의미를 유지하면서 DB 컬럼과 PK로 매핑한다."""
from common.storage import *
from common.config import module
check_bundle=module(1,'extractor').check_bundle

def map_structured(raw,sm,c):
    # Iris 외 정형 데이터는 명시적인 Mapping 계약을 요구한다. 무조건 Iris로 넣지 않는다.
    require(c.get('structured_mapping'),'자율 정형 데이터는 structured_mapping 필요')
    if c.get('bean'):
        from common.transfer import ORDER
        require(raw and list(raw[0])==ORDER,'인계 CSV 열 순서 또는 헤더 확인')
    mapping=read_json(c['structured_mapping']); fields=mapping['fields']; id_field=mapping['id_field']
    require(isinstance(fields,dict) and bool(fields) and id_field in fields,'Mapping 필드/ID 확인')
    require(all(v in ('int','float','str','bool') for v in fields.values()),'지원 자료형: int/float/str/bool')
    mh=digest(mapping); result=[]
    for row in raw:
        # TODO 20261223-A-03-09 · 별도 Mapping의 필드 계약 검사 [필수]
        # 입력과 수행 · 현재 row와 fields에서 키 집합을 만들어 정확히 같은지 require로 비교하세요.
        # 판단 기준 · 자율 매핑은 필수 열 누락뿐 아니라 정의하지 않은 추가 열도 거부합니다.
        # 확인 · Dry Bean은 sample_id와 원천 17열로 구성됩니다.
        # BEGIN 20261223-A-03-09
        raise NotImplementedError("20261223-A-03-09 · 별도 Mapping의 필드 계약 검사")
        # END 20261223-A-03-09
        values={}
        for k,t in fields.items():
            v=row[k]; require(bool(v.strip()),'자율 Mapping 필수값 누락: '+k)
            if t=='bool':
                require(v.lower() in ('true','false'),'bool은 true/false만 허용'); values[k]=v.lower()=='true'
            else: values[k]={'int':int,'float':float,'str':str}[t](v)
            if t=='float': require(math.isfinite(values[k]),'비유한 수치: '+k)
        key=digest(['mapped',sm['source_sha256'],sm['rules_version'],sm['schema_sha256'],mh,values[id_field]])
        result.append(row_with_hash({'record_id':key,'source_sha256':sm['source_sha256'],'rules_version':sm['rules_version'],'schema_sha256':sm['schema_sha256'],'mapping_sha256':mh,'values_json':values}))
    return result

def prepare(c):
    s,u,sm,um,catalog,collection=check_bundle(c)
    rows={k:[] for k in TABLES}
    # 원천의 절대 경로는 DB ID에 넣지 않는다. 실습 PC마다 다르기 때문이다.
    source_info=[{'sha256':sm['source_sha256'],'source_url':sm['source_url'],'kind':Path(get_source_path(c,sm['source_sha256'],catalog)).suffix.lower().lstrip('.') or 'structured'}]+[r for r in um['sources'] if r.get('required')]
    for r in source_info:
        h=r['sha256']; p=get_source_path(c,h,catalog); cat=catalog.get(h,{})
        values={'source_sha256':h,'source_file':Path(cat.get('local_path',p.name)).name,'source_url':r.get('source_url') or cat.get('source_url',''), 'license':cat.get('license') or r.get('license','review_required'), 'kind':r['kind']}
        if h not in [x['source_sha256'] for x in rows['source_files']]: rows['source_files'].append(row_with_hash(values))
    source_hashes={r['source_sha256'] for r in rows['source_files']}
    # Iris 전용 명시적 Schema. 자율 데이터는 별도 매핑 필요.
    raw=read_csv(s/'processed.csv')
    # TODO 20261223-A-03-01 · 실제 CSV 레코드 수 확인 [필수]
    # 입력과 수행 · raw의 행 수가 양수이면서 sm의 processed_rows와 같은지 require로 확인하세요.
    # 판단 기준 · 빈 파일이나 누락을 DB 적재 전에 검출합니다. CSV Header는 이미 제외됐습니다.
    # 확인 · Iris 150행과 Dry Bean 13,611행을 각각 확인합니다.
    # BEGIN 20261223-A-03-01
    raise NotImplementedError("20261223-A-03-01 · 실제 CSV 레코드 수 확인")
    # END 20261223-A-03-01
    if c.get('structured_mode','iris')=='mapped':
        rows['structured_records']=map_structured(raw,sm,c)
    else:
        for r in raw:
            require(set(r)=={'sample_id','target','species',*FEATURES},'Iris Schema 불일치: 별도 Mapping 필요')
            i,y=int(r['sample_id']),int(r['target'])
            # TODO 20261223-A-03-02 · 수치형 Feature 변환 [필수]
            # 입력과 수행 · FEATURES의 각 이름을 키로, r에서 해당 값을 실수로 변환한 값을 항목으로 두는 사전 x를 만드세요.
            # 판단 기준 · CSV는 문자열을 돌려주므로 실수로 바꿔야 양수 조건과 파생식 검산이 가능합니다.
            # 확인 · Iris 측정값 4개와 파생값 2개가 들어갑니다.
            # BEGIN 20261223-A-03-02
            raise NotImplementedError("20261223-A-03-02 · 수치형 Feature 변환")
            # END 20261223-A-03-02
            require(0<i<=2147483647 and y in SPECIES and r['species']==SPECIES[y], 'Iris 식별자/라벨 오류')
            # TODO 20261223-A-03-06 · 유한한 양수 검사 [필수]
            # 입력과 수행 · x의 모든 값이 유한하고 양수인지 require로 확인하세요.
            # 판단 기준 · 무한대는 0보다 클 수도 있으므로 math.isfinite와 양수 조건을 함께 적용합니다.
            # 확인 · NaN, 무한대, 0, 음수는 중단합니다.
            # BEGIN 20261223-A-03-06
            raise NotImplementedError("20261223-A-03-06 · 유한한 양수 검사")
            # END 20261223-A-03-06
            require(math.isclose(x['petal_area_proxy'],x['petal_length_cm']*x['petal_width_cm'],rel_tol=1e-9) and math.isclose(x['petal_ratio'],x['petal_length_cm']/x['petal_width_cm'],rel_tol=1e-9),'Feature 계산식 불일치')
            version=[sm['source_sha256'],sm['rules_version'],sm['schema_sha256']]
            vals={'record_id':digest(['iris',*version,i]),'source_sha256':sm['source_sha256'],'rules_version':sm['rules_version'],'schema_sha256':sm['schema_sha256'],'sample_id':i,**x,'target':y,'species':r['species']}
            # TODO 20261223-A-03-03 · 적재용 레코드에 내용 해시 추가 [필수]
            # 입력과 수행 · vals에 row_with_hash를 적용한 레코드 한 개를 rows의 iris_records 목록 끝에 추가하세요.
            # 판단 기준 · 기본 키가 같아도 입력 내용은 달라질 수 있어 별도 payload_sha256으로 값을 비교합니다.
            # 확인 · Iris에서 150행이 쌓이며 각 행에 내용 해시가 있습니다.
            # BEGIN 20261223-A-03-03
            raise NotImplementedError("20261223-A-03-03 · 적재용 레코드에 내용 해시 추가")
            # END 20261223-A-03-03
    doc_lookup={}
    for d in read_jsonl(u/'documents.jsonl'):
        h=d['source_sha256']; require(h in source_hashes,'등록되지 않은 문서 원천')
        page=d['page_number']; kind=d['content_type']; text=d['text']; require(isinstance(text,str) and text.strip(),'빈 문서')
        require((kind=='page_text' and type(page) is int and 0<page<=2147483647) or (kind=='html_body' and page is None),'페이지/콘텐츠 유형 오류')
        require(d['document_id']==h,'Day03 원천 document_id 불일치')
        key=(d['document_id'],page,kind)
        require(key not in doc_lookup,'페이지/콘텐츠 키 중복')
        rid=digest(['doc',h,*key,d.get('parser'),d.get('parser_version'),digest(text)])
        vals={'record_id':rid,'source_sha256':h,'page_number':page,'content_type':kind,'text':text,'metadata':{k:v for k,v in d.items() if k!='text'}}
        doc_lookup[key]=vals; rows['document_records'].append(row_with_hash(vals))
    coverage={k:bytearray(len(v['text'])) for k,v in doc_lookup.items()}
    source_chunk_ids=set()
    for ch in read_jsonl(u/'chunks.jsonl'):
        key=(ch['document_id'],ch['page_number'],ch['content_type']); require(key in doc_lookup,'Chunk의 문서 없음')
        d=doc_lookup[key]; a,b=ch['start_char'],ch['end_char']; text=ch['text']; n,o=ch['chunk_size'],ch['overlap']
        require(all(type(v) is int for v in (a,b,n,o)),'Chunk offset/길이는 정수')
        # TODO 20261223-A-03-10 · 원문과 Chunk offset 대응 확인 [필수]
        # 입력과 수행 · ch와 d의 source_sha256 일치, 문자 범위 0 ≤ a < b ≤ 원문 길이, 슬라이스와 text 일치, 공백 외 내용 존재를 require로 확인하세요.
        # 판단 기준 · 문자 범위를 먼저 확인해야 잘못된 위치가 자동으로 잘려도 오류를 발견합니다.
        # 확인 · 출처 혼합·범위 초과·빈 청크는 실패합니다.
        # BEGIN 20261223-A-03-10
        raise NotImplementedError("20261223-A-03-10 · 원문과 Chunk offset 대응 확인")
        # END 20261223-A-03-10
        require(0<=o<n<=2147483647 and b<=2147483647 and b-a<=n,'Chunk 길이 규칙 오류')
        require(ch.get('parser')==d['metadata'].get('parser'),'Chunk parser 불일치')
        sid=ch.get('chunk_id')
        require(isinstance(sid,str) and re.fullmatch(r'[0-9a-f]{64}',sid) and sid not in source_chunk_ids,'Day03 원천 Chunk ID 형식/중복 오류')
        source_chunk_ids.add(sid)
        coverage[key][a:b]=b'\x01'*(b-a)
        cid=digest(['chunk',d['record_id'],a,b,n,o,digest(text)])
        vals={'chunk_id':cid,'record_id':d['record_id'],'source_chunk_id':ch['chunk_id'],'start_char':a,'end_char':b,'chunk_size':n,'overlap':o,'text':text}
        rows['document_chunks'].append(row_with_hash(vals))
    require(all(all(cov[i] or char.isspace() for i,char in enumerate(doc_lookup[k]['text'])) for k,cov in coverage.items()),'문서 비공백 문자 커버리지 누락')
    # Day03 표 CSV에는 원천 ID가 없으므로 Biber p5 전용 규칙/출처를 확인한다.
    table_rows=read_csv(u/'extracted_tables.csv')
    if table_rows:
        biber=[r for r in rows['source_files'] if r['source_file']=='biber.pdf' and r['source_sha256']=='c2c7761b8337424babbbdee777be8dd190ba110b2ccbe2b70f4cc5ac3d1d4b34']
        require(len(biber)==1 and all(set(r)=={'Biber version','Biblatex version'} and all(v.strip() for v in r.values()) for r in table_rows),'표 출처/형식 전용 규칙 불일치')
        h=biber[0]['source_sha256']
        for i,r in enumerate(table_rows,1):
            rows['pdf_table_rows'].append(row_with_hash({'table_row_id':digest(['biber-p5-v1',h,i]),'source_sha256':h,'page_number':5,'row_number':i,'biber_version':r['Biber version'],'biblatex_version':r['Biblatex version']}))
    for r in read_jsonl(u/'excel_records.jsonl'):
        h=r['source_sha256']; require(h in source_hashes and isinstance(r['values'],dict) and type(r['excel_row']) is int and 0<r['excel_row']<=2147483647 and bool(r['sheet']),'Excel 원천/구조 오류')
        rows['excel_records'].append(row_with_hash({'excel_id':digest(['excel',h,r['sheet'],r['excel_row'],digest(r['values'])]),'source_sha256':h,'sheet':r['sheet'],'excel_row':r['excel_row'],'values_json':r['values']}))
    labels={}
    for r in read_csv(u/'labels.csv'):
        require(r['path'] not in labels,'라벨 경로 중복'); labels[r['path']]=r
    for r in read_json(u/'image_manifest.json'):
        h=r['source_sha256']; p=inside(u,r['path']); require(h in source_hashes and sha(p)==r['output_sha256'],'이미지 무결성 오류')
        label=labels.get(r['path']); require(label and label['source_sha256']==h,'라벨/원천 불일치')
        require(label['review_status'] in ('review_required','approved','excluded','rejected','accepted','not_reviewed','reviewed') and label['training_approved'].lower()=='false','라벨 검수/학습 승인 상태 확인')
        from PIL import Image
        with Image.open(p) as im:
            im.load()
            require(im.mode=='RGB' and [im.height,im.width,3]==r['shape'],'이미지 실제 규격 불일치')
        rows['image_assets'].append(row_with_hash({'asset_id':digest(['image',h,r['mode'],r['size'],r['output_sha256'],label['label'],label['review_status']]),'source_sha256':h,'relative_path':r['path'],'output_sha256':r['output_sha256'],'shape':r['shape'],'label':label['label'],'review_status':label['review_status']}))
    require(set(labels)=={r['relative_path'] for r in rows['image_assets']},'이미지/라벨 목록 불일치')
    for t,rr in rows.items():
        unique_keys(rr,t)
        # PostgreSQL text/jsonb cannot store NUL. Reject rather than silently delete.
        require(all(not contains_nul(r) for r in rr),t+' NUL 문자: 전처리 규칙 검토')
    counts={k:len(v) for k,v in rows.items()}
    uq=um['quality']; require(counts['document_records']==uq['document_records'] and counts['document_chunks']==uq['chunks'] and counts['pdf_table_rows']==uq['table_rows'] and counts['excel_records']==uq['excel_rows'] and counts['image_assets']==uq['images'],'Day03 집계 불일치')
    audit={'input_status':'verified_files','quality_status':'review_required','training_approved':False,'counts':counts,'class_counts':dict(Counter(r['species'] for r in rows['iris_records'])),'collection_status':dict(Counter(r['status'] for r in collection)),'chunks_by_source':dict(Counter(d['source_sha256'] for d in rows['document_records'] for ch in rows['document_chunks'] if ch['record_id']==d['record_id'])),'collection_manifest_sha256':sha(c['collection']),'structured_manifest_sha256':sha(s/'preprocessing_manifest.json'),'unstructured_manifest_sha256':sha(u/'preprocessing_manifest.json'),'embedding_status':'not_run','db_status':'not_run','structured_mode':c.get('structured_mode','iris')}
    # 설정 변경(특히 자율 Mapping)도 기존 실행과 구분한다. 순서까지 동일해야 인수인계 검증 통과.
    audit['mapped_payload_sha256']=digest(rows)
    audit['mapping_sha256']=sha(c['structured_mapping']) if c.get('structured_mode','iris')=='mapped' else None
    if c.get('bean'):
        from common.transfer import audit_mapping
        audit_mapping(rows['structured_records'],c)
        audit.update(dataset='dry_bean',class_counts=dict(Counter(r['values_json']['Class'] for r in rows['structured_records'])),
                     day21_handoff_sha256=c['receipt']['handoff_sha256'],input_origin=c['receipt']['origin'])
    return rows,audit

