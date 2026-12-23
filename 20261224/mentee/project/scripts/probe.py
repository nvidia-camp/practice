"""유료 호출 없이 Day30 본인의 E5 → pgvector → CrossEncoder 경로를 한 번 실행합니다."""
import json, os
from app.core.runtime import Runtime
from app.rag.retriever import Retriever
from app.services.metrics import Meter
if os.environ.get('OPENAI_API_KEY'):raise SystemExit('paid-off 실행 후 점검하세요.')
rt=Runtime()
try:
    meter=Meter(rt.settings)
    h=rt.health()
    q='보고서 1의 클래스 가중치 실험 핵심 내용을 요약해줘.'
    candidates=Retriever(rt.repo,rt.embedder).search(q,'EXPERIMENT',8,meter,exact_ids={1})
    output=rt.reranker.rank(q,candidates,meter)
    ids=[d.metadata['report_id'] for d in output]
    if ids!=[1] or h['eligible_vectors']!=180 or meter.model_calls:raise SystemExit('검색 결과 확인 필요')
    print(json.dumps(dict(device=h['device'],reports=ids,model_calls=meter.model_calls,
                          stages=meter.stages),ensure_ascii=False,indent=2))
finally:
    rt.close()

