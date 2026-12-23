"""Paid LLM call 없음. 실제 두 모델을 내려받고 추론하며 Revision을 고정한다."""
from pathlib import Path
import sys, json, math, gc
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from deployment_support import CONTRACT, MODELS, check_device, device_name, read_contract
from huggingface_hub import HfApi
from sentence_transformers import SentenceTransformer, CrossEncoder
import torch
device=check_device(device_name())
if CONTRACT.exists():
    contract=read_contract()  # 오후에는 오전과 동일한 실제 commit SHA를 사용
else:
    api=HfApi()
    contract={"format":1,"dimension":384,"normalize":True,
              "document_prefix":"passage: ","query_prefix":"query: "}
    for key,model in MODELS.items():
        contract[key]={"id":model,"revision":api.model_info(model).sha}
m=SentenceTransformer(contract['e5']['id'],revision=contract['e5']['revision'],device=device,trust_remote_code=False)
v=m.encode(["query: 클래스 가중치"],normalize_embeddings=True)
if v.shape!=(1,384) or not all(math.isfinite(float(x)) for x in v[0]) or abs(float((v[0]**2).sum())-1)>0.01:
    raise RuntimeError("invalid E5 vector")
del m; gc.collect()
if device=="cuda:0":torch.cuda.empty_cache()
m=CrossEncoder(contract['reranker']['id'],revision=contract['reranker']['revision'],device=device,max_length=512,trust_remote_code=False)
scores=m.predict([("클래스 가중치","불균형 데이터의 Macro-F1")],batch_size=1,show_progress_bar=False)
if len(scores)!=1 or not math.isfinite(float(scores[0])):raise RuntimeError("invalid rerank score")
if not CONTRACT.exists():
    # 두 실제 추론이 모두 끝난 뒤에만 계약 저장.
    tmp=CONTRACT.with_suffix('.tmp');tmp.write_text(json.dumps(contract,ensure_ascii=False,indent=2),encoding='utf-8')
    read_contract(tmp);tmp.replace(CONTRACT)
print(json.dumps({"device":device,"e5_shape":[1,384],"rerank_verified":True,"contract":contract},ensure_ascii=False,indent=2))
