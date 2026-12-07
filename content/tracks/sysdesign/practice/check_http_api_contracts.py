"""Exercise fixture sessions, resource checks, idempotency and pagination in Chrome."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from http.cookies import SimpleCookie
from threading import Thread,RLock
from urllib.parse import urlsplit,parse_qs
import asyncio,hashlib,json,secrets,sqlite3
from playwright.async_api import async_playwright

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

async def run():
    names=['learn/apis.yaml','learn/authentication-authorization.yaml','learn/rate-limiting.yaml',
           'questions/communication.yaml','questions/architecture.yaml','questions/reliability.yaml',
           'decks/sd-comm-reliability.yaml','decks/sd-architecture.yaml']
    hashes={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in names}
    initial=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    old={p['path']:p['sha256'] for p in initial['source_files']}
    allowed={p['path']:p['after_sha256'] for p in json.loads((E/'diagram-geometry-amendments.json').read_text(encoding='utf-8'))['rows']}
    assert all(sha==allowed.get(p,old[p]) for p,sha in hashes.items())
    db=sqlite3.connect(':memory:',check_same_thread=False)
    db.executescript('CREATE TABLE payments(id INTEGER PRIMARY KEY,actor TEXT,amount INTEGER);'
                    'CREATE TABLE receipts(actor TEXT,key TEXT,amount INTEGER,body TEXT,PRIMARY KEY(actor,key));'
                    'CREATE TABLE items(id INTEGER PRIMARY KEY);INSERT INTO items VALUES(10),(20),(30),(40);')
    sessions={};roles={'alice':'member','bob':'member','carol':'editor'}
    documents={'alice':'alice','bob':'bob','carol':'carol'};lock=RLock();calls=[]
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def principal(self):
            cookie=SimpleCookie();cookie.load(self.headers.get('Cookie',''))
            sid=cookie['sid'].value if 'sid' in cookie else None
            return sessions.get(sid)
        def reply(self,status,value=None,headers=None):
            body=b'' if value is None else json.dumps(value).encode()
            self.send_response(status);self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store')
            for key,value in (headers or {}).items():self.send_header(key,value)
            self.end_headers();self.wfile.write(body)
            if self.path not in ['/','/favicon.ico']:calls.append(dict(method=self.command,path=self.path,status=status))
        def do_GET(self):
            if self.path=='/':
                body=b'<!doctype html><html><title>Private HTTP fixture</title><body>Fixture</body></html>'
                self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(body)))
                self.end_headers();self.wfile.write(body);return
            actor=self.principal()
            if actor is None:return self.reply(401,{'error':'unauthenticated'})
            if self.path.startswith('/documents/'):
                resource=self.path.rsplit('/',1)[1]
                if resource not in documents:return self.reply(404,{'error':'not_found'})
                if documents[resource]!=actor:return self.reply(403,{'error':'forbidden'})
                return self.reply(200,{'id':resource,'owner':actor})
            if self.path.startswith('/items'):
                query=parse_qs(urlsplit(self.path).query)
                with lock:
                    if 'after' in query:rows=db.execute('SELECT id FROM items WHERE id>? ORDER BY id LIMIT 2',(int(query['after'][0]),)).fetchall()
                    else:rows=db.execute('SELECT id FROM items ORDER BY id LIMIT 2 OFFSET ?',(int(query.get('offset',['0'])[0]),)).fetchall()
                return self.reply(200,{'ids':[r[0] for r in rows]})
            self.reply(404,{'error':'not_found'})
        def do_POST(self):
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<2048:return self.reply(400,{'error':'invalid_size'})
            body=json.loads(self.rfile.read(size))
            if self.path=='/issue-fixture-session':
                actor=body.get('principal')
                if actor not in roles:return self.reply(400,{'error':'unknown_fixture_principal'})
                sid=secrets.token_urlsafe(24)
                with lock:sessions[sid]=actor
                return self.reply(200,{'principal':actor},{'Set-Cookie':f'sid={sid}; HttpOnly; SameSite=Strict; Path=/'})
            actor=self.principal()
            if actor is None:return self.reply(401,{'error':'unauthenticated'})
            if self.path!='/payments':return self.reply(404,{'error':'not_found'})
            key=self.headers.get('Idempotency-Key');amount=body.get('amount')
            if not key or len(key)>64 or type(amount) is not int or amount<=0:return self.reply(400,{'error':'invalid_request'})
            with lock:
                db.execute('BEGIN')
                try:
                    previous=db.execute('SELECT amount,body FROM receipts WHERE actor=? AND key=?',(actor,key)).fetchone()
                    if previous:
                        db.rollback()
                        if previous[0]!=amount:return self.reply(409,{'error':'idempotency_payload_mismatch'})
                        return self.reply(201,json.loads(previous[1]))
                    row=db.execute('INSERT INTO payments(actor,amount) VALUES(?,?)',(actor,amount))
                    response={'id':row.lastrowid,'actor':actor,'amount':amount}
                    db.execute('INSERT INTO receipts VALUES(?,?,?,?)',(actor,key,amount,json.dumps(response)))
                    db.commit()
                except BaseException:db.rollback();raise
            self.reply(201,response)
        def do_DELETE(self):
            actor=self.principal()
            if actor is None:return self.reply(401,{'error':'unauthenticated'})
            resource=self.path.rsplit('/',1)[1]
            if roles[actor]!='editor':return self.reply(403,{'error':'role_denied'})
            if resource not in documents:return self.reply(404,{'error':'not_found'})
            if documents[resource]!=actor:return self.reply(403,{'error':'owner_denied'})
            del documents[resource];self.reply(204)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}'
    errors=[]
    try:
        async with async_playwright() as p:
            browser=await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
            try:
                async def page():
                    context=await browser.new_context();tab=await context.new_page()
                    tab.on('pageerror',lambda exc:errors.append(str(exc)))
                    assert (await tab.goto(base)).status==200
                    return context,tab
                async def call(tab,method,path,body=None,headers=None):
                    return await tab.evaluate('''async ({method,path,body,headers}) => {
                      const r=await fetch(path,{method,headers:{'Content-Type':'application/json',...headers},
                        body:body===null?undefined:JSON.stringify(body),credentials:'same-origin',cache:'no-store'});
                      const text=await r.text();return {status:r.status,body:text?JSON.parse(text):null};
                    }''',dict(method=method,path=path,body=body,headers=headers or {}))
                anon_ctx,anon=await page()
                assert (await call(anon,'GET','/documents/alice'))['status']==401
                alice_ctx,alice=await page();bob_ctx,bob=await page();carol_ctx,carol=await page()
                for tab,actor in [(alice,'alice'),(bob,'bob'),(carol,'carol')]:
                    assert (await call(tab,'POST','/issue-fixture-session',{'principal':actor}))['status']==200
                cookies=await alice_ctx.cookies()
                sid=next(c for c in cookies if c['name']=='sid');assert sid['httpOnly'] and sid['sameSite']=='Strict'
                assert 'sid=' not in await alice.evaluate('document.cookie')
                assert (await call(alice,'GET','/documents/alice'))['status']==200
                assert (await call(alice,'GET','/documents/bob'))['status']==403
                assert (await call(alice,'DELETE','/documents/alice',headers={'X-Role':'editor'}))['status']==403
                assert (await call(bob,'GET','/documents/bob'))['status']==200
                deletion=[(await call(carol,'DELETE','/documents/carol'))['status'],(await call(carol,'DELETE','/documents/carol'))['status']]
                assert deletion==[204,404] and 'carol' not in documents
                key={'Idempotency-Key':'pay1'}
                first=await call(alice,'POST','/payments',{'amount':100},key)
                repeat=await call(alice,'POST','/payments',{'amount':100},key)
                assert first==repeat and first['status']==201
                assert (await call(alice,'POST','/payments',{'amount':101},key))['status']==409
                other=await call(bob,'POST','/payments',{'amount':100},key)
                assert other['status']==201 and other['body']['id']!=first['body']['id']
                assert (await call(alice,'POST','/payments',{'amount':100}))['status']==400
                concurrent=await asyncio.gather(*[call(alice,'POST','/payments',{'amount':50},{'Idempotency-Key':'pay2'}) for _ in range(2)])
                assert concurrent[0]==concurrent[1] and concurrent[0]['status']==201
                with lock:assert db.execute('SELECT count(*) FROM payments').fetchone()[0]==3
                start=await call(alice,'GET','/items?offset=0');assert start['body']['ids']==[10,20]
                with lock:db.execute('INSERT INTO items VALUES(15)');db.commit()
                offset=await call(alice,'GET','/items?offset=2');cursor=await call(alice,'GET','/items?after=20')
                assert offset['body']['ids']==[20,30] and cursor['body']['ids']==[30,40]
                with lock:
                    for token in [k for k,v in sessions.items() if v=='alice']:del sessions[token]
                assert (await call(alice,'GET','/documents/alice'))['status']==401
                assert (await call(bob,'GET','/documents/bob'))['status']==200
                assert not errors
                result=dict(passed=True,browser=browser.version,source_sha256=hashes,
                    scope='Private Chrome/HTTP/SQLite fixture;session issuance is a test harness,not password authentication or production security assessment',
                    authorization=dict(anonymous=401,own_resource=200,other_owner=403,forged_role_header=403,revoked_session=401),
                    cookie=dict(http_only=True,same_site='Strict',javascript_cannot_read_sid=True,authenticated_fetch_still_works=True,
                        secure_cookie_verified=False,tls_tested=False,csrf_protection_verified=False),
                    delete=dict(statuses=deletion,final_resource_absent=True),
                    idempotency=dict(retry_returns_same_receipt=True,different_payload=409,missing_key=400,actor_namespace_separate=True,
                        concurrent_same_key_same_receipt=True,total_payment_rows=3,external_payment_provider_tested=False,retention_or_crash_recovery_tested=False),
                    pagination=dict(first=[10,20],inserted_after_first=15,offset_second=[20,30],keyset_second=[30,40],
                        snapshot_consistency_proved=False,performance_benchmark=False),
                    api_calls=calls,javascript_errors=errors,oauth_oidc_jwt_runtime_tested=False,graphql_grpc_runtime_tested=False,
                    fixture_database_writes=True,project_database_writes=0,external_network_calls=0,source_edits=0,ids_changed=0,
                    full_track_complete=False,seeded=False,deployed=False)
            finally:await browser.close()
    finally:
        server.shutdown();server.server_close();thread.join(5);db.close()
    assert not thread.is_alive();result['http_server_closed']=True;result['fixture_sqlite_closed']=True
    (E/'http-api-contract-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k in ['passed','browser','authorization','delete','idempotency','pagination','project_database_writes','http_server_closed']}))

if __name__=='__main__':asyncio.run(run())
