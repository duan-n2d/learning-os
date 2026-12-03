"""Execute the actual article snippets through HTTP loopback and durable queue logic."""
from datetime import datetime,timezone,timedelta
from email.utils import format_datetime
import hashlib,hmac,json,re,sqlite3,threading,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
import requests

SOURCE=Path(__file__).resolve().parents[1]/'library/api-and-event-ingestion.md'
BLOCKS=re.findall(r'```python\n(.*?)```',SOURCE.read_text(encoding='utf-8'),re.S)
scope={}
for code in BLOCKS:
    if '# lab:' in code:exec(compile(code,str(SOURCE),'exec'),scope)
get=scope['get_with_backoff'];handle=scope['handle']
NOW=datetime(2026,1,1,tzinfo=timezone.utc);STAMP=int(NOW.timestamp());SECRET=b'authored-lab-key'


class Queue:
    def __init__(self):
        self.db=sqlite3.connect(':memory:',check_same_thread=False,isolation_level=None)
        self.db.execute('CREATE TABLE events(id TEXT PRIMARY KEY,body BLOB NOT NULL)')
        self.lock=threading.Lock();self.fail=False
    def send(self,body,dedupe_id):
        with self.lock:
            if self.fail:raise OSError('injected storage failure')
            self.db.execute('BEGIN')
            try:
                old=self.db.execute('SELECT body FROM events WHERE id=?',(dedupe_id,)).fetchone()
                if old and old[0]!=body:raise ValueError('conflicting event id')
                if not old:self.db.execute('INSERT INTO events VALUES(?,?)',(dedupe_id,body))
                self.db.execute('COMMIT')
            except BaseException:self.db.execute('ROLLBACK');raise


class API(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hits={};cls.queue=Queue()
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*_):pass
            def do_GET(self):
                key=self.path;cls.hits[key]=cls.hits.get(key,0)+1
                code=200;headers={};body=b'{"data":[1,2]}'
                if key=='/retry' and cls.hits[key]==1:code,headers=429,{'Retry-After':'0'}
                elif key=='/date' and cls.hits[key]==1:code,headers=503,{'Retry-After':format_datetime(NOW+timedelta(seconds=2),usegmt=True)}
                elif key=='/limit':code,headers=429,{'Retry-After':'0'}
                elif key=='/wait':code,headers=429,{'Retry-After':'999999'}
                elif key=='/bad':code=400
                elif key=='/large':body=b'x'*65537
                elif key=='/json':body=b'not json'
                elif key=='/graphql':body=b'{"errors":[{"message":"denied"}],"data":null}'
                self.send_response(code)
                for k,v in headers.items():self.send_header(k,v)
                self.end_headers();self.wfile.write(body)
            def do_POST(self):
                size=int(self.headers.get('Content-Length','0'))
                if size>65536:self.send_response(413);self.end_headers();return
                request=SimpleNamespace(body=self.rfile.read(size),headers=self.headers)
                try:status=handle(request,SECRET,cls.queue,now=lambda:STAMP)
                except OSError:status=503
                self.send_response(status);self.end_headers()
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.base=f'http://127.0.0.1:{cls.server.server_port}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join(timeout=2);cls.queue.db.close()
    def test_get_retry_seconds_http_date_and_closing(self):
        waits=[]
        with requests.Session() as session:
            self.assertEqual(get(session,self.base+'/retry',{},sleep=waits.append),{'data':[1,2]})
            self.assertEqual(get(session,self.base+'/date',{},sleep=waits.append,now=lambda:NOW),{'data':[1,2]})
        self.assertEqual(waits,[0,2]);self.assertEqual(self.hits['/retry'],2);self.assertEqual(self.hits['/date'],2)
    def test_attempt_budget_and_fixed_client_error(self):
        with requests.Session() as session:
            with self.assertRaisesRegex(RuntimeError,'attempt_limit'):get(session,self.base+'/limit',{},sleep=lambda _:None)
            with self.assertRaisesRegex(ValueError,'outside_budget'):get(session,self.base+'/wait',{},sleep=lambda _:None)
            with self.assertRaises(requests.HTTPError):get(session,self.base+'/bad',{})
        self.assertEqual(self.hits['/limit'],3);self.assertEqual(self.hits['/wait'],1);self.assertEqual(self.hits['/bad'],1)
    def test_body_limit_json_and_graphql_error_policy(self):
        with requests.Session() as session:
            with self.assertRaisesRegex(ValueError,'response_too_large'):get(session,self.base+'/large',{})
            with self.assertRaises(json.JSONDecodeError):get(session,self.base+'/json',{})
            result=get(session,self.base+'/graphql',{})
            # Generic GET does not choose a GraphQL policy. The loader must fail on errors before loading.
            self.assertTrue(result['errors']);self.assertIsNone(result['data'])
    def test_article_event_fold_and_unsupported_type(self):
        sample={}
        code=next(c for c in BLOCKS if 'def apply(state, event)' in c)
        exec(compile(code,str(SOURCE),'exec'),sample)
        state=None
        for event in [{'type':'OrderPlaced'},{'type':'ItemAdded','price_cents':125},{'type':'OrderPaid'}]:
            state=sample['apply'](state,event)
        self.assertEqual(state,{'status':'paid','total':125})
        with self.assertRaisesRegex(ValueError,'unsupported_event_type'):sample['apply'](state,{'type':'UnrecognizedV2'})
    def post(self,body,stamp=STAMP,signature=None,extra=None):
        signed=str(stamp).encode()+b'.'+body
        headers={'X-Timestamp':str(stamp),'X-Signature':signature or hmac.new(SECRET,signed,hashlib.sha256).hexdigest(),**(extra or {})}
        return requests.post(self.base+'/webhook',data=body,headers=headers,timeout=3)
    def test_webhook_signed_id_duplicate_and_conflict(self):
        body=b'{"id":"E1","amount":100}'
        for extra in [None,{'X-Event-Id':'attacker-changed-header'}]:
            with self.post(body,extra=extra) as response:self.assertEqual(response.status_code,202)
        with self.post(b'{"id":"E1","amount":101}') as response:self.assertEqual(response.status_code,409)
        self.assertEqual(self.queue.db.execute("SELECT COUNT(*) FROM events WHERE id='E1'").fetchone()[0],1)
    def test_webhook_rejects_stale_bad_signature_shape_and_failed_storage(self):
        body=b'{"id":"E2"}'
        for kwargs in [{'stamp':STAMP-301},{'signature':'bad'}]:
            with self.post(body,**kwargs) as response:self.assertEqual(response.status_code,401)
        for invalid in [b'not json',b'{"id":null}']:
            with self.post(invalid) as response:self.assertEqual(response.status_code,400)
        self.queue.fail=True
        try:
            with self.post(body) as response:self.assertEqual(response.status_code,503)
        finally:self.queue.fail=False
        self.assertEqual(self.queue.db.execute("SELECT COUNT(*) FROM events WHERE id='E2'").fetchone()[0],0)


if __name__=='__main__':unittest.main(verbosity=2)
