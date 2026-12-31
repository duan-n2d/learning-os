"""Run bounded safety/agent draft references, including real Chrome and MCP."""
from fractions import Fraction
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import argparse
import asyncio
import csv
import hashlib
import io
import json
import os
import platform
import site
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time

if os.environ.get('AI_CHECK_DEPS'):
    site.addsitedir(os.environ['AI_CHECK_DEPS'])

from mcp import Client, StdioServerParameters
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
OUT = ROOT / 'practice/runtime-evidence/question-semantic-review'
SERVER = Path(__file__).with_name('mcp_real_server.py')

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def qid(domain, stem):
    return 's_' + hashlib.sha1(('ai-eng\0' + domain + '\0' + stem.strip()).encode()).hexdigest()[:16]

def consent_reference():
    grant = dict(subject='U1', purpose='newsletter', version='v2', revoked=False)
    def permitted(record, subject, purpose):
        return record['subject'] == subject and record['purpose'] == purpose and record['version'] == 'v2' and not record['revoked']
    probes = dict(newsletter=permitted(grant, 'U1', 'newsletter'),
        analytics=permitted(grant, 'U1', 'analytics'), other_user=permitted(grant, 'U2', 'newsletter'),
        withdrawn=permitted({**grant, 'revoked': True}, 'U1', 'newsletter'),
        stale_version=permitted({**grant, 'version': 'v1'}, 'U1', 'newsletter'))
    assert probes == dict(newsletter=True, analytics=False, other_user=False, withdrawn=False, stale_version=False)
    return dict(grant=grant, policy_results=probes, synthetic_policy_only=True, legal_compliance_assessed=False)

def csv_reference():
    raw = io.StringIO(newline='')
    csv.writer(raw, quoting=csv.QUOTE_ALL).writerow(['=1+1'])
    serialized = raw.getvalue()
    parsed = list(csv.reader(io.StringIO(serialized, newline='')))
    assert serialized == '"=1+1"\r\n' and parsed == [['=1+1']]
    return dict(csv_bytes_as_text=serialized, parsed=parsed, leading_equals_preserved=True,
        spreadsheet_engine_executed=False, arbitrary_prefix_safety_proven=False)

def html_reference():
    purify = REPO / 'node_modules/dompurify/dist/purify.min.js'
    assert purify.exists()
    payload = '<img src="data:image/png;base64,invalid" onerror="window.__draftProbe=(window.__draftProbe||0)+1">'
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        try:
            version = browser.version
            page = browser.new_page()
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.route('http://**/*', lambda route: route.abort())
            page.route('https://**/*', lambda route: route.abort())
            page.set_content('<div id="unsafe"></div><div id="plain"></div><div id="sanitized"></div>')
            page.add_script_tag(path=str(purify))
            page.evaluate('(payload)=>{window.__draftProbe=0;document.querySelector("#unsafe").innerHTML=payload}', payload)
            page.wait_for_function('window.__draftProbe===1', timeout=5000)
            page.evaluate('''(payload)=>{
                document.querySelector('#plain').textContent=payload;
                document.querySelector('#sanitized').innerHTML=DOMPurify.sanitize(payload);
            }''', payload)
            page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
            observed = page.evaluate('''()=>({
                unsafeImages:document.querySelector('#unsafe').querySelectorAll('img').length,
                plainChildren:document.querySelector('#plain').children.length,
                plainText:document.querySelector('#plain').textContent,
                sanitizedHandlers:document.querySelector('#sanitized').querySelectorAll('[onerror]').length,
                probe:window.__draftProbe,
                sanitizerVersion:DOMPurify.version
            })''')
            assert observed['unsafeImages'] == 1 and observed['probe'] == 1
            assert observed['plainChildren'] == 0 and observed['plainText'] == payload
            assert observed['sanitizedHandlers'] == 0 and not errors
        finally:
            browser.close()
    return dict(chrome=version, payload=payload, observations=observed,
        sanitizer_sha256=sha(purify), real_browser=True, external_network_allowed=False,
        full_xss_audit=False, real_product_route_exercised=False)

def fpr_reference():
    groups = dict(A=dict(fp=2, tn=8, total=100), B=dict(fp=3, tn=17, total=100))
    rates = {key: Fraction(value['fp'], value['fp'] + value['tn']) for key, value in groups.items()}
    wrong = {key: Fraction(value['fp'], value['total']) for key, value in groups.items()}
    assert rates == dict(A=Fraction(1, 5), B=Fraction(3, 20))
    assert wrong == dict(A=Fraction(1, 50), B=Fraction(3, 100))
    return dict(groups=groups, fpr={key: str(value) for key, value in rates.items()},
        wrong_whole_group_rates={key: str(value) for key, value in wrong.items()}, causal_fairness_assessed=False)

def restore_reference():
    origin = sqlite3.connect(':memory:')
    restored = sqlite3.connect(':memory:')
    try:
        origin.executescript("CREATE TABLE docs(id TEXT PRIMARY KEY);INSERT INTO docs VALUES('D1'),('D2');")
        origin.backup(restored)
        deleted = ['D1']
        restored.executescript('CREATE TABLE deletion_ledger(id TEXT PRIMARY KEY);')
        restored.executemany('INSERT INTO deletion_ledger VALUES(?)', [(key,) for key in deleted])
        gate_open = False
        def serve():
            if not gate_open:
                raise RuntimeError('restore_gate_closed')
            return [row[0] for row in restored.execute('SELECT id FROM docs ORDER BY id')]
        try:
            serve()
        except RuntimeError as error:
            assert str(error) == 'restore_gate_closed'
        else:
            raise AssertionError('A restored DB must not bypass the synthetic serving gate')
        before = [row[0] for row in restored.execute('SELECT id FROM docs ORDER BY id')]
        restored.execute('DELETE FROM docs WHERE id IN (SELECT id FROM deletion_ledger)')
        restored.commit()
        assert restored.execute('SELECT count(*) FROM docs JOIN deletion_ledger USING(id)').fetchone()[0] == 0
        gate_open = True
        visible = serve()
        assert before == ['D1', 'D2'] and visible == ['D2']
        assert [row[0] for row in origin.execute('SELECT id FROM docs ORDER BY id')] == ['D1', 'D2']
        return dict(restored_before_replay=before, ledger=deleted, visible_after_gate=visible,
            sqlite_backup_api_executed=True, original_backup_modified=False,
            index_cache_or_physical_deletion_tested=False, synthetic_policy_only=True)
    finally:
        origin.close()
        restored.close()

async def cancellation_reference():
    started, cleanup, finish = asyncio.Event(), asyncio.Event(), asyncio.Event()
    events = []
    effects = []
    async def worker():
        started.set()
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            events.append('cleanup_started')
            cleanup.set()
            await finish.wait()
            effects.append('synthetic_late_write')
            events.append('cleanup_finished')
            raise
    task = asyncio.create_task(worker())
    await started.wait()
    assert task.cancel() is True
    events.append('cancel_requested')
    assert not task.done()
    await cleanup.wait()
    assert not task.done() and not effects
    finish.set()
    try:
        await task
    except asyncio.CancelledError:
        events.append('terminal_cancelled')
    assert task.done() and task.cancelled() and effects == ['synthetic_late_write']
    assert events == ['cancel_requested', 'cleanup_started', 'cleanup_finished', 'terminal_cancelled']
    return dict(events=events, synthetic_effects=effects, actual_asyncio_cancellation=True,
        external_side_effect_or_rollback_tested=False)

def annotation_reference():
    hint = {'readOnlyHint': True}
    values = {}
    for guarded in [True, False]:
        with sqlite3.connect(':memory:') as db:
            db.executescript('CREATE TABLE state(value INTEGER);INSERT INTO state VALUES(0);')
            if guarded:
                db.set_authorizer(lambda action, *_rest: sqlite3.SQLITE_DENY if action == sqlite3.SQLITE_UPDATE else sqlite3.SQLITE_OK)
            try:
                db.execute('UPDATE state SET value=1')
            except sqlite3.DatabaseError:
                assert guarded
            values['guarded' if guarded else 'unguarded'] = db.execute('SELECT value FROM state').fetchone()[0]
    assert hint['readOnlyHint'] and values == dict(guarded=0, unguarded=1)
    return dict(annotation=hint, sqlite_values=values, actual_db_authorizer=True,
        annotation_dict_only=True, sdk_enforcement_claimed=False)

async def structured_reference():
    from pydantic import BaseModel, ConfigDict
    class Count(BaseModel):
        model_config = ConfigDict(strict=True)
        tenant: str
        count: int
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    async with Client(StdioServerParameters(command=sys.executable, args=['-u', str(SERVER)], env=env)) as client:
        result = await client.call_tool('get_ticket_count', {})
        assert not result.is_error
        structured = Count.model_validate(result.structured_content).model_dump()
        texts = [item.text for item in result.content if item.type == 'text']
        assert len(texts) == 1
        parsed = json.loads(texts[0])
        assert structured == parsed == dict(tenant='A', count=4)
        tampered = {**parsed, 'count': 5}
        mismatch = structured != tampered
        assert mismatch
        version = client.protocol_version
    return dict(actual_mcp_stdio=True, protocol=version, structured=structured, parsed_text=parsed,
        local_tampered_text=tampered, local_consistency_check_rejected=mismatch,
        tampered_response_sent_by_server=False, server_sha256=sha(SERVER))

def notification_reference():
    port = 17883
    probe = socket.socket()
    try:
        probe.bind(('127.0.0.1', port))
    finally:
        probe.close()
    with tempfile.TemporaryFile(mode='w+b') as log:
        proc = subprocess.Popen([sys.executable, '-u', str(SERVER), '--transport', 'streamable-http', '--port', str(port)],
            env=dict(os.environ, PYTHONIOENCODING='utf-8'), stdout=log, stderr=log,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        try:
            for _attempt in range(100):
                assert proc.poll() is None, 'Private MCP process exited'
                try:
                    with socket.create_connection(('127.0.0.1', port), timeout=.2):
                        break
                except OSError:
                    time.sleep(.1)
            else:
                raise TimeoutError('Private MCP process startup')
            meta = {'io.modelcontextprotocol/protocolVersion': '2026-07-28',
                'io.modelcontextprotocol/clientInfo': {'name': 'draft03', 'version': '1'},
                'io.modelcontextprotocol/clientCapabilities': {}}
            method = 'notifications/draft_probe'
            notification = dict(jsonrpc='2.0', method=method, params={'_meta': meta})
            headers = {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream',
                'MCP-Protocol-Version': '2026-07-28', 'MCP-Method': method}
            request = Request(f'http://127.0.0.1:{port}/mcp', data=json.dumps(notification).encode(), headers=headers, method='POST')
            try:
                with urlopen(request, timeout=10) as response:
                    status, raw = response.status, response.read().decode()
            except HTTPError as error:
                status, raw = error.code, error.read().decode()
            # Keep protocol conformance separate from an actual SDK observation.
            assert 200 <= status < 500
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                parsed = None
            jsonrpc_response = isinstance(parsed, dict) and ('result' in parsed or 'error' in parsed) and parsed.get('jsonrpc') == '2.0'
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=10)
    return dict(request=notification, http_status=status, body=raw,
        jsonrpc_response_observed=jsonrpc_response, actual_mcp_http=True, private_server_stopped=True,
        conforms_to_no_jsonrpc_response=not jsonrpc_response,
        normative_source='https://www.jsonrpc.org/specification#notification',
        business_success_proven=False, full_protocol_conformance=False, server_sha256=sha(SERVER))

def verify():
    path = ROOT / 'question-replacement-drafts-03.json'
    draft_doc = read(path)
    ledger_path = OUT / 'ledger-01.json'
    ledger = read(ledger_path)
    assert not draft_doc['applied'] and not draft_doc['approval_received']
    assert all(sha(ROOT / name) == digest for name, digest in ledger['source_sha256'].items())
    current = {row['id']: row for row in ledger['questions']}
    used_old, used_new = set(), set(current)
    previous = {}
    for number in [1, 2]:
        prior_path = ROOT / f'question-replacement-drafts-{number:02d}.json'
        previous[prior_path.name] = sha(prior_path)
        for draft in read(prior_path)['drafts']:
            old = current[draft['old_id']]
            used_old.add(draft['old_id'])
            used_new.add(qid(old['id_domain'], draft['question']['stem']))
    mappings = []
    for draft in draft_doc['drafts']:
        old = current[draft['old_id']]
        question = draft['question']
        assert old['bank'] == draft['bank'] and old['number'] == draft['number']
        assert draft['old_id'] not in used_old
        used_old.add(draft['old_id'])
        assert question['type'] == old['question']['type'] == 'single'
        assert question['difficulty'] == old['question']['difficulty']
        assert len(question['options']) == len(set(question['options'])) == 4 and 0 <= question['answer'] < 4
        assert all((ROOT / target).exists() for target in draft['prerequisite_targets'])
        assert ledger['pair_rows'][draft['semantic_pair'] - 1]['candidate_replace']['id'] == draft['old_id']
        key = qid(old['id_domain'], question['stem'])
        assert key not in used_new
        used_new.add(key)
        mappings.append(dict(bank=draft['bank'], number=draft['number'], old_id=draft['old_id'],
            proposed_new_id=key, new_question=question, prerequisite_status=draft['prerequisite_status']))
    assert len(mappings) == 9
    observations = {'14': consent_reference(), '15': csv_reference(), '16': html_reference(),
        '17': fpr_reference(), '18': restore_reference(),
        '19': asyncio.run(asyncio.wait_for(cancellation_reference(), timeout=10)),
        '20': asyncio.run(asyncio.wait_for(structured_reference(), timeout=30)),
        '21': annotation_reference(), '22': notification_reference()}
    assert all(sha(ROOT / name) == digest for name, digest in ledger['source_sha256'].items())
    result = dict(passed=True, python=platform.python_version(), sqlite=sqlite3.sqlite_version,
        source_sha256=ledger['source_sha256'], draft_sha256=sha(path), prior_drafts_sha256=previous,
        semantic_ledger_sha256=sha(ledger_path), helper_sha256=sha(Path(__file__)),
        mappings=mappings, observations=observations, native_case_groups=9,
        current_question_ids_changed=0, study_file_changes=0, approval_received=False,
        applied=False, prerequisites_applied=False, seeded=False, deployed=False,
        semantic_replacement_acceptance_complete=False,
        limits=['CSV serialization ran; no real spreadsheet engine or universal formula-neutralization guarantee.',
            'Chrome uses a private DOM fixture and installed DOMPurify, not every app route or a full XSS audit.',
            'Consent/restore gates are synthetic policies; no legal compliance or all-copy erasure assessment.',
            'Cancellation is local asyncio; no external rollback or distributed cancellation guarantee.',
            'MCP stdio result and HTTP notification are real SDK observations; local tampering is a separate contract probe.'])
    return json.loads(json.dumps(result, ensure_ascii=False))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = verify()
    target = OUT / 'replacement-drafts-03.json'
    if args.check:
        assert read(target) == result
    else:
        assert not target.exists(), 'Preserve previous receipts'
        target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, drafts=9, native_case_groups=9, proposed_drafts_total=22,
        notification_status=result['observations']['22']['http_status'],
        notification_jsonrpc_response=result['observations']['22']['jsonrpc_response_observed'],
        current_question_ids_changed=0, applied=False)))
