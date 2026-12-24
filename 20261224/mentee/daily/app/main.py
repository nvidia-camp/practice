"""7교시 선택 예제. 단어를 세어 횟수가 많은 순서대로 반환한다."""
from collections import Counter
from pathlib import Path
import logging, re, unicodedata
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel,Field
app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
class Text(BaseModel):
    text:str=Field(min_length=1,max_length=3000)
@app.get('/')
def home():
    return FileResponse(Path(__file__).resolve().parents[1]/'frontend/index.html')
@app.get('/health')
def health():return {'ok': True}
@app.post('/api/count')
def count(data:Text):
    words=re.findall(r'[^\W_]+',unicodedata.normalize('NFC',data.text).casefold())
    if not words: raise HTTPException(422,'한 단어 이상 입력하세요.')
    counts=Counter(words)
    logging.getLogger('uvicorn.error').info('count total=%d unique=%d',len(words),len(counts))
    return {'total':len(words),'unique':len(counts),'words':counts.most_common()}
