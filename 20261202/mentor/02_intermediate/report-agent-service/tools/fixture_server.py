"""별도 localhost Fixture 서버. 실제 Runtime·DB·GPU·LLM을 import하지 않는다.
UI 코드는 수정하지 않고 동일 상대 URL로 교육용 응답만 반환한다.
"""
import argparse, html, json, threading, time, socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
ROOT=Path(__file__).resolve().parents[1]
FIXTURES=json.loads((ROOT/'fixtures/ui_cases.json').read_text(encoding='utf-8'))
EXTRA=json.loads((ROOT/'fixtures/extra_cases.json').read_text(encoding='utf-8'))
FIXTURES+=EXTRA
CASES={c['id']:c for c in FIXTURES}
STATIC={'/':'index.html','/static/styles.css':'styles.css','/static/app.js':'app.js'}
MIME={'index.html':'text/html','styles.css':'text/css','app.js':'text/javascript'}

class FixtureServer(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self, address, root=ROOT, case='count', delay=.4):
        self.root=Path(root);self.case=case;self.delay=delay;self.last=None;self.calls=0;self.lock=threading.Lock()
        super().__init__(address,Handler)

class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(self, format, *args):pass  # 요청 원문 기록 금지
    def send_bytes(self, code, body, mime='application/json', declared=None):
        self.send_response(code);self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body) if declared is None else declared));self.send_header('Cache-Control','no-store')
        self.send_header('X-Day33-Mode','fixture');self.send_header('Connection','close');self.end_headers()
        self.close_connection=True
        try:self.wfile.write(body);self.wfile.flush()
        except (BrokenPipeError,ConnectionResetError):pass
    def json(self, code, obj):self.send_bytes(code,json.dumps(obj,ensure_ascii=False).encode())
    def do_GET(self):
        path=urlsplit(self.path).path
        if path in STATIC:
            p=self.server.root/'app/static'/STATIC[path]
            if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to((self.server.root/'app/static').resolve()):self.send_bytes(404,'실습 04에서 Frontend를 먼저 생성하세요.'.encode(),'text/plain');return
            self.send_bytes(200,p.read_bytes(),MIME[p.name]);return
        if path=='/__last':
            with self.server.lock: payload={'mode':'fixture','case':self.server.case,'calls':self.server.calls,'last':self.server.last}
            self.json(200,payload);return
        if path=='/__cases':
            with self.server.lock:c=CASES[self.server.case];calls=self.server.calls
            esc=html.escape
            options=''.join(f'<option value="{esc(x["id"])}"'+(' selected' if x['id']==c['id'] else '')+f'>{esc(x["id"]+" · "+x["label"])}</option>' for x in FIXTURES)
            body=f'''<!doctype html><html lang="ko"><meta charset="utf-8"><title>Day33 Fixture</title><body style="font:16px system-ui;max-width:900px;margin:30px auto;padding:16px"><h1>Day33 Fixture 전용 (실제 AI 호출 없음)</h1><p>현재: {esc(c['label'])} · 요청 수 {calls}</p><form method="post" action="/__select"><select name="case">{options}</select><button>사례 선택·기록 초기화</button></form><p>질문을 복사하고 <a href="/" target="_blank" rel="noopener">테스트 UI</a>에서 Category={esc(c.get('category_code') or '전체(null)')}로 전송:</p><textarea rows="3" style="width:100%" readonly>{esc(c['question'])}</textarea><p>기대 HTTP: {c['http'] or '응답 없음'}. <a href="/__last" target="_blank">실제 수신한 Fixture 요청 기록</a></p><pre style="white-space:pre-wrap">{esc(json.dumps(c.get('data'),ensure_ascii=False,indent=2))}</pre><p>실제 서비스: http://127.0.0.1:8000/ (이 서버와 분리). 응답이 달라져도 실제 DB 오류로 해석하지 마세요.</p></body></html>'''
            self.send_bytes(200,body.encode(),'text/html');return
        self.json(404,{'error':{'code':'FIXTURE_ONLY'}})
    def do_POST(self):
        path=urlsplit(self.path).path
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<=length<=65536:raise ValueError()
            body=self.rfile.read(length)
        except Exception:self.json(400,{'error':{'code':'FIXTURE_BAD_REQUEST'}});return
        if path=='/__select':
            try:
                case=(json.loads(body)['case'] if 'application/json' in self.headers.get('Content-Type','') else parse_qs(body.decode())['case'][0])
                if case not in CASES:raise ValueError()
            except Exception:self.json(400,{'error':{'code':'FIXTURE_CASE'}});return
            with self.server.lock:self.server.case=case;self.server.calls=0;self.server.last=None
            self.send_response(303);self.send_header('Location','/__cases');self.send_header('Content-Length','0');self.send_header('Connection','close');self.end_headers();self.close_connection=True;return
        if path!='/api/v1/agent/ask':self.json(404,{'error':{'code':'FIXTURE_ONLY'}});return
        try:payload=json.loads(body)
        except Exception:self.json(400,{'error':{'code':'FIXTURE_BAD_JSON'}});return
        with self.server.lock:
            case=CASES[self.server.case];self.server.calls+=1
            ok=(isinstance(payload,dict) and set(payload)=={'question','category_code'} and payload['question']==case['question'] and payload['category_code']==case.get('category_code') and 'application/json' in self.headers.get('Content-Type',''))
            # 일치 여부만 기록한다. 실제 보고서/키를 넣지 말 것.
            self.server.last={'path':path,'method':'POST','case':case['id'],'payload_matches':ok,'content_type_json':'application/json' in self.headers.get('Content-Type','')}
        if not ok:self.json(422,{'error':{'code':'VALIDATION_ERROR','message':'Fixture 질문 및 지정 Category를 확인하세요.','details':{}}});return
        time.sleep(self.server.delay)
        if case['http']==0:
            self.close_connection=True
            try:self.connection.shutdown(socket.SHUT_RDWR)
            except OSError:pass
            return
        if case.get('bodyfail'):
            self.send_bytes(case['http'],b'{"partial":',declared=512);return
        if case.get('badjson'):
            self.send_bytes(case['http'],b'<html>fixture non JSON response</html>','text/html');return
        self.json(case['http'],case['data'])

def main():
    p=argparse.ArgumentParser();p.add_argument('--case',choices=CASES,default='count');p.add_argument('--port',type=int,default=8010);p.add_argument('--delay',type=float,default=.4);a=p.parse_args()
    if a.port==8000 or not 0<=a.delay<=5:p.error('8000은 Live 전용; delay 0~5초')
    with FixtureServer(('127.0.0.1',a.port),case=a.case,delay=a.delay) as server:
        print(f'FIXTURE ONLY: http://127.0.0.1:{a.port}/__cases (실제 API 호출 없음)',flush=True)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
if __name__=='__main__':main()
