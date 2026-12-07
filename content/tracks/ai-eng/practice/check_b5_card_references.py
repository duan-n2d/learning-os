"""B5 references: real MCP receipts, actual child exits/SQLite, and bounded offline agent replay."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from datetime import datetime, timezone
import asyncio
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from jsonschema import Draft202012Validator
from run_offline import run_suite

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/b5-card-review'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))

def child(path,mode):
    db=sqlite3.connect(path,isolation_level=None)
    if mode=='naive':
        db.execute('UPDATE effect SET n=n+1');os._exit(19)
    db.execute('BEGIN IMMEDIATE')
    existing=db.execute("SELECT result FROM ledger WHERE op='task-A:send:v1'").fetchone()
    if existing:
        result=existing[0]
    else:
        db.execute('UPDATE effect SET n=n+1')
        result='synthetic-sent'
        db.execute("INSERT INTO ledger VALUES('task-A:send:v1',?)",(result,))
    if mode=='before-commit':os._exit(17)
    db.execute('COMMIT')
    if mode=='after-commit':os._exit(18)
    db.execute('BEGIN IMMEDIATE')
    db.execute("INSERT OR REPLACE INTO checkpoint VALUES('done',?)",(result,))
    db.execute('COMMIT');db.close()

async def correlation():
    async def task(key,delay):
        await asyncio.sleep(delay);return dict(id=key,result='result-'+key)
    arrived=[]
    for future in asyncio.as_completed([task('A',.025),task('B',.001)]):arrived.append(await future)
    assert [r['id'] for r in arrived]==['B','A']
    byid={r['id']:r['result'] for r in arrived}
    paired=[byid[key] for key in ['A','B']]
    assert paired==['result-A','result-B']
    return dict(arrival_ids=[r['id'] for r in arrived],paired_by_id=paired,
                paired_by_position_wrong=[r['result'] for r in arrived],provider_called=False)

def main():
    review=read(OUT/'review.json');observations={}
    assert all(sha(ROOT/n)==h for n,h in review['source_sha256'].items())
    assert len(review['rows'])==46
    for row in review['rows']:
        assert row['changed_fields']==[k for k in dict.fromkeys([*row['old'],*row['after']]) if row['old'].get(k)!=row['after'].get(k)]
    cards={r['front']:r['after'] for r in review['rows']}
    transport=read(OUT/'mcp-real.json');wire=read(OUT/'mcp-wire.json')
    assert transport['passed'] and wire['passed'] and wire['stopped_private_server']
    assert transport['sdk_version']=='2.3.0'
    assert {r['protocol_version'] for r in transport['results']}=={'2026-07-28'}
    checks=sum(len(r['checks']) for r in transport['results']);assert checks==26
    cases={r['label']:r for r in wire['cases']};assert len(cases)==6
    assert cases['bad-origin']['status']==403
    assert cases['unknown-tool']['response']['result']['isError'] is True
    observations['real_mcp_transports']=dict(sdk='2.3.0',protocol='2026-07-28',checks=checks,
        transports=[r['transport'] for r in transport['results']],oauth_tested=False)
    observations['real_mcp_http_wire']=dict(cases=6,invalid_origin_status=403,
        unsupported_version_response=cases['bad-version']['response'],old_get_status=cases['old-get']['status'],
        unknown_tool_is_error_result=True,normative_unknown_tool_protocol_error=True,
        full_protocol_conformance=False,private_server_stopped=True)
    replay=run_suite(stage='b5');assert replay['passed'] and len(replay['checks'])==20
    (OUT/'bound-agent-replay.json').write_text(json.dumps(replay,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    observations['actual_teaching_agent_replay']=dict(checks=20,reference_sha256=sha(ROOT/'practice/reference.py'),
        model_quality_measured=False,simulated_restart_scope='Memory discard/reload inside the reference; independent child-process test below is separate.')
    observations['real_async_correlation']=asyncio.run(correlation())

    schema={'type':'object','properties':{'recipient':{'type':'string'},'amount':{'type':'integer','minimum':1}},
        'required':['recipient','amount'],'additionalProperties':False}
    validator=Draft202012Validator(schema)
    valid_but_wrong={'recipient':'unapproved@example.test','amount':10}
    assert not list(validator.iter_errors(valid_but_wrong))
    assert valid_but_wrong['recipient']!='approved@example.test'
    assert list(validator.iter_errors({'recipient':'approved@example.test','amount':'10'}))
    observations['schema_vs_business_authorization']=dict(valid_schema_wrong_recipient=True,wrong_type_rejected=True,
        provider_strict_decoding_tested=False,validator='jsonschema Draft202012Validator, not provider supported-subset validation')
    # Independent gate observations; never interpret an instruction/annotation as permission.
    result_states=[('end_turn',False),('budget',False),('error',False),('validated-output',True)]
    assert dict(result_states)['end_turn'] is False
    read_only_hint={'readOnlyHint':True};allowed_actions={'status'}
    assert read_only_hint['readOnlyHint'] and 'delete' not in allowed_actions
    observations['stop_vs_acceptance_and_annotation']=dict(states=result_states,
        read_only_hint_does_not_authorize_delete=True,limits='Toy policy example, not provider runtime behavior.')

    with tempfile.TemporaryDirectory(prefix='ai-b5-state-') as tmp:
        folder=Path(tmp);path=folder/'crash.sqlite'
        db=sqlite3.connect(path,isolation_level=None)
        db.executescript('CREATE TABLE effect(n INTEGER); INSERT INTO effect VALUES(0); CREATE TABLE ledger(op TEXT PRIMARY KEY,result TEXT); CREATE TABLE checkpoint(status TEXT PRIMARY KEY,result TEXT);')
        def launch(mode,code):
            result=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--child',str(path),mode],
                capture_output=True,timeout=30,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
            assert result.returncode==code,(mode,result.returncode,result.stderr.decode(errors='replace'))
        launch('before-commit',17)
        assert db.execute('SELECT n FROM effect').fetchone()==(0,)
        assert db.execute('SELECT COUNT(*) FROM ledger').fetchone()==(0,)
        launch('after-commit',18)
        assert db.execute('SELECT n FROM effect').fetchone()==(1,)
        assert db.execute('SELECT COUNT(*) FROM ledger').fetchone()==(1,)
        assert db.execute('SELECT COUNT(*) FROM checkpoint').fetchone()==(0,)
        launch('retry',0)
        assert db.execute('SELECT n FROM effect').fetchone()==(1,)
        assert db.execute('SELECT * FROM checkpoint').fetchall()==[('done','synthetic-sent')]
        observations['actual_child_process_exit_and_recovery']=dict(before_commit_exit_code=17,
            before_commit_effects=0,after_commit_exit_code=18,after_commit_effects=1,
            checkpoint_missing_after_commit=True,retry_effects=1,retry_completed_checkpoint=True,
            limits='Child os._exit on a private SQLite DB; effect and ledger share one transaction. Not power loss or a remote email/payment exactly-once guarantee.')
        db.execute('UPDATE effect SET n=0')
        launch('naive',19);launch('naive',19)
        assert db.execute('SELECT n FROM effect').fetchone()==(2,)
        observations['naive_checkpoint_negative_control']=dict(real_child_exits=2,effects=2,
            reason='No operation ledger; retry repeats a previously committed effect.')
        db.close()
        path=folder/'shared.sqlite'
        def connect():return sqlite3.connect(path,timeout=8,isolation_level=None)
        db=connect()
        db.executescript("CREATE TABLE budget(used INTEGER,cap INTEGER); INSERT INTO budget VALUES(0,6); CREATE TABLE state(version INTEGER,completed TEXT); INSERT INTO state VALUES(0,'[]');")
        def reserve(_):
            worker=connect()
            try:
                row=worker.execute('UPDATE budget SET used=used+1 WHERE used<cap RETURNING used').fetchone()
                return row[0] if row else None
            finally:worker.close()
        with ThreadPoolExecutor(max_workers=10) as pool:reservations=list(pool.map(reserve,range(10)))
        assert sorted(v for v in reservations if v is not None)==list(range(1,7))
        observations['shared_atomic_budget']=dict(contenders=10,reserved=6,denied=4,
            scope='Real SQLite concurrent connections; count admitted tool slots, not provider requests or token cost.')
        first=db.execute("UPDATE state SET version=1,completed='[\"A\"]' WHERE version=0").rowcount
        second=db.execute("UPDATE state SET version=1,completed='[\"B\"]' WHERE version=0").rowcount
        assert (first,second)==(1,0)
        version,completed=db.execute('SELECT version,completed FROM state').fetchone()
        merged=json.loads(completed)+['B']
        assert db.execute('UPDATE state SET version=version+1,completed=? WHERE version=?',(json.dumps(merged),version)).rowcount==1
        assert db.execute('SELECT version,completed FROM state').fetchone()==(2,json.dumps(['A','B']))
        observations['checkpoint_cas']=dict(first_updated=first,stale_updated=second,reloaded_merged=['A','B'])
        db.close()
    assert not folder.exists()

    # Reuse the exact earlier question-phase reference invariants without rewriting frozen receipts.
    old=ROOT/'practice/runtime-evidence/agents-question-review/native-references.json'
    prior=read(old)
    assert prior['passed'] and prior['reference_sha256']==sha(ROOT/'practice/reference.py')
    assert prior['helper_sha256']==sha(ROOT/'practice/check_agents_question_references.py')
    observations['historical_idempotency_invariants']=dict(receipt_sha256=sha(old),
        concurrent_attempts=prior['observations']['concurrent_payload_bound_idempotency']['attempts'],
        effects=prior['observations']['concurrent_payload_bound_idempotency']['effects'],
        changed_payload_rejected=prior['observations']['concurrent_payload_bound_idempotency']['changed_body_rejected'],
        note='Earlier exact reference receipt, not counted as a fresh run or provider test.')
    assert observations['historical_idempotency_invariants']['effects']==1
    assert observations['historical_idempotency_invariants']['changed_payload_rejected']
    naive_summary={'text':'all done','source':'model-note'}
    trusted_state={'done':False,'tenant':'A'}
    assert naive_summary['text']=='all done' and not trusted_state['done']
    future_plan={'action':'send','recipient':'approved@example.test'}
    changed_plan={**future_plan,'recipient':'other@example.test'}
    assert changed_plan!=future_plan
    observations['summary_and_plan_not_authority']=dict(summary_not_completion_evidence=True,
        changed_action_requires_revalidation=True,production_policy_tested=False)
    rows=[('returns-right-answer',True),('runs-but-wrong-total',False),('denied',False)]
    assert sum(ok for _,ok in rows)/len(rows)==1/3
    observations['execution_accuracy_denominator']=dict(correct=1,total=3,execution_accuracy=1/3,
        limits='Authored result labels, not a measured text-to-SQL model.')
    for name,anchor in [('tool_choice','hỗ trợ'),('Strict tool use','Schema-pass'),
                        ('Task state / checkpoint','exactly-once'),('Tool hay resource?','Resource có thể động'),
                        ('Audit log cho agent','che payload'),('Agent loop','chỉ đánh dấu')]:
        assert anchor.lower() in cards[name]['back'].lower(),name
    result=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),
        groups=len(observations),source_sha256=review['source_sha256'],helper_sha256=sha(Path(__file__)),
        reference_sha256=sha(ROOT/'practice/reference.py'),
        receipts={name:sha(OUT/name) for name in ['mcp-real.json','mcp-wire.json','bound-agent-replay.json','field-metadata-amendment.json']},
        mcp_checker_sha256=sha(ROOT/'practice/check_mcp_real.py'),
        wire_checker_sha256=sha(ROOT/'practice/check_b5_mcp_wire.py'),server_sha256=sha(ROOT/'practice/mcp_real_server.py'),
        observations=observations,project_database_writes=0,external_model_calls=0,
        limits=['No live Anthropic tool-choice/strict decoding or model quality test.',
            'Real local MCP and SQLite; no OAuth issuer/PKCE flow or full MCP conformance.',
            'Actual process exit recovery is same-DB transactional, not distributed exactly-once or power-loss recovery.',
            'Plan, memory, authorization and annotation examples do not audit production app security.'])
    (OUT/'native-references.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,groups=len(observations),fresh_mcp_checks=32,agent_replay_checks=20,
                          actual_abrupt_child_exits=4,project_database_writes=0)))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--child':child(sys.argv[2],sys.argv[3])
    else:main()
