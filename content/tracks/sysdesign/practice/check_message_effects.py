"""Exercise real SQLite/HTTP fault boundaries;no broker or project database is used."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread,Lock,Event
from urllib.request import Request,urlopen
import hashlib,json,sqlite3

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def database():
    db=sqlite3.connect(':memory:')
    db.executescript('CREATE TABLE balance(id INTEGER PRIMARY KEY,cents INTEGER);INSERT INTO balance VALUES(1,0);'
                    'CREATE TABLE processed(event_id TEXT PRIMARY KEY,digest TEXT);')
    return db

def main():
    names=['learn/queues.yaml','learn/pubsub-events.yaml','learn/batch-stream.yaml',
           'questions/communication.yaml','decks/sd-comm-reliability.yaml']
    hashes={name:hashlib.sha256((R/name).read_bytes()).hexdigest() for name in names}
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    old={row['path']:row['sha256'] for row in baseline['source_files']}
    assert all(sha==old[name] for name,sha in hashes.items())
    mark_first=database();effect_first=database();atomic=database();external=database()
    calls=[];lock=Lock()
    class Sink(BaseHTTPRequestHandler):
        def do_POST(self):
            assert self.path=='/notify'
            size=int(self.headers.get('Content-Length','0'));assert 0<size<1024
            payload=json.loads(self.rfile.read(size))
            with lock:calls.append(payload)
            body=b'{"ok":true}'
            self.send_response(200);self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
        def log_message(self,*args):pass
    server=ThreadingHTTPServer(('127.0.0.1',0),Sink)
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    endpoint=f'http://127.0.0.1:{server.server_port}/notify'
    def notify(event):
        request=Request(endpoint,data=json.dumps(event).encode(),headers={'Content-Type':'application/json'},method='POST')
        with urlopen(request,timeout=5) as response:assert response.status==200
    class InjectedFailure(Exception):pass
    def digest(amount):return hashlib.sha256(str(amount).encode()).hexdigest()
    def local_apply(event_id,amount,fail_before_commit=False):
        atomic.execute('BEGIN')
        try:
            previous=atomic.execute('SELECT digest FROM processed WHERE event_id=?',(event_id,)).fetchone()
            if previous:
                if previous[0]!=digest(amount):raise ValueError('same ID with different payload')
                atomic.rollback();return 'duplicate'
            atomic.execute('INSERT INTO processed VALUES(?,?)',(event_id,digest(amount)))
            atomic.execute('UPDATE balance SET cents=cents+? WHERE id=1',(amount,))
            if fail_before_commit:raise InjectedFailure('after marker and effect,before commit')
            atomic.commit();return 'applied'
        except BaseException:atomic.rollback();raise
    try:
        # Injected process boundary: marker commits, business effect never runs.
        mark_first.execute('INSERT INTO processed VALUES(?,?)',('M1',digest(100)));mark_first.commit()
        retry_skipped=mark_first.execute('SELECT 1 FROM processed WHERE event_id=?',('M1',)).fetchone() is not None
        assert retry_skipped and mark_first.execute('SELECT cents FROM balance').fetchone()[0]==0
        # Effect commits, marker is absent at the injected failure boundary.
        effect_first.execute('UPDATE balance SET cents=cents+100');effect_first.commit()
        assert not effect_first.execute('SELECT 1 FROM processed').fetchone()
        effect_first.execute('UPDATE balance SET cents=cents+100')
        effect_first.execute('INSERT INTO processed VALUES(?,?)',('M2',digest(100)));effect_first.commit()
        assert effect_first.execute('SELECT cents FROM balance').fetchone()[0]==200
        try:local_apply('M3',100,fail_before_commit=True)
        except InjectedFailure:pass
        assert atomic.execute('SELECT count(*) FROM processed').fetchone()[0]==0
        assert atomic.execute('SELECT cents FROM balance').fetchone()[0]==0
        assert local_apply('M3',100)=='applied'
        # ACK loss is represented by another invocation after a successful DB commit.
        assert local_apply('M3',100)=='duplicate'
        assert atomic.execute('SELECT cents FROM balance').fetchone()[0]==100
        mismatch_rejected=False
        try:local_apply('M3',101)
        except ValueError:mismatch_rejected=True
        assert mismatch_rejected
        external.execute('BEGIN')
        external.execute('INSERT INTO processed VALUES(?,?)',('HTTP1',digest(100)))
        notify({'event_id':'HTTP1','amount':100})
        external.rollback()  # A database rollback cannot undo a completed HTTP side effect.
        assert external.execute('SELECT count(*) FROM processed').fetchone()[0]==0
        external.execute('BEGIN');external.execute('INSERT INTO processed VALUES(?,?)',('HTTP1',digest(100)))
        notify({'event_id':'HTTP1','amount':100});external.commit()
        assert len(calls)==2 and calls[0]==calls[1]
        # Outbox keeps the event intent with business data, not exactly-once HTTP delivery.
        external.executescript('CREATE TABLE orders(id INTEGER PRIMARY KEY,status TEXT);'
                              'CREATE TABLE outbox(event_id TEXT PRIMARY KEY,sent INTEGER NOT NULL);')
        with external:
            external.execute("INSERT INTO orders VALUES(1,'paid')")
            external.execute("INSERT INTO outbox VALUES('OUT1',0)")
        notify({'event_id':'OUT1'})  # Publisher fails before persisting sent=1.
        assert external.execute("SELECT sent FROM outbox WHERE event_id='OUT1'").fetchone()[0]==0
        notify({'event_id':'OUT1'})
        with external:external.execute("UPDATE outbox SET sent=1 WHERE event_id='OUT1'")
        assert len(calls)==4 and calls[2]==calls[3]
        # A log can be read in order while asynchronous side effects complete out of order.
        first_started=Event();second_completed=Event()
        def first_task():
            first_started.set();assert second_completed.wait(5)
            notify({'event_id':'ORDER1','sequence':1})
        def second_task():
            assert first_started.wait(5)
            notify({'event_id':'ORDER1','sequence':2});second_completed.set()
        first_worker=Thread(target=first_task);second_worker=Thread(target=second_task)
        first_worker.start();second_worker.start();first_worker.join(6);second_worker.join(6)
        assert not first_worker.is_alive() and not second_worker.is_alive()
        assert [row['sequence'] for row in calls[4:]]==[2,1]
        result=dict(passed=True,scope='SQLite commits/rollbacks and real loopback HTTP with explicit fault schedules;not actual broker ACKs or OS crashes',
            source_sha256=hashes,sqlite_version=sqlite3.sqlite_version,
            separate_marker_first=dict(marker_present=True,effect_cents=0,retry_skipped=True),
            separate_effect_first=dict(effect_cents=200,expected_single_effect_cents=100),
            atomic_local=dict(before_commit_failure_rolled_back_marker_and_effect=True,delivery_invocations=3,successful_applies=1,
                final_cents=100,processed_rows=1,payload_conflict_rejected=mismatch_rejected,ack_loss_represented_by_redelivery=True,
                concurrent_consumers_tested=False),
            external_http=dict(database_rollback_kept_external_effect=True,notification_calls_for_same_event=2),
            outbox=dict(order_and_event_intent_committed_together=True,unsent_intent_survived_publisher_failure=True,
                publisher_attempts=2,http_notifications=2,consumer_sink_idempotency_supported=False),
            ordered_read_concurrent_effects=dict(input_order=[1,2],http_effect_order=[2,1],
                kafka_runtime_tested=False,ordering_controlled_by_thread_events=True),
            actual_loopback_http_requests=len(calls),fixture_database_writes=True,project_database_writes=0,
            broker_runtime_tested=False,os_process_crash_tested=False,power_failure_tested=False,
            external_network_calls=0,source_edits=0,ids_changed=0,seeded=False,deployed=False,full_track_complete=False)
    finally:
        for db in [mark_first,effect_first,atomic,external]:db.close()
        server.shutdown();server.server_close();thread.join(timeout=5)
    assert not thread.is_alive()
    result['sqlite_connections_closed']=4;result['http_server_closed']=True
    (E/'message-effect-boundary-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,marker_first_lost_effect_cents=0,effect_first_duplicate_cents=200,
        atomic_local_cents=100,external_http_calls=6,outbox_duplicate_notifications=2,concurrent_effect_order=[2,1],
        project_database_writes=0,http_server_closed=True)))

if __name__=='__main__':main()
