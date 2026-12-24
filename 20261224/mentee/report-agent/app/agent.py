"""유료 API 없이 E5로 검색하고 원문에서 문장을 추출한다."""
from pathlib import Path
import os,re
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

MODEL='intfloat/multilingual-e5-small'
class ReportAgent:
    def __init__(self):
        path=Path(os.getenv('MODEL_DIR','models'))
        if not (path/'model.onnx').is_file():
            raise RuntimeError('E5 파일이 없습니다. 프로젝트에서 python prepare_model.py를 실행하세요.')
        self.tokenizer=Tokenizer.from_file(str(path/'tokenizer.json'))
        self.tokenizer.enable_truncation(max_length=512)
        cfg=ort.SessionOptions()
        cfg.intra_op_num_threads=2
        cfg.inter_op_num_threads=1
        self.session=ort.InferenceSession(str(path/'model.onnx'),cfg,providers=['CPUExecutionProvider'])
        self.encode('모델 준비 확인')

    def encode(self,text,query=False):
        tokens=self.tokenizer.encode(('query: ' if query else 'passage: ')+text)
        arrays={'input_ids':tokens.ids,'attention_mask':tokens.attention_mask,'token_type_ids':tokens.type_ids}
        feed={k:np.asarray([v],dtype=np.int64) for k,v in arrays.items()}
        states=self.session.run(None, feed)[0][0]
        vector=np.average(states, axis=0, weights=tokens.attention_mask)
        if vector.size!=384 or not np.isfinite(vector).all() or np.linalg.norm(vector)==0:
            raise ValueError('E5 출력이 올바르지 않습니다.')
        return (vector/np.linalg.norm(vector)).tolist()

    def summarize(self,row):
        sentences=[s.strip() for s in re.split(r'(?<=[.!?。])\s+|\n+',row['content']) if s.strip()]
        keywords=set(re.findall(r'\w{2,}',row['title']+' '+row['overview']))
        def score(i):
            return len(keywords.intersection(re.findall(r'\w{2,}',sentences[i])))+1/(1+i)
        ranked=sorted(range(len(sentences)),key=score,reverse=True)[:2]
        return {'report_id':row['report_id'],'title':row['title'],'method':'원문 문장 추출',
                'summary':' '.join(sentences[i] for i in sorted(ranked))}
