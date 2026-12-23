"""Host Python 3.10+ only. TLS 검증 유지. Agent 호출은 명시적 --ask일 때만."""
import argparse, getpass, hashlib, json, ssl, time, urllib.request, urllib.error
from pathlib import Path
from urllib.parse import urlsplit
p=argparse.ArgumentParser();p.add_argument('--url',required=True);p.add_argument('--ca',required=True)
p.add_argument('--fingerprint',required=True);p.add_argument('--ask',action='store_true');p.add_argument('--service',required=True);p.add_argument('--device',choices=['cpu','cuda:0'],required=True)
p.add_argument('--app-id',required=True);a=p.parse_args()
u=urlsplit(a.url)
if u.port!=18080 or u.scheme!='https' or not u.hostname or u.username or u.password or u.path not in ('','/') or u.query or u.fragment:
    p.error('Use https://HOST:18080 only')
pem=Path(a.ca).read_text(encoding='ascii');actual=hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem)).hexdigest()
if actual!=a.fingerprint.lower().replace(':',''):raise SystemExit('Certificate fingerprint mismatch')
context=ssl.create_default_context(cafile=a.ca)
# Peer LAN requests must not be sent via system HTTP proxies.
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=context),NoRedirect())
base=a.url.rstrip('/')
def call(path,token='',body=None):
    headers={'Accept':'application/json'}
    if token:headers['X-Lab-Token']=token
    data=None if body is None else json.dumps(body,ensure_ascii=False).encode('utf-8')
    if data is not None:headers['Content-Type']='application/json'
    req=urllib.request.Request(base+path,data=data,headers=headers)
    t=time.perf_counter()
    try:
        with opener.open(req,timeout=180) as res:
            obj=json.load(res);print(json.dumps({'path':path,'http':res.status,'elapsed_ms':round((time.perf_counter()-t)*1000,1),'response':obj},ensure_ascii=False,indent=2));return obj
    except urllib.error.HTTPError as exc:
        print('HTTP error:',exc.code,exc.read(4096).decode('utf-8','replace'));raise SystemExit(1)
alive=call('/healthz')
if alive.get('service_id')!=a.service or alive.get('app_id')!=a.app_id:raise SystemExit('Wrong mentee or project. Do not enter token.')
token=getpass.getpass('Peer lab token (not OpenAI key): ')
health=call('/health',token)
if health.get('device')!=a.device or health.get('eligible_vectors')!=180:raise SystemExit('Unexpected ready vector count')
if a.ask:
    if not alive.get('paid'):raise SystemExit('Paid mode is OFF')
    if input('One paid Agent request. Owner approved? Type YES: ')!='YES':raise SystemExit('Not run')
    question='보고서 1의 클래스 가중치 실험 핵심 내용을 요약해줘.'
    obj=call('/api/v1/agent/ask',token,{'question':question,'category_code':'EXPERIMENT'})
    if not obj.get('answer') or obj.get('status')!='completed' or not obj.get('validation',{}).get('citations_match_context') or not obj.get('validation',{}).get('required_tools_observed') or not obj.get('sources') or any(src.get('report_id') != 1 for src in obj['sources']) or not any(t.get('tool')=='rag_search' and t.get('status')=='found' for t in obj.get('tool_trace',[])):
        raise SystemExit('Response needs review; not a completed RAG verification')
