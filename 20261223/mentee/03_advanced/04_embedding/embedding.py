"""4교시: 실제 E5 모델 계약 및 인코딩. 임의 벡터로 대체하지 않는다."""
from common.storage import *

def load_model(batch_size=16):
    try:
        from huggingface_hub import snapshot_download
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise ValueError('E5 라이브러리 미설치: requirements_model.txt 및 기존 PyTorch 확인') from exc
    from importlib.metadata import version
    revision=os.environ.get('E5_REVISION') or 'main'
    try:
        snap=Path(snapshot_download(MODEL_ID,revision=revision,local_files_only=True))
    except Exception as exc:
        raise ValueError('E5 캐시를 찾을 수 없음: 강사 사전 모델 준비 및 E5_REVISION 확인') from exc
    rev=snap.name
    # TODO 20261223-A-04-06 · 캐시의 commit revision 검증 [필수]
    # 입력과 수행 · re.fullmatch로 rev가 소문자 16진수 40자리인지 require로 확인하세요.
    # 판단 기준 · 가변 브랜치명 대신 고정된 실제 모델 커밋을 기록합니다. 일부만 맞는 문자열도 제외합니다.
    # 확인 · main이나 빈 문자열은 거부합니다.
    # BEGIN 20261223-A-04-06
    raise NotImplementedError("20261223-A-04-06 · 캐시의 commit revision 검증")
    # END 20261223-A-04-06
    model=SentenceTransformer(str(snap),device='cpu',local_files_only=True,trust_remote_code=False)
    require((model.get_embedding_dimension() if hasattr(model,'get_embedding_dimension') else model.get_sentence_embedding_dimension())==DIM,'E5 차원 불일치')
    model.max_seq_length=min(512,model.max_seq_length)
    # Batch 크기는 실행 성능 설정이며 모델 계약 Key는 의미 표현 규격을 식별한다.
    contract={'model_id':MODEL_ID,'revision':rev,'dimension':DIM,'max_seq_length':model.max_seq_length,'normalize':True,'passage_prefix':'passage: ','query_prefix':'query: ','pooling':'model_config_mean','sentence_transformers':version('sentence-transformers'),'transformers':version('transformers'),'torch':version('torch'),'dtype':'float32'}
    # TODO 20261223-A-04-05 · 실제 모델 계약의 안정적 Key 계산 [필수]
    # 입력과 수행 · contract 전체를 digest 함수에 전달해 모델 식별자 key를 구하세요.
    # 판단 기준 · 같은 설정은 같은 키로 찾고 모델 버전이나 정규화 정책이 바뀌면 새 키를 사용합니다.
    # 확인 · 같은 계약에서는 64자리 해시가 재현됩니다.
    # BEGIN 20261223-A-04-05
    raise NotImplementedError("20261223-A-04-05 · 실제 모델 계약의 안정적 Key 계산")
    # END 20261223-A-04-05
    return model,contract,key

def validate_vectors(x,n):
    import numpy as np
    require(x.shape==(n,DIM),'Embedding shape 불일치')
    require(np.isfinite(x).all(),'Embedding NaN/Inf 발견')
    # TODO 20261223-A-04-03 · 각 벡터의 L2 길이 계산 [필수]
    # 입력과 수행 · x에서 각각의 행별 L2 길이를 계산해 1차원 배열 norms에 담으세요.
    # 판단 기준 · axis=1은 각 행의 384개 성분을 따라 계산합니다. 전체 배열을 하나의 길이로 줄이지 않습니다.
    # 확인 · 각 길이가 1에 가까워야 합니다.
    # BEGIN 20261223-A-04-03
    raise NotImplementedError("20261223-A-04-03 · 각 벡터의 L2 길이 계산")
    # END 20261223-A-04-03
    require(np.allclose(norms,1,atol=1e-4),'정규화 실패')
    return norms

def encode(model,texts,prefix,batch_size=16):
    import numpy as np
    require(bool(texts) and all(isinstance(t,str) and t.strip() for t in texts),'빈 Embedding 입력')
    # TODO 20261223-A-04-01 · 문서/질의 접두어 붙이기 [필수]
    # 입력과 수행 · 각 texts 항목 앞에 prefix를 한 번 붙여 순서대로 inputs 목록을 만드세요.
    # 판단 기준 · E5는 passage와 query의 역할을 구분합니다. 전달된 접두어 끝의 공백도 유지합니다.
    # 확인 · 입력 순서와 길이가 원문 목록과 같습니다.
    # BEGIN 20261223-A-04-01
    raise NotImplementedError("20261223-A-04-01 · 문서/질의 접두어 붙이기")
    # END 20261223-A-04-01
    for t in inputs:
        # TODO 20261223-A-04-04 · 자르지 않은 Token 길이 확인 [필수]
        # 입력과 수행 · 접두어가 포함된 t를 model.tokenizer로 처리하세요. 특수 토큰은 포함하고 잘라내기는 끈 뒤 input_ids의 길이를 count에 넣으세요.
        # 판단 기준 · truncation을 끄고 원래 길이를 재야 넘치는 문서가 숨겨지지 않습니다.
        # 확인 · 허용 길이 초과 시 다음 줄에서 중단합니다.
        # BEGIN 20261223-A-04-04
        raise NotImplementedError("20261223-A-04-04 · 자르지 않은 Token 길이 확인")
        # END 20261223-A-04-04
        require(count<=model.max_seq_length,'Token 길이 초과: Day03 Chunk 규칙 검토')
    # TODO 20261223-A-04-02 · 실제 Encoder 호출 및 float32 변환 [필수]
    # 입력과 수행 · model.encode에 inputs, batch_size와 정규화 옵션을 주고 진행 표시를 끄세요. 반환값을 NumPy float32 배열 x로 바꾸세요.
    # 판단 기준 · normalize_embeddings를 켜 벡터 길이를 맞춥니다. float32는 저장 규격과 일치합니다.
    # 확인 · 입력 n건이면 모양은 n행 × 384열입니다.
    # BEGIN 20261223-A-04-02
    raise NotImplementedError("20261223-A-04-02 · 실제 Encoder 호출 및 float32 변환")
    # END 20261223-A-04-02
    validate_vectors(x,len(inputs))
    return x

def preview(rows,config,out,loaded=None):
    import numpy as np
    from common.plotting import plot_vectors
    model,contract,key=loaded or load_model(config['batch_size'])
    sample=rows['document_chunks'][:2]
    require(sample,'Embedding 대상 Chunk 없음')
    x=encode(model,[r['text'] for r in sample],contract['passage_prefix'],config['batch_size'])
    np.save(out/'embedding_preview.npy',x,allow_pickle=False)
    write_json(out/'model_contract.json',{'model_key':key,'contract':contract,'batch_size':config['batch_size']})
    report={'embedding_status':'preview_only','chunk_ids':[r['chunk_id'] for r in sample],'shape':list(x.shape),'dtype':str(x.dtype),'norms':validate_vectors(x,len(sample)).tolist(),'model_key':key}
    write_json(out/'embedding_preview.json',report)
    plot_vectors(out/'figures/embedding_values.png',x)
    return report
