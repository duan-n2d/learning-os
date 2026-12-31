"""Five unapplied agent proposals; real MCP stdio, threads, JSON and SQLite."""
import asyncio
from contextlib import closing
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import threading

import yaml
from mcp import Client, StdioServerParameters
from mcp.shared.exceptions import MCPError
from check_teaching_review_chain import verify

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/question-cross-bank-drafts-04'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def qid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def encode_rows(rows):return json.dumps({'rows':rows},ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')


def bounded_prefix(rows,budget):
    if type(budget) is not int or budget<0:raise ValueError('invalid_budget')
    feasible=[(n,encode_rows(rows[:n])) for n in range(len(rows)+1) if len(encode_rows(rows[:n]))<=budget]
    if not feasible:raise ValueError('envelope_exceeds_budget')
    count,body=feasible[-1]
    return dict(rows=rows[:count],body=body,bytes=len(body),truncated=count<len(rows))


async def collect_pages(fetch,max_pages=10):
    if type(max_pages) is not int or max_pages<1:raise ValueError('invalid_page_budget')
    cursor=None;seen={None};requests=[];tools=[]
    for _ in range(max_pages):
        requests.append(cursor);page=await fetch(cursor);tools.extend(page['tools'])
        cursor=page.get('next')
        if cursor is None:return dict(requests=requests,tools=tools)
        if not isinstance(cursor,str):raise ValueError('invalid_cursor_type')
        if cursor in seen:raise ValueError('cursor_cycle')
        seen.add(cursor)
    raise ValueError('page_budget_exhausted')


async def real_mcp_pages(oracle):
    log=OUT/'mcp-cursors.jsonl';assert not log.exists(),'Preserve server observations before rerunning'
    params=StdioServerParameters(command=sys.executable,args=['-u',str(Path(__file__).with_name('mcp_pagination_fixture_04.py'))])
    observed=[]
    async with Client(params) as client:
        async def fetch(cursor):
            page=await client.list_tools(cursor=cursor,cache_mode='refresh')
            raw=page.model_dump(by_alias=True)
            observed.append(dict(cursor=cursor,meta=raw['_meta'],tools=[tool.name for tool in page.tools],next=page.next_cursor))
            return dict(tools=[tool.name for tool in page.tools],next=page.next_cursor)
        actual=await collect_pages(fetch)
        assert actual['requests']==oracle['expected_requests'] and actual['tools']==oracle['expected_tools']
        try:await client.list_tools(cursor='invalid-fixture-token',cache_mode='refresh')
        except MCPError as error:
            invalid_code=error.error.code;assert invalid_code==-32602
        else:raise AssertionError('invalid cursor accepted')
        protocol=client.protocol_version
    server_observed=[json.loads(line) for line in log.read_text(encoding='utf-8').splitlines()]
    assert [row['cursor'] for row in server_observed]==oracle['expected_requests']+['invalid-fixture-token']
    assert [row['ordinal'] for row in server_observed]==[1,2,3,4]
    return dict(**actual,observed=observed,server_observed=server_observed,server_observation_sha256=sha(log),invalid_cursor_code=invalid_code,protocol=protocol,
                transport='stdio',SDK_client_and_server_contexts_exited=True)


async def scheduling_probe(offload):
    markers=[];lock=threading.Lock();started=threading.Event();release=threading.Event()
    def mark(value):
        with lock:markers.append(value)
    def heartbeat():mark('heartbeat');release.set()
    def watchdog():
        assert started.wait(5),'tool never started'
        # Safety release in the direct/blocking case. Its duration is not a latency assertion.
        release.wait(0.25);release.set()
    def sync_tool():
        mark('tool_start');started.set()
        if not release.wait(5):raise AssertionError('watchdog did not release tool')
        mark('tool_end');return 'fixture_result'
    thread=threading.Thread(target=watchdog,name='fixture-watchdog');thread.start()
    try:
        asyncio.get_running_loop().call_soon(heartbeat)
        result=await asyncio.to_thread(sync_tool) if offload else sync_tool()
        await asyncio.sleep(0)
        assert result=='fixture_result'
    finally:
        release.set();thread.join(timeout=5)
        assert not thread.is_alive()
    return markers


def canonical_payload(payload):
    if not isinstance(payload,dict) or set(payload)!={'sku','qty'}:raise ValueError('invalid_payload_fields')
    if not isinstance(payload['sku'],str) or type(payload['qty']) is not int or payload['qty']<1:raise ValueError('invalid_payload_types')
    return json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)


def execute_once(db,tenant,key,payload,fail_after_effect=False):
    canonical=canonical_payload(payload)
    db.execute('BEGIN IMMEDIATE')
    try:
        previous=db.execute('SELECT payload,result FROM ledger WHERE tenant=? AND key=?',(tenant,key)).fetchone()
        if previous:
            db.execute('COMMIT')
            return dict(status='replayed' if previous[0]==canonical else 'conflict',result=previous[1] if previous[0]==canonical else None)
        effect=db.execute('INSERT INTO effects(tenant,payload) VALUES(?,?)',(tenant,canonical)).lastrowid
        if fail_after_effect:raise RuntimeError('synthetic_failure_before_ledger')
        result='R'+str(effect)
        db.execute('INSERT INTO ledger VALUES(?,?,?,?)',(tenant,key,canonical,result))
        db.execute('COMMIT');return dict(status='created',result=result)
    except BaseException:
        db.execute('ROLLBACK');raise


def setup_idempotency(db):
    db.executescript('CREATE TABLE effects(id INTEGER PRIMARY KEY,tenant TEXT NOT NULL,payload TEXT NOT NULL);'
                     'CREATE TABLE ledger(tenant TEXT NOT NULL,key TEXT NOT NULL,payload TEXT NOT NULL,result TEXT NOT NULL,PRIMARY KEY(tenant,key));')


def fence_write(db,token,value):
    db.execute('BEGIN IMMEDIATE')
    try:
        count=db.execute('UPDATE task SET value=?,last_fence=? WHERE id=1 AND ?=(SELECT epoch FROM lease WHERE id=1)',(value,token,token)).rowcount
        db.execute('COMMIT');return count==1
    except BaseException:db.execute('ROLLBACK');raise


def main():
    OUT.mkdir(exist_ok=True);assert not (OUT/'native.json').exists(),'Preserve old receipt before rerun'
    source=verify()['current_source_sha256'];doc=read(ROOT/'question-cross-bank-drafts-04.json')
    ledger=read(ROOT/'practice/runtime-evidence/question-semantic-review/ledger-01.json')
    originals={(q['bank'],q['number']):q for q in ledger['questions']}
    banks={p.stem:yaml.safe_load(p.read_text(encoding='utf-8-sig')) for p in (ROOT/'questions').glob('*.yaml')}
    for bank,bank_doc in banks.items():
        for number,q in enumerate(bank_doc['questions'],1):assert q==originals[bank,number]['question']
    live={row['id'] for row in ledger['questions']};assert len(live)==350
    previous_files=[f'question-replacement-drafts-{i:02}.json' for i in range(1,5)]+[f'question-cross-bank-drafts-{i:02}.json' for i in range(1,4)]
    previous_sha={name:sha(ROOT/name) for name in previous_files};previous_ids=set();previous_targets=set()
    for name in previous_files:
        for draft in read(ROOT/name)['drafts']:
            bank=banks[draft['bank']];previous_ids.add(qid(bank['domain'],draft['question']['stem']))
            previous_targets.add(qid(bank['domain'],bank['questions'][draft['number']-1]['stem']))
    assert len(previous_ids)==len(previous_targets)==47
    pending=read(ROOT/'question-cross-bank-draft-progress-06.json')
    allowed={(row['bank'],row['number']):row for row in pending['targets'] if not row['full_draft_written']}
    observations=[];mappings=[];boundaries=[];new_ids=set()
    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))
    def rejects(name,function,reason=None):
        try:function()
        except ValueError as error:boundary(name,reason is None or str(error)==reason)
        else:raise AssertionError(name)
    async def fake_flow(pages,cap=10):
        async def fetch(cursor):return pages[cursor]
        return await collect_pages(fetch,cap)
    for draft in doc['drafts']:
        key=(draft['bank'],draft['number']);assert key in allowed
        old=originals[key]['id'];q=draft['question'];oracle=draft['oracle'];kind=oracle['kind']
        new=qid(banks[draft['bank']]['domain'],q['stem'])
        assert old not in previous_targets and new not in live|previous_ids|new_ids;new_ids.add(new)
        assert len(q['options'])==len(set(q['options']))==4
        if kind=='utf8_json_prefix_budget':
            lengths=[len(encode_rows(oracle['rows'][:n])) for n in range(3)];assert lengths==oracle['expected_byte_lengths']
            result=bounded_prefix(oracle['rows'],oracle['budget'])
            assert result['rows']==oracle['expected_prefix'] and result['bytes']==oracle['expected_body_bytes']
            boundary('character_length_is_not_utf8_bytes',len(encode_rows(oracle['rows']).decode('utf-8'))==18 and lengths[-1]==19)
            try:json.loads(encode_rows(oracle['rows'])[:18])
            except json.JSONDecodeError:boundary('raw_byte_slice_breaks_JSON',True)
            else:raise AssertionError('slice unexpectedly valid')
            boundary('exact_byte_budget_accepts_both',bounded_prefix(oracle['rows'],19)['rows']==oracle['rows'])
            boundary('empty_prefix_still_valid_JSON',json.loads(bounded_prefix(oracle['rows'],11)['body'])=={'rows':[]})
            rejects('budget_below_empty_envelope',lambda:bounded_prefix(oracle['rows'],10),'envelope_exceeds_budget')
            rejects('negative_budget',lambda:bounded_prefix([], -1),'invalid_budget')
            rejects('bool_budget',lambda:bounded_prefix([],True),'invalid_budget')
            for index,text in enumerate(['漢','😀','quote"','a\nb','e\u0301']):
                encoded=encode_rows([text]);boundary('serialized_special_text_'+str(index),json.loads(bounded_prefix([text],len(encoded))['body'])=={'rows':[text]})
            result={**result,'body':result['body'].decode('utf-8'),'prefix_byte_lengths':lengths};assert q['answer']==2
        elif kind=='mcp_opaque_cursor_empty_page':
            result=asyncio.run(asyncio.wait_for(real_mcp_pages(oracle),timeout=30))
            boundary('actual_empty_middle_page_did_not_stop',result['observed'][1]['tools']==[] and result['tools']==['a','b'])
            boundary('actual_invalid_cursor_is_invalid_params',result['invalid_cursor_code']==-32602)
            boundary('one_page_without_cursor',asyncio.run(fake_flow({None:{'tools':['a']}}))==dict(requests=[None],tools=['a']))
            boundary('empty_string_cursor_is_opaque_token',asyncio.run(fake_flow({None:{'tools':[],'next':''},'':{'tools':['b']}}))==dict(requests=[None,''],tools=['b']))
            rejects('cursor_repeat_detected',lambda:asyncio.run(fake_flow({None:{'tools':[],'next':'c'},'c':{'tools':[],'next':'c'}})),'cursor_cycle')
            rejects('page_budget_exhausted',lambda:asyncio.run(fake_flow({None:{'tools':[],'next':'c'}},cap=1)),'page_budget_exhausted')
            rejects('invalid_page_budget',lambda:asyncio.run(fake_flow({},cap=0)),'invalid_page_budget')
            rejects('cursor_must_be_string',lambda:asyncio.run(fake_flow({None:{'tools':[],'next':1}})),'invalid_cursor_type')
            assert q['answer']==1
        elif kind=='event_loop_blocking_vs_thread':
            direct=asyncio.run(scheduling_probe(False));offload=asyncio.run(scheduling_probe(True))
            assert direct==oracle['expected_direct']
            assert offload.index('heartbeat')<offload.index('tool_end')
            boundary('direct_callback_after_tool_return',direct.index('heartbeat')>direct.index('tool_end'))
            boundary('offload_callback_before_tool_return',offload.index('heartbeat')<offload.index('tool_end'))
            for index in range(3):
                d=asyncio.run(scheduling_probe(False));t=asyncio.run(scheduling_probe(True))
                boundary('repeated_scheduling_boundary_'+str(index),d==direct and t.index('heartbeat')<t.index('tool_end'))
            result=dict(direct=direct,offload=offload,watchdog_threads_joined=True,timing_benchmark=False,worker_cancellation_not_tested=True)
            assert q['answer']==3
        elif kind=='idempotency_payload_conflict':
            with closing(sqlite3.connect(':memory:',isolation_level=None)) as db:
                setup_idempotency(db);tenant=oracle['tenant'];idkey=oracle['key']
                first=execute_once(db,tenant,idkey,oracle['first']);retry=execute_once(db,tenant,idkey,dict(reversed(list(oracle['first'].items()))))
                changed=execute_once(db,tenant,idkey,oracle['changed'])
                count=db.execute('SELECT COUNT(*) FROM effects WHERE tenant=?',(tenant,)).fetchone()[0]
                assert first['status']==oracle['expected_first'] and retry['status']==oracle['expected_retry'] and changed['status']==oracle['expected_changed']
                assert first['result']==retry['result']=='R1' and changed['result'] is None and count==oracle['expected_effects_same_tenant']
                boundary('object_key_order_not_new_payload',canonical_payload(oracle['first'])==canonical_payload(dict(reversed(list(oracle['first'].items())))))
                boundary('changed_qty_not_replayed_as_success',changed['result'] is None and changed['status']=='conflict')
                other=execute_once(db,'Y',idkey,oracle['first']);boundary('tenant_scoped_key',other['status']=='created' and other['result']=='R2')
                try:execute_once(db,tenant,'rollback',oracle['first'],fail_after_effect=True)
                except RuntimeError as error:assert str(error)=='synthetic_failure_before_ledger'
                else:raise AssertionError('failure injection did not run')
                boundary('transaction_rolls_back_effect_without_ledger',db.execute('SELECT COUNT(*) FROM effects').fetchone()[0]==2 and db.execute("SELECT COUNT(*) FROM ledger WHERE key='rollback'").fetchone()[0]==0)
                result=dict(first=first,reordered_payload_retry=retry,changed_payload=changed,effects_same_tenant=count,other_tenant=other)
            rejects('payload_bool_not_integer_qty',lambda:canonical_payload(dict(sku='A',qty=True)))
            rejects('payload_extra_field_rejected',lambda:canonical_payload(dict(sku='A',qty=1,extra=2)))
            rejects('payload_zero_qty_rejected',lambda:canonical_payload(dict(sku='A',qty=0)))
            assert q['answer']==0
        elif kind=='authoritative_lease_fencing':
            with tempfile.TemporaryDirectory(prefix='agent-fence-',dir=OUT.resolve()) as folder:
                folder=Path(folder).resolve();assert folder.parent==OUT.resolve() and folder.name.startswith('agent-fence-')
                with closing(sqlite3.connect(folder/'fixture.sqlite',isolation_level=None)) as old_conn,closing(sqlite3.connect(folder/'fixture.sqlite',isolation_level=None)) as owner_conn:
                    old_conn.executescript('CREATE TABLE lease(id INTEGER PRIMARY KEY,epoch INTEGER NOT NULL);CREATE TABLE task(id INTEGER PRIMARY KEY,value TEXT,last_fence INTEGER);INSERT INTO lease VALUES(1,7);INSERT INTO task VALUES(1,\'initial\',7);')
                    owner_conn.execute('BEGIN IMMEDIATE');owner_conn.execute('UPDATE lease SET epoch=8 WHERE id=1');owner_conn.execute('COMMIT')
                    last=old_conn.execute('SELECT last_fence FROM task WHERE id=1').fetchone()[0]
                    authoritative=old_conn.execute('SELECT epoch FROM lease WHERE id=1').fetchone()[0]
                    row_only=oracle['initial_token']>=last;assert row_only==oracle['row_only_guard_would_accept_stale']
                    stale=fence_write(old_conn,oracle['initial_token'],'stale-W1')
                    assert stale==oracle['expected_stale_accepted']==False
                    boundary('new_owner_need_not_write_before_stale_rejected',last==7 and authoritative==8 and old_conn.execute('SELECT value FROM task WHERE id=1').fetchone()[0]=='initial')
                    current=fence_write(owner_conn,oracle['new_token'],'current-W2');assert current==oracle['expected_current_accepted']==True
                    boundary('arbitrary_future_epoch_not_authority',not fence_write(old_conn,9,'forged-future'))
                    boundary('old_epoch_still_rejected_after_new_write',not fence_write(old_conn,7,'stale-again'))
                    boundary('current_owner_value_preserved',old_conn.execute('SELECT value,last_fence FROM task WHERE id=1').fetchone()==('current-W2',8))
                    result=dict(last_written_before=last,authoritative_epoch=authoritative,row_only_guard_accepts_stale=row_only,stale_accepted=stale,current_accepted=current,
                                two_connections_interleaved_commits=True,real_distributed_lease_or_clock_tested=False)
            boundary('private_SQLite_fixture_cleaned',not folder.exists());assert q['answer']==2
        else:raise AssertionError(kind)
        observations.append(dict(bank=draft['bank'],number=draft['number'],kind=kind,result=result,passed=True))
        mappings.append(dict(bank=draft['bank'],number=draft['number'],old_id=old,proposed_new_id=new,
                             old_difficulty=originals[key]['question']['difficulty'],proposed_difficulty=q['difficulty'],applied=False))
    assert len(observations)==len(new_ids)==5
    assert all(sha(ROOT/name)==digest for name,digest in source.items())
    assert all(sha(ROOT/name)==digest for name,digest in previous_sha.items())
    result=dict(passed=True,drafts_checked=5,mappings=mappings,oracles=observations,boundary_cases=boundaries,
                python=sys.version,sqlite_version=sqlite3.sqlite_version,mcp_SDK=version('mcp'),
                source_sha256=source,previous_draft_sha256=previous_sha,draft_sha256=sha(ROOT/'question-cross-bank-drafts-04.json'),
                helper_sha256=sha(Path(__file__)),mcp_server_fixture_sha256=sha(Path(__file__).with_name('mcp_pagination_fixture_04.py')),
                current_questions_compared=350,previous_proposed_IDs_compared=47,live_question_ID_changes=0,
                actual_MCP_stdio_pagination_tested=True,actual_event_loop_and_threads_tested=True,actual_SQLite_executed=True,
                full_protocol_conformance_or_distributed_exactly_once_tested=False,prerequisite_teaching_complete=False,
                all_pair_semantic_review_complete=False,production_or_app_database_writes=0,real_ai_requests=0,
                approval_received=False,applied=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,drafts=5,boundary_cases=len(boundaries),MCP=version('mcp'),live_ID_changes=0)))


if __name__=='__main__':main()
