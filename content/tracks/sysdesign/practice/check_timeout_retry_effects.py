"""Real loopback timeout/side-effect and nested retries;teaching breaker,not a production client."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread,Event,Lock
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
import hashlib,json,sqlite3,time

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    names=['learn/timeouts-retries.yaml','questions/reliability.yaml','decks/sd-comm-reliability.yaml']
    hashes={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in names}
    initial=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'));old={p['path']:p['sha256'] for p in initial['source_files']}
    assert all(sha==old[p] for p,sha in hashes.items())
    db=sqlite3.connect(':memory:',check_same_thread=False);db.execute('CREATE TABLE effects(value INTEGER)');db.execute('INSERT INTO effects VALUES(0)');db.commit()
    started=Event();release=Event();committed=Event();client_done=Event();lock=Lock()
    counts={'3':0,'2':0,'1':0,'leaf':0};leaf_status={'value':503};timeout_result={};base=None
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def reply(self,status):
            body=b'{}'
            try:
                self.send_response(status);self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
            except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError) as exc:
                if self.path!='/slow-effect':raise
                timeout_result['response_after_client_disconnect']=type(exc).__name__
        def do_GET(self):
            if self.path=='/slow-effect':
                started.set();assert release.wait(5)
                with lock:db.execute('UPDATE effects SET value=value+1');db.commit()
                committed.set();return self.reply(200)
            if self.path=='/leaf':
                with lock:counts['leaf']+=1
                return self.reply(leaf_status['value'])
            assert self.path in ['/layer/1','/layer/2','/layer/3']
            layer=int(self.path.rsplit('/',1)[1])
            with lock:counts[str(layer)]+=1
            target='/leaf' if layer==1 else '/layer/'+str(layer-1)
            for _ in range(3):
                try:
                    with urlopen(base+target,timeout=5) as response:
                        if response.status==200:return self.reply(200)
                except HTTPError as exc:assert exc.code==503
            self.reply(503)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler);base=f'http://127.0.0.1:{server.server_port}'
    server_thread=Thread(target=server.serve_forever,daemon=True);server_thread.start()
    def caller():
        begin=time.monotonic()
        try:
            with urlopen(base+'/slow-effect',timeout=.05):timeout_result['unexpected_success']=True
        except (TimeoutError,URLError) as exc:
            reason=exc.reason if isinstance(exc,URLError) else exc
            assert isinstance(reason,TimeoutError),repr(exc)
            timeout_result.update(timed_out=True,error=type(reason).__name__)
        finally:timeout_result['elapsed_seconds']=time.monotonic()-begin;client_done.set()
    caller_thread=Thread(target=caller)
    try:
        caller_thread.start();assert started.wait(3) and client_done.wait(3)
        assert timeout_result.get('timed_out') and not committed.is_set()
        release.set();assert committed.wait(3)
        with lock:effect_after_timeout=db.execute('SELECT value FROM effects').fetchone()[0]
        assert effect_after_timeout==1
        try:urlopen(base+'/layer/3',timeout=10)
        except HTTPError as exc:assert exc.code==503
        else:raise AssertionError('expected nested failure')
        nested=counts.copy();assert nested=={'3':1,'2':3,'1':9,'leaf':27}
        breaker={'state':'closed','failures':0,'until':0};transitions=[]
        def breaker_call(now):
            if breaker['state']=='open':
                if now<breaker['until']:return 'blocked'
                breaker['state']='half-open';transitions.append('half-open')
            try:
                with urlopen(base+'/leaf',timeout=3) as response:assert response.status==200
            except HTTPError:
                breaker['failures']+=1
                if breaker['state']=='half-open' or breaker['failures']>=2:
                    breaker['state']='open';breaker['until']=now+1;transitions.append('open')
                return 'failed'
            breaker.update(state='closed',failures=0);transitions.append('closed');return 'success'
        outcomes=[breaker_call(0),breaker_call(0)]
        before=counts['leaf'];outcomes.append(breaker_call(.5));assert counts['leaf']==before
        leaf_status['value']=200;outcomes.append(breaker_call(2))
        assert outcomes==['failed','failed','blocked','success'] and breaker['state']=='closed'
        assert transitions==['open','half-open','closed']
        result=dict(passed=True,scope='Actual HTTP/SQLite effects and retries;breaker uses explicit logical-clock teaching policy,not library/failover validation',
            source_sha256=hashes,timeout=dict(**timeout_result,effect_committed_after_client_timeout=effect_after_timeout,
                server_work_cancelled_by_client_timeout=False,total_deadline_or_cancellation_propagation_tested=False),
            nested_retries=dict(retry_wrappers=3,attempts_per_wrapper_including_first=3,counts=nested,
                downstream_operation_calls=27,example_counts_boundaries_not_just_named_services=True),
            breaker=dict(outcomes=outcomes,transitions=transitions,open_call_did_not_hit_backend=True,
                backend_calls=counts['leaf']-nested['leaf'],fallback_cache_implemented=False,production_breaker_library_tested=False),
            fixture_database_writes=True,project_database_writes=0,external_network_calls=0,
            source_edits=0,ids_changed=0,full_track_complete=False,seeded=False,deployed=False)
    finally:
        release.set();caller_thread.join(5);server.shutdown();server.server_close();server_thread.join(5);db.close()
    assert not caller_thread.is_alive() and not server_thread.is_alive()
    result['http_server_stopped']=True;result['fixture_sqlite_closed']=True
    (E/'timeout-retry-effect-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,client_timeout_observed=True,effect_after_timeout=effect_after_timeout,
        nested_request_counts=nested,breaker_outcomes=outcomes,breaker_backend_calls=result['breaker']['backend_calls'])))

if __name__=='__main__':main()
