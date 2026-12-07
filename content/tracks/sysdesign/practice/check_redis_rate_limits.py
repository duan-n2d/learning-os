"""Run real isolated Redis over a private Unix socket plus loopback HTTP requests in WSL."""
from pathlib import Path
from tempfile import TemporaryDirectory,gettempdir
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from urllib.request import urlopen
from urllib.error import HTTPError
import hashlib,json,os,subprocess,time

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
CACHE=Path('/home/duan/.cache/learning-os-runtime/redis-review/files')
COUNTER="""local n=redis.call('INCR',KEYS[1]);if n==1 then redis.call('PEXPIRE',KEYS[1],ARGV[1]) end;return {n,redis.call('PTTL',KEYS[1])}"""
GUARD="""local n=tonumber(redis.call('GET',KEYS[1]) or '0');if n<1 then return 0 end;redis.call('DECR',KEYS[1]);return 1"""
SLIDING="""local now=tonumber(ARGV[1]);redis.call('ZREMRANGEBYSCORE',KEYS[1],'-inf',now-60000);if redis.call('ZCARD',KEYS[1])>=tonumber(ARGV[2]) then return 0 end;redis.call('ZADD',KEYS[1],now,ARGV[3]);return 1"""
BUCKET="""local now=tonumber(ARGV[1]);local cap=3;local rate=2;local last=tonumber(redis.call('HGET',KEYS[1],'last') or now);now=math.max(now,last);local tokens=tonumber(redis.call('HGET',KEYS[1],'tokens') or cap);tokens=math.min(cap,tokens+(now-last)*rate/1000);local allowed=0;if tokens>=1 then tokens=tokens-1;allowed=1 end;redis.call('HSET',KEYS[1],'last',now,'tokens',tokens);return allowed"""

def main():
    names=['learn/rate-limiting.yaml','questions/reliability.yaml','decks/sd-comm-reliability.yaml']
    hashes={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in names}
    initial=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    old={p['path']:p['sha256'] for p in initial['source_files']}
    allowed={p['path']:p['after_sha256'] for p in json.loads((E/'diagram-geometry-amendments.json').read_text(encoding='utf-8'))['rows']}
    assert all(sha==allowed.get(p,old[p]) for p,sha in hashes.items())
    env=os.environ.copy();env['LD_LIBRARY_PATH']=str(CACHE/'usr/lib/x86_64-linux-gnu')
    binary=CACHE/'usr/bin/redis-server';cli=CACHE/'usr/bin/redis-cli'
    assert binary.is_file() and cli.is_file()
    banner=subprocess.check_output([str(binary),'--version'],env=env,text=True).strip()
    owned=TemporaryDirectory(prefix='learning-os-sysdesign-redis-');root=Path(owned.name).resolve()
    def check_owned():assert root.is_relative_to(Path(gettempdir()).resolve()) and root.name.startswith('learning-os-sysdesign-redis-')
    check_owned();sock=root/'redis.sock';process=None;server=None;thread=None
    with (root/'redis.log').open('w') as log:
        try:
            process=subprocess.Popen([str(binary),'--port','0','--unixsocket',str(sock),'--unixsocketperm','700',
                '--save','','--appendonly','no','--daemonize','no','--dir',str(root)],env=env,stdout=log,stderr=subprocess.STDOUT)
            def command(*args):
                result=subprocess.run([str(cli),'-s',str(sock),'--json',*[str(a) for a in args]],env=env,
                    capture_output=True,text=True,timeout=5,check=True)
                return json.loads(result.stdout)
            ready=False
            for _ in range(60):
                assert process.poll() is None
                if sock.exists():
                    try:ready=command('PING')=='PONG'
                    except (subprocess.SubprocessError,json.JSONDecodeError):pass
                    if ready:break
                time.sleep(0.05)
            assert ready
            # Interrupting the client between these two intended commands leaves no TTL.
            assert command('INCR','review:leaked')==1
            assert command('PTTL','review:leaked')==-1
            safe=command('EVAL',COUNTER,1,'review:atomic-expiry',60000)
            assert safe[0]==1 and 0<safe[1]<=60000
            command('SET','review:remaining',1)
            a=command('GET','review:remaining');b=command('GET','review:remaining')
            assert int(a)==int(b)==1
            command('SET','review:remaining',0);command('SET','review:remaining',0)
            command('SET','review:guarded',1)
            guarded=[command('EVAL',GUARD,1,'review:guarded') for _ in range(2)]
            assert guarded==[1,0]
            fixed=[];sliding=[]
            for i,now in enumerate([59900,59900,60100,60100]):
                n=command('INCR','review:fixed:'+str(now//60000));fixed.append(int(n<=2))
                sliding.append(command('EVAL',SLIDING,1,'review:sliding',now,2,str(i)))
            assert fixed==[1,1,1,1] and sliding==[1,1,0,0]
            bucket=[command('EVAL',BUCKET,1,'review:bucket',now) for now in [0,0,0,0,500,500]]
            assert bucket==[1,1,1,0,1,0]
            class LimitHandler(BaseHTTPRequestHandler):
                def log_message(self,*args):pass
                def do_GET(self):
                    assert self.path=='/limited'
                    n,ttl=command('EVAL',COUNTER,1,'review:http',60000)
                    status=200 if n<=3 else 429
                    body=json.dumps({'allowed':status==200}).encode()
                    self.send_response(status);self.send_header('Content-Type','application/json')
                    if status==429:self.send_header('Retry-After',str(max(1,(ttl+999)//1000)))
                    self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
            server=ThreadingHTTPServer(('127.0.0.1',0),LimitHandler)
            thread=Thread(target=server.serve_forever,daemon=True);thread.start()
            def request(_):
                try:
                    with urlopen(f'http://127.0.0.1:{server.server_port}/limited',timeout=10) as response:
                        assert json.loads(response.read())['allowed'];return 200
                except HTTPError as exc:
                    assert exc.code==429 and int(exc.headers['Retry-After'])>=1
                    assert json.loads(exc.read())['allowed'] is False;return 429
            with ThreadPoolExecutor(max_workers=8) as pool:statuses=list(pool.map(request,range(20)))
            assert statuses.count(200)==3 and statuses.count(429)==17
            result=dict(passed=True,scope='Isolated Redis Unix socket and real loopback HTTP;not production topology,load benchmark or failover test',
                redis_banner=banner,source_sha256=hashes,redis_tcp_port_disabled=True,persistence_disabled_for_fixture=True,
                incr_expire_gap=dict(increment=1,pttl=-1,key_without_expiry_observed=True),
                atomic_incr_expire=dict(first_count=safe[0],positive_pttl_observed=True),
                split_get_set=dict(two_clients_observed_one_remaining=True,naive_admissions=2,quota=1),
                atomic_guard=dict(admissions=guarded),fixed_vs_sliding=dict(logical_timestamps_ms=[59900,59900,60100,60100],
                    fixed_admissions=fixed,sliding_log_admissions=sliding,wall_clock_boundary_measured=False),
                token_bucket=dict(capacity=3,refill_per_second=2,logical_timestamps_ms=[0,0,0,0,500,500],admissions=bucket),
                concurrent_http=dict(requests=20,allowed=3,rejected_429=17,retry_after_present=True,redis_counter=command('GET','review:http')),
                redis_failover_tested=False,fail_open_policy_tested=False,multi_region_limit_tested=False,
                fixture_redis_writes=True,project_database_writes=0,external_network_calls=0,
                source_edits=0,ids_changed=0,seeded=False,deployed=False,full_track_complete=False)
        finally:
            if server is not None:server.shutdown();server.server_close()
            if thread is not None:thread.join(5);assert not thread.is_alive()
            if process is not None and process.poll() is None:
                process.terminate()
                try:process.wait(10)
                except subprocess.TimeoutExpired:process.kill();process.wait(5)
    assert process is not None and process.poll() is not None
    check_owned();owned.cleanup();assert not root.exists()
    result.update(redis_process_stopped=True,http_server_stopped=True,owned_fixture_cleaned=True)
    (E/'redis-rate-limit-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k in ['passed','redis_banner','incr_expire_gap','atomic_guard','fixed_vs_sliding','token_bucket','concurrent_http','redis_process_stopped']}))

if __name__=='__main__':main()
