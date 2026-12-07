"""Execute six added course blocks, real stdio files and five draft transfers."""
import asyncio
from collections import Counter
from contextlib import closing,redirect_stdout
import hashlib
from importlib.metadata import version
import importlib.util
import io
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
from types import SimpleNamespace

from apply_card_stage_review import inventories

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/cross-bank-agent-prerequisite-review-04'
SECTIONS=[('tool-loop-worked-example','## Output budget tính sau serialization'),
          ('tool-loop-worked-example','## SDK đồng bộ có thể chặn event loop'),
          ('workflow-recovery','## Cùng key nhưng payload khác không còn là retry cùng thao tác'),
          ('workflow-recovery','## Owner mới chưa ghi vẫn phải chặn worker cũ'),
          ('mcp-and-agents-cheatsheet','## Pagination: trang rỗng chưa chắc đã hết catalog')]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blocks(text):return re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)
def load_module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module);return module


def main():
    assert not (OUT/'native.json').exists(),'Preserve previous receipt before rerunning'
    before=read(OUT/'before.json');selected=[]
    for slug,heading in SECTIONS:
        text=(ROOT/f'library/{slug}.md').read_text(encoding='utf-8')
        assert text.count(heading+'\n')==1
        code=blocks(text.split(heading+'\n',1)[1].split('\n## ',1)[0])
        assert len(code)==(2 if slug=='mcp-and-agents-cheatsheet' else 1)
        selected.extend((slug,heading,part) for part in code)
    assert len(selected)==6
    preserved=0
    for name,copy in before['before_copies'].items():
        old=blocks((OUT/copy).read_text(encoding='utf-8'))
        current=blocks((ROOT/name).read_text(encoding='utf-8'))
        added=[code for slug,heading,code in selected if name==f'library/{slug}.md']
        assert Counter(current)==Counter(old)+Counter(added),name
        preserved+=len(old)
    assert preserved==5
    rows=[];namespaces={};course=OUT/'course-files';course.mkdir(exist_ok=True)
    page_files=['mcp_page_server.py','mcp_page_client.py'];page_index=0
    for slug,heading,code in selected:
        if slug=='mcp-and-agents-cheatsheet':
            target=course/page_files[page_index];page_index+=1
            if target.exists():assert target.read_text(encoding='utf-8')==code
            else:target.write_text(code,encoding='utf-8')
            compile(code,str(target),'exec')
            rows.append(dict(slug=slug,heading=heading,course_file=target.name,code_sha256=hashlib.sha256(code.encode()).hexdigest(),passed=True))
        else:
            output=io.StringIO();namespace={'__name__':'course_block'}
            with redirect_stdout(output):exec(compile(code,f'{slug}:{heading}','exec'),namespace)
            rows.append(dict(slug=slug,heading=heading,stdout=output.getvalue(),code_sha256=hashlib.sha256(code.encode()).hexdigest(),passed=True))
            namespaces[heading]=namespace
    client=subprocess.run([sys.executable,str(course/'mcp_page_client.py')],cwd=course,capture_output=True,timeout=45)
    (OUT/'mcp-client.stdout.log').write_bytes(client.stdout);(OUT/'mcp-client.stderr.log').write_bytes(client.stderr)
    assert client.returncode==0,'Inspect private local MCP client logs'
    actual=json.loads(client.stdout)
    assert actual['requests']==[None,'opaque-A','opaque-B'] and actual['tools']==['read_alpha','read_beta']
    server_cursors=[]
    for line in client.stderr.decode('utf-8').splitlines():
        if line.startswith('{'):
            parsed=json.loads(line)
            if 'fixture_cursor' in parsed:server_cursors.append(parsed['fixture_cursor'])
    assert server_cursors==[None,'opaque-A','opaque-B']
    for row in rows:
        if row.get('course_file'):row['real_MCP_stdio_execution_passed']=True
    module=load_module(course/'mcp_page_client.py','course_page_client_04')
    collect=module.collect_tools
    boundaries=[];transfers=[]
    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))
    def rejects(name,function,reason=None):
        try:function()
        except ValueError as error:boundary(name,reason is None or str(error)==reason)
        else:raise AssertionError(name)
    async def fake_flow(pages,cap=8):
        async def fetch(cursor):
            page=pages[cursor]
            return SimpleNamespace(tools=[SimpleNamespace(name=n) for n in page['tools']],next_cursor=page.get('next'))
        return await collect(fetch,cap)

    prefix=namespaces[SECTIONS[0][1]]['bounded_prefix'];encode=namespaces[SECTIONS[0][1]]['encode_rows']
    boundary('one_full_row_UTF8_not_codepoints',len(encode(['漢']))==16 and len(encode(['漢']).decode('utf-8'))==14)
    boundary('empty_envelope_counts_too',json.loads(prefix(['漢'],11)['body'])=={'rows':[]})
    rejects('budget_too_small_even_for_empty',lambda:prefix([],10),'envelope_exceeds_budget')
    for name,rows_,budget in [('bool_budget',[],True),('negative',[],-1),('not_list',('a',),20)]:
        rejects('prefix_rejects_'+name,lambda rows_=rows_,budget=budget:prefix(rows_,budget))
    for index,text in enumerate(['😀','quote"','new\nline','e\u0301']):
        data=encode([text]);boundary('JSON_special_text_roundtrip_'+str(index),json.loads(prefix([text],len(data))['body'])=={'rows':[text]})
    boundary('exact_budget_includes_all_rows',prefix(['漢','ok'],21)['rows']==['漢','ok'])

    probe=namespaces[SECTIONS[1][1]]['io_probe']
    schedules=[]
    for index in range(3):
        direct=asyncio.run(probe(False));offload=asyncio.run(probe(True))
        boundary('scheduling_direct_order_'+str(index),direct==['io_begin','io_end','loop_tick'])
        boundary('scheduling_thread_loop_progress_'+str(index),offload.index('loop_tick')<offload.index('io_end'))
        schedules.append(dict(direct=direct,offload=offload))
    boundary('MCP_real_empty_middle_page_reached_last',actual['requests'][1]=='opaque-A' and actual['tools'][-1]=='read_beta')
    boundary('MCP_one_page_fixture',asyncio.run(fake_flow({None:dict(tools=['a'])}))==dict(requests=[None],tools=['a']))
    boundary('MCP_empty_final_fixture',asyncio.run(fake_flow({None:dict(tools=[])}))==dict(requests=[None],tools=[]))
    boundary('MCP_empty_string_cursor_fixture',asyncio.run(fake_flow({None:dict(tools=[],next=''), '':dict(tools=['b'])}))['requests']==[None,''])
    rejects('MCP_cycle_fixture',lambda:asyncio.run(fake_flow({None:dict(tools=[],next='c'),'c':dict(tools=[],next='c')})),'cursor_cycle')
    rejects('MCP_page_budget_fixture',lambda:asyncio.run(fake_flow({None:dict(tools=[],next='c')},cap=1)),'page_budget_exhausted')
    rejects('MCP_invalid_page_budget',lambda:asyncio.run(fake_flow({},cap=True)))
    rejects('MCP_non_string_cursor',lambda:asyncio.run(fake_flow({None:dict(tools=[],next=4)})),'cursor_must_be_string')

    ledger_space=namespaces[SECTIONS[2][1]];execute=ledger_space['execute_once'];new_store=ledger_space['new_store'];canonical=ledger_space['canonical_payload']
    rejects('ledger_bool_qty_rejected',lambda:canonical(dict(sku='A',qty=True)))
    rejects('ledger_extra_field_rejected',lambda:canonical(dict(sku='A',qty=1,extra=2)))
    rejects('ledger_zero_qty_rejected',lambda:canonical(dict(sku='A',qty=0)))
    with closing(new_store()) as db:
        try:execute(db,'X','fail',dict(sku='A',qty=1),fail_after_effect=True)
        except RuntimeError as error:assert str(error)=='synthetic_failure_before_ledger'
        else:raise AssertionError('no synthetic failure')
        boundary('effect_rollback_before_ledger',db.execute('SELECT COUNT(*) FROM effects').fetchone()[0]==0 and db.execute('SELECT COUNT(*) FROM ledger').fetchone()[0]==0)
        again=execute(db,'X','fail',dict(sku='A',qty=1))
        boundary('retry_after_rollback_creates_one_effect',again['status']=='created' and db.execute('SELECT COUNT(*) FROM effects').fetchone()[0]==1)
        other=execute(db,'Y','fail',dict(sku='A',qty=1))
        boundary('tenant_key_namespace_separate',other['status']=='created' and other['result']!=again['result'])

    fence=namespaces[SECTIONS[3][1]]['fenced_write']
    boundary('displayed_fence_temp_directory_cleaned',not namespaces[SECTIONS[3][1]]['directory'].exists())
    for draft in read(ROOT/'question-cross-bank-drafts-04.json')['drafts']:
        oracle=draft['oracle'];kind=oracle['kind']
        if kind=='utf8_json_prefix_budget':
            result=prefix(oracle['rows'],oracle['budget']);lengths=[len(encode(oracle['rows'][:n])) for n in range(len(oracle['rows'])+1)]
            assert result['rows']==oracle['expected_prefix'] and len(result['body'])==oracle['expected_body_bytes'] and lengths==oracle['expected_byte_lengths']
            result={**result,'body':result['body'].decode('utf-8'),'body_bytes':len(result['body'])}
        elif kind=='mcp_opaque_cursor_empty_page':
            pages={row['cursor']:dict(tools=row['tools'],next=row['next']) for row in oracle['pages']}
            result=asyncio.run(fake_flow(pages))
            assert result==dict(requests=oracle['expected_requests'],tools=oracle['expected_tools'])
        elif kind=='event_loop_blocking_vs_thread':
            direct=asyncio.run(probe(False));threaded=asyncio.run(probe(True))
            labels={'io_begin':'tool_start','io_end':'tool_end','loop_tick':'heartbeat'}
            converted=[labels[v] for v in direct]
            assert converted==oracle['expected_direct'] and threaded.index('loop_tick')<threaded.index('io_end')
            result=dict(direct=converted,offload=[labels[v] for v in threaded],timing_benchmark=False)
        elif kind=='idempotency_payload_conflict':
            with closing(new_store()) as db:
                first=execute(db,oracle['tenant'],oracle['key'],oracle['first'])
                retry=execute(db,oracle['tenant'],oracle['key'],dict(reversed(list(oracle['first'].items()))))
                changed=execute(db,oracle['tenant'],oracle['key'],oracle['changed'])
                count=db.execute('SELECT COUNT(*) FROM effects').fetchone()[0]
                assert first['status']==oracle['expected_first'] and retry['status']==oracle['expected_retry'] and changed['status']==oracle['expected_changed']
                assert count==oracle['expected_effects_same_tenant'] and first['result']==retry['result'] and changed['result'] is None
                result=dict(first=first,retry=retry,changed=changed,effects=count)
        elif kind=='authoritative_lease_fencing':
            with tempfile.TemporaryDirectory(prefix='agent-transfer-',dir=OUT.resolve()) as folder:
                directory=Path(folder).resolve();assert directory.parent==OUT.resolve() and directory.name.startswith('agent-transfer-')
                with closing(sqlite3.connect(directory/'fixture.sqlite',isolation_level=None)) as old,closing(sqlite3.connect(directory/'fixture.sqlite',isolation_level=None)) as owner:
                    old.executescript("CREATE TABLE lease(id INTEGER PRIMARY KEY,epoch INTEGER);CREATE TABLE task(id INTEGER PRIMARY KEY,value TEXT,last_fence INTEGER);INSERT INTO lease VALUES(1,7);INSERT INTO task VALUES(1,'initial',7);")
                    owner.execute('BEGIN IMMEDIATE');owner.execute('UPDATE lease SET epoch=8');owner.execute('COMMIT')
                    last=old.execute('SELECT last_fence FROM task').fetchone()[0]
                    row_guard=oracle['initial_token']>=last;assert row_guard==oracle['row_only_guard_would_accept_stale']
                    stale=fence(old,oracle['initial_token'],'stale');assert stale==oracle['expected_stale_accepted']
                    boundary('stale_rejected_before_owner_write',not stale and old.execute('SELECT value FROM task').fetchone()[0]=='initial')
                    current=fence(owner,oracle['new_token'],'current');assert current==oracle['expected_current_accepted']
                    boundary('future_token_rejected',not fence(old,9,'guessed'))
                    for name,token in [('bool',True),('text','8'),('zero',0)]:rejects('fence_rejects_'+name,lambda token=token:fence(old,token,'bad'))
                    owner.execute('BEGIN IMMEDIATE');owner.execute('UPDATE lease SET epoch=9');owner.execute('COMMIT')
                    boundary('second_handoff_rejects_previous_owner_before_write',not fence(old,8,'stale-W2'))
                    boundary('current_value_not_replaced_by_stale',old.execute('SELECT value,last_fence FROM task').fetchone()==('current',8))
                    result=dict(row_only_guard_accepts_stale=row_guard,stale_accepted=stale,current_accepted=current,second_handoff_stale_rejected=True)
            boundary('transfer_SQLite_temp_directory_cleaned',not directory.exists())
        else:raise AssertionError(kind)
        transfers.append(dict(bank=draft['bank'],number=draft['number'],kind=kind,result=result,passed=True))

    changed={name:sha(ROOT/name) for name in before['before_copies']}
    assert all(sha(ROOT/name)==digest for name,digest in before['source_sha256'].items() if name not in changed)
    assert all(sha(ROOT/name)==digest for name,digest in before['pending_draft_sha256'].items())
    cards,questions=inventories();original=read(ROOT/'practice/runtime-evidence/b1-card-review/before.json')
    assert cards==original['card_inventory'] and questions==original['question_ids'] and len(cards)==324 and len(questions)==350
    result=dict(passed=True,python_blocks=rows,added_python_blocks=6,preserved_existing_python_blocks=5,
                unchanged_blocks_reexecuted=False,draft_fixture_transfers=transfers,boundary_cases=boundaries,
                actual_MCP_course_client=actual,actual_MCP_server_observed_cursors=server_cursors,
                MCP_pagination_fixture_transfer_scope='Course collector with local typed fetch fixture; separate real course server/client also executed',
                python=sys.version,sqlite_version=sqlite3.sqlite_version,mcp_SDK=version('mcp'),
                source_sha256=changed,helper_sha256=sha(Path(__file__)),pending_draft_sha256=before['pending_draft_sha256'],
                five_additional_prerequisite_topics_taught=True,live_card_ID_changes=0,live_question_ID_changes=0,
                real_model_OAuth_external_side_effect_or_distributed_lease_tested=False,
                production_or_app_database_writes=0,real_ai_requests=0,applied_question_replacements=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,executed_blocks=6,preserved=5,transfers=len(transfers),boundary_cases=len(boundaries),MCP=version('mcp'))))


if __name__=='__main__':main()
