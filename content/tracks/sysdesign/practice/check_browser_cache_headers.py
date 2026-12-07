"""Probe browser cache semantics over real loopback HTTP without route interception."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread,Lock
from playwright.sync_api import sync_playwright
import hashlib,json

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    prior=E/'browser-cache-header-observations.json'
    failed_assumption=E/'browser-cache-header-no-automatic-validation.json'
    if prior.exists() and not failed_assumption.exists():failed_assumption.write_bytes(prior.read_bytes())
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'));hashes={}
    for name in ['learn/stateless.yaml','learn/caching.yaml','learn/cdn.yaml']:
        hashes[name]=hashlib.sha256((R/name).read_bytes()).hexdigest()
        assert hashes[name]==next(f['sha256'] for f in baseline['source_files'] if f['path']==name)
    lock=Lock();requests=[]
    payloads={'/private':('private-v1','private, max-age=600',None),
              '/no-store':('store-v1','no-store','"store-1"'),
              '/no-cache':('validate-v1','no-cache','"validate-1"'),
              '/assets/old-hash.js':('old asset','public, max-age=600, immutable',None),
              '/assets/new-hash.js':('new asset','public, max-age=600, immutable',None)}
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            if self.path=='/harness':
                data=b'<!doctype html><title>Local cache review</title><p>Cache probe</p>'
                self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Cache-Control','no-store')
                self.send_header('Content-Length',str(len(data)));self.send_header('Connection','close');self.end_headers();self.wfile.write(data);return
            if self.path not in payloads:self.send_error(404);return
            with lock:body,control,etag=payloads[self.path]
            status=304 if etag and self.headers.get('If-None-Match')==etag else 200
            data=body.encode() if status==200 else b''
            with lock:requests.append(dict(path=self.path,if_none_match=self.headers.get('If-None-Match'),status=status,cache_control=control))
            self.send_response(status);self.send_header('Content-Type','text/plain');self.send_header('Cache-Control',control)
            if etag:self.send_header('ETag',etag)
            # A304 has no body;do not replace the cached representation length with zero.
            if status!=304:self.send_header('Content-Length',str(len(data)))
            self.send_header('Connection','close');self.end_headers()
            if data:self.wfile.write(data)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler);server.daemon_threads=True
    thread=Thread(target=server.serve_forever,kwargs={'poll_interval':0.05},daemon=True);thread.start()
    origin='http://127.0.0.1:'+str(server.server_address[1]);observations={}
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
            try:
                context=browser.new_context();page=context.new_page();page.goto(origin+'/harness',wait_until='domcontentloaded')
                def fetch(path):return page.evaluate('(path)=>fetch(path).then(r=>r.text())',path)
                observations['private_first']=fetch('/private')
                with lock:payloads['/private']=('private-v2','private, max-age=600',None)
                observations['private_second']=fetch('/private')
                assert observations['private_first']==observations['private_second']=='private-v1'
                observations['no_store_first']=fetch('/no-store')
                with lock:payloads['/no-store']=('store-v2','no-store','"store-2"')
                observations['no_store_second']=fetch('/no-store')
                assert observations['no_store_first']=='store-v1' and observations['no_store_second']=='store-v2'
                observations['no_cache_first']=fetch('/no-cache');observations['no_cache_second']=fetch('/no-cache')
                assert observations['no_cache_first']==observations['no_cache_second']=='validate-v1'
                with lock:payloads['/no-cache']=('validate-v2','no-cache','"validate-2"')
                observations['no_cache_changed']=fetch('/no-cache');assert observations['no_cache_changed']=='validate-v2'
                # Caches may decline storage. Probe conditional GET explicitly rather than
                # assuming this Chromium build automatically retains a no-cache response.
                observations['explicit_conditional']=page.evaluate('''async()=>{
                  const r=await fetch('/no-cache',{cache:'no-store',headers:{'If-None-Match':'"validate-2"'}});
                  return {status:r.status,body:await r.text()};
                }''')
                assert observations['explicit_conditional']=={'status':304,'body':''}
                observations['old_asset_before']=fetch('/assets/old-hash.js')
                observations['new_asset']=fetch('/assets/new-hash.js')
                observations['old_asset_after']=fetch('/assets/old-hash.js')
                assert observations['old_asset_before']==observations['old_asset_after']=='old asset' and observations['new_asset']=='new asset'
                browser_version=browser.version;context.close()
            finally:browser.close()
    finally:
        server.shutdown();server.server_close();thread.join(timeout=5)
    assert not thread.is_alive()
    by_path={path:[r for r in requests if r['path']==path] for path in payloads}
    (E/'browser-cache-header-observations.json').write_text(json.dumps(dict(status='observed-before-assertions',observations=observations,origin_requests=requests),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(observed_no_cache=by_path['/no-cache'],data_requests=len(requests))),flush=True)
    assert len(by_path['/private'])==1
    assert len(by_path['/no-store'])==2 and all(r['if_none_match'] is None for r in by_path['/no-store'])
    automatic=by_path['/no-cache'][:-1]
    assert len(automatic)>=3 and automatic[0]['status']==200
    assert all(r['status'] in [200,304] for r in automatic)
    assert by_path['/no-cache'][-1]['status']==304 and by_path['/no-cache'][-1]['if_none_match']=='"validate-2"'
    assert len(by_path['/assets/old-hash.js'])==len(by_path['/assets/new-hash.js'])==1
    result=dict(passed=True,browser=browser_version,scope='Actual Chromium private HTTP cache with real local origin;not a CDN/shared-cache test',
        source_sha256=hashes,observations=observations,origin_requests=requests,browser_fetch_calls=11,origin_data_requests=len(requests),
        automatic_no_cache_304_observed=any(r['status']==304 for r in automatic),explicit_conditional_get_verified=True,
        api_route_interception=False,cache_disabled=False,server_thread_closed=True,
        vendor_cdn_verified=False,authentication_security_verified=False,external_api_calls=0,project_database_writes=0,
        source_edits=0,ids_changed=0,seeded=False,deployed=False,full_track_complete=False)
    (E/'browser-cache-header-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['observations','origin_requests','source_sha256']}))

if __name__=='__main__':main()
