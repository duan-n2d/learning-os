"""Real loopback HTTP witness for the health-detection window;not a vendor LB benchmark."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.request import build_opener,ProxyHandler,Request
from urllib.error import HTTPError
from threading import Thread,Lock
import hashlib,json

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
HTTP=build_opener(ProxyHandler({}))

def fetch(url):
    assert url.startswith('http://127.0.0.1:')
    request=Request(url,headers={'Connection':'close'})
    try:
        with HTTP.open(request,timeout=5) as response:return response.status,json.loads(response.read())
    except HTTPError as error:
        with error:return error.code,json.loads(error.read())

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,status,body):
        data=json.dumps(body).encode();self.send_response(status)
        self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)))
        self.send_header('Connection','close');self.end_headers();self.wfile.write(data)

class Backend(Handler):
    def do_GET(self):
        if self.path not in ['/work','/health']:return self.reply(404,{'error':'unknown route'})
        return self.reply(200 if self.server.fixture_healthy else 503,
                          {'backend':self.server.fixture_name,'healthy':self.server.fixture_healthy,'path':self.path})

class Balancer(Handler):
    def do_GET(self):
        if self.path!='/work':return self.reply(404,{'error':'unknown route'})
        with self.server.fixture_lock:
            members=list(self.server.fixture_members)
            if not members:return self.reply(503,{'error':'no healthy members'})
            target=members[self.server.fixture_cursor%len(members)];self.server.fixture_cursor+=1
        status,body=fetch(target+'/work')
        return self.reply(status,body)

def main():
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    source_path='learn/load-balancing.yaml';source=R/source_path
    amendment=json.loads((E/'scaling-technical-amendments.json').read_text(encoding='utf-8'))
    expected=next(row['after_sha256'] for row in amendment['rows'] if row['path']==source_path)
    assert hashlib.sha256(source.read_bytes()).hexdigest()==expected
    servers=[];threads=[];phases=[];probes=[];calls=0
    def start(handler):
        server=ThreadingHTTPServer(('127.0.0.1',0),handler);server.daemon_threads=True
        servers.append(server);return server
    def serve(server):
        thread=Thread(target=server.serve_forever,kwargs={'poll_interval':0.05},daemon=True)
        thread.start();threads.append(thread)
        return 'http://127.0.0.1:'+str(server.server_address[1])
    try:
        backends=[];urls=[]
        for name in ['A','B','C']:
            server=start(Backend);server.fixture_name=name;server.fixture_healthy=True
            backends.append(server);urls.append(serve(server))
        lb=start(Balancer);lb.fixture_members=list(urls);lb.fixture_cursor=0;lb.fixture_lock=Lock();entry=serve(lb)
        def requests(phase,count):
            nonlocal calls
            rows=[]
            for _ in range(count):
                status,body=fetch(entry+'/work');rows.append(dict(status=status,backend=body.get('backend')));calls+=1
            phases.append(dict(phase=phase,rows=rows));return rows
        def probe():
            nonlocal calls
            members=[];rows=[]
            for url in urls:
                status,body=fetch(url+'/health');calls+=1;rows.append(dict(backend=body['backend'],status=status))
                if status==200:members.append(url)
            with lb.fixture_lock:lb.fixture_members=members;lb.fixture_cursor=0
            probes.append(rows)
        initial=requests('healthy round robin',6)
        assert [r['backend'] for r in initial]==['A','B','C','A','B','C'] and all(r['status']==200 for r in initial)
        backends[1].fixture_healthy=False
        detection=requests('B fails before next explicit health probe',3)
        assert sum(r['status']==503 for r in detection)==1
        probe();after=requests('after B removed by health probe',6)
        assert all(r['status']==200 for r in after) and {r['backend'] for r in after}=={'A','C'}
        backends[1].fixture_healthy=True
        waiting=requests('B recovered but not yet probed',4)
        assert all(r['backend']!='B' and r['status']==200 for r in waiting)
        probe();rejoined=requests('B rejoined after successful health probe',6)
        assert all(r['status']==200 for r in rejoined) and {r['backend'] for r in rejoined}=={'A','B','C'}
    finally:
        for server in reversed(servers):server.shutdown();server.server_close()
        for thread in threads:thread.join(timeout=3)
    assert all(not thread.is_alive() for thread in threads)
    result=dict(passed=True,scope='Real HTTP over127.0.0.1;three toy backends and round-robin balancer;explicit health cycles,no automatic retry',
                source_sha256={source_path:expected},phases=phases,health_probes=probes,
                client_requests=25,health_requests=6,total_outer_http_requests=calls,proxied_backend_work_requests=25,
                error_before_detection=1,errors_after_detection=0,servers_closed=4,
                live_vendor_lb_tested=False,tls_http2_draining_and_load_tested=False,external_api_calls=0,real_database_writes=0,
                source_edits=0,ids_changed=0,seeded=False,deployed=False,full_track_complete=False)
    assert calls==31
    (E/'health-detection-http-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['phases','health_probes','source_sha256']}))

if __name__=='__main__':main()
