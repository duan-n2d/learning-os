"""Observe real Chrome caching of redirects and compute bounded short-code examples."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread,Lock
from math import exp,log,sqrt
import asyncio,hashlib,json,sqlite3
from playwright.async_api import async_playwright

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

async def run():
    names=['learn/design-url-shortener.yaml','questions/architecture.yaml','decks/sd-architecture.yaml']
    hashes={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in names}
    old={p['path']:p['sha256'] for p in json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))['source_files']}
    assert all(sha==old[p] for p,sha in hashes.items())
    counts={'cache_redirect':0,'no_store_redirect':0,'target':0};lock=Lock()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            if self.path in ['/cached-302','/no-store-302']:
                key='cache_redirect' if self.path=='/cached-302' else 'no_store_redirect'
                with lock:counts[key]+=1
                self.send_response(302);self.send_header('Location','/target')
                self.send_header('Cache-Control','public,max-age=600' if key=='cache_redirect' else 'no-store')
                self.send_header('Content-Length','0');self.end_headers();return
            if self.path=='/target':
                with lock:counts['target']+=1
                body=b'{"ok":true}';content='application/json'
            else:body=b'<!doctype html><title>Redirect fixture</title><body>Fixture</body>';content='text/html'
            self.send_response(200);self.send_header('Cache-Control','no-store');self.send_header('Content-Type',content)
            self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    db=sqlite3.connect(':memory:')
    try:
        async with async_playwright() as p:
            browser=await p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
            try:
                context=await browser.new_context(service_workers='block');page=await context.new_page()
                assert (await page.goto(f'http://127.0.0.1:{server.server_port}/')).status==200
                # No route interception or request cache override:use the real browser HTTP cache.
                outcomes=[]
                for route in ['/cached-302','/cached-302','/no-store-302','/no-store-302']:
                    outcomes.append(await page.evaluate('''async path=>{const r=await fetch(path);return {status:r.status,ok:(await r.json()).ok};}''',route))
                assert all(row==dict(status=200,ok=True) for row in outcomes)
                assert counts==dict(cache_redirect=1,no_store_redirect=2,target=4),counts
                browser_version=browser.version
            finally:await browser.close()
        db.execute('CREATE TABLE links(code TEXT PRIMARY KEY,url TEXT NOT NULL)')
        db.execute('INSERT INTO links VALUES(?,?)',('same','https://one.example'));db.commit()
        collision_rejected=False
        try:db.execute('INSERT INTO links VALUES(?,?)',('same','https://two.example'))
        except sqlite3.IntegrityError:db.rollback();collision_rejected=True
        assert collision_rejected and db.execute('SELECT url FROM links WHERE code=?',('same',)).fetchone()[0]=='https://one.example'
        db.execute('INSERT INTO links VALUES(?,?)',('retry','https://two.example'));db.commit()
        space=62**7;n=100000000;expected_pairs=n*(n-1)/(2*space)
        assert space==3521614606208 and expected_pairs>1000
        result=dict(passed=True,scope='Actual Chrome fetch/redirect cache and SQL unique constraint;not exact human-click analytics,security or load benchmark',
            source_sha256=hashes,browser=browser_version,redirect=dict(client_fetches=4,status=302,origin_counts=counts,
                explicit_freshness_reused_302=True,no_store_redirect_reached_origin_twice=True,service_workers_blocked=True,
                browser_route_interception_used=False),
            collision=dict(unique_constraint_rejected_duplicate_code=collision_rejected,old_mapping_not_overwritten=True,
                alternate_code_inserted=True,actual_hash_collision_generation_tested=False),
            math=dict(base62_length=7,code_space=space,assumed_uniform_independent_codes=n,expected_collision_pairs_approx=expected_pairs,
                birthday_50_percent_count_approx=sqrt(2*space*log(2)),no_collision_probability_poisson_approx=exp(-expected_pairs),
                average_creates_per_second_30_day_month=n/(30*24*60*60),raw_bytes_per_month_assuming_500_bytes=n*500),
            fixture_database_writes=True,project_database_writes=0,external_network_calls=0,source_edits=0,ids_changed=0,
            full_track_complete=False,seeded=False,deployed=False)
    finally:server.shutdown();server.server_close();thread.join(5);db.close()
    assert not thread.is_alive();result['http_server_closed']=True;result['sqlite_closed']=True
    (E/'shortener-redirect-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,browser=browser_version,redirect_origin_counts=counts,base62_space=space,
                         expected_collision_pairs_approx=expected_pairs,sql_collision_rejected=collision_rejected)))

if __name__=='__main__':asyncio.run(run())
