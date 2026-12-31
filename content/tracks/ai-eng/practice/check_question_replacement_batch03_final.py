"""Replace the overlapping annotation draft; retain eight unchanged native receipts."""
from pathlib import Path
import argparse
import asyncio
import hashlib
import json
import os
import site
import sys

if os.environ.get('AI_CHECK_DEPS'):
    site.addsitedir(os.environ['AI_CHECK_DEPS'])

from mcp import Client, StdioServerParameters

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/question-semantic-review'
SERVER = Path(__file__).with_name('mcp_real_server.py')

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def qid(domain, stem):
    return 's_' + hashlib.sha1(('ai-eng\0' + domain + '\0' + stem.strip()).encode()).hexdigest()[:16]

async def namespace_reference():
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    def params():
        return StdioServerParameters(command=sys.executable, args=['-u', str(SERVER)], env=env)
    async with Client(params()) as first, Client(params()) as second:
        assert first is not second
        rows = []
        for connection_id, client in [('configured-A', first), ('configured-B', second)]:
            tools = await client.list_tools()
            name = client.server_info.name
            rows.extend(dict(connection_id=connection_id, display_name=name, tool=tool.name) for tool in tools.tools)
        assert len(rows) == 6 and len({row['display_name'] for row in rows}) == 1
        assert len({row['tool'] for row in rows}) == 3
        keys = {(row['connection_id'], row['tool']) for row in rows}
        assert len(keys) == 6
    return dict(actual_mcp_stdio_clients=2, rows=rows, unique_tool_names=3,
        unique_display_names=1, unique_host_connection_tool_keys=len(keys),
        server_sha256=sha(SERVER), both_owned_clients_closed=True,
        full_host_authorization_or_remote_identity_proven=False)

def verify():
    previous_path = OUT / 'replacement-drafts-03.json'
    previous = read(previous_path)
    archived_draft = OUT / 'drafts-03-before-namespace-review.json'
    archived_helper = OUT / 'checker-03-before-namespace-review.py'
    assert previous['passed'] and previous['draft_sha256'] == sha(archived_draft)
    assert previous['helper_sha256'] == sha(archived_helper)
    path = ROOT / 'question-replacement-drafts-03.json'
    current_drafts = read(path)
    old_drafts = read(archived_draft)
    changed = [new['semantic_pair'] for old, new in zip(old_drafts['drafts'], current_drafts['drafts']) if old != new]
    assert len(old_drafts['drafts']) == len(current_drafts['drafts']) == 9 and changed == [21]
    assert not current_drafts['applied'] and not current_drafts['approval_received']
    assert all(sha(ROOT / name) == digest for name, digest in previous['source_sha256'].items())
    ledger_path = OUT / 'ledger-01.json'
    ledger = read(ledger_path)
    assert sha(ledger_path) == previous['semantic_ledger_sha256']
    current = {row['id']: row for row in ledger['questions']}
    used_old = set()
    used_ids = set(current)
    for name, digest in previous['prior_drafts_sha256'].items():
        prior_path = ROOT / name
        assert sha(prior_path) == digest
        for draft in read(prior_path)['drafts']:
            used_old.add(draft['old_id'])
            used_ids.add(qid(current[draft['old_id']]['id_domain'], draft['question']['stem']))
    mappings = []
    for draft in current_drafts['drafts']:
        old = current[draft['old_id']]
        question = draft['question']
        assert old['bank'] == draft['bank'] and old['number'] == draft['number']
        assert draft['old_id'] not in used_old
        used_old.add(draft['old_id'])
        assert question['type'] == old['question']['type'] == 'single'
        assert question['difficulty'] == old['question']['difficulty']
        assert len(question['options']) == len(set(question['options'])) == 4 and 0 <= question['answer'] < 4
        assert all((ROOT / target).exists() for target in draft['prerequisite_targets'])
        new_id = qid(old['id_domain'], question['stem'])
        assert new_id not in used_ids
        used_ids.add(new_id)
        mappings.append(dict(bank=draft['bank'], number=draft['number'], old_id=draft['old_id'],
            proposed_new_id=new_id, new_question=question, prerequisite_status=draft['prerequisite_status']))
    observations = {key: value for key, value in previous['observations'].items() if key != '21'}
    assert len(observations) == 8
    observations['21'] = asyncio.run(asyncio.wait_for(namespace_reference(), timeout=45))
    assert all(sha(ROOT / name) == digest for name, digest in previous['source_sha256'].items())
    result = dict(passed=True, draft_sha256=sha(path), helper_sha256=sha(Path(__file__)),
        source_sha256=previous['source_sha256'], semantic_ledger_sha256=sha(ledger_path),
        prior_drafts_sha256=previous['prior_drafts_sha256'], previous_receipt_sha256=sha(previous_path),
        archived_draft_sha256=sha(archived_draft), archived_helper_sha256=sha(archived_helper),
        amendment='Discard annotation objective because agents Q15 already tests it; replace with multi-server tool namespace.',
        inherited_unchanged_native_groups=8, newly_executed_native_groups=1, native_case_groups=9,
        mappings=mappings, observations=observations, current_question_ids_changed=0,
        study_file_changes=0, approval_received=False, applied=False, prerequisites_applied=False,
        semantic_replacement_acceptance_complete=False, seeded=False, deployed=False,
        limits=previous['limits'] + ['Two new stdio server instances share a binary and advertise the same names; host key construction is a local reference, not a production host security audit.'])
    return json.loads(json.dumps(result, ensure_ascii=False))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = verify()
    target = OUT / 'replacement-drafts-03-final.json'
    if args.check:
        assert read(target) == result
    else:
        assert not target.exists(), 'Preserve previous receipt'
        target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, drafts=9, native_case_groups=9, inherited_groups=8,
        new_real_mcp_clients=2, proposed_drafts_total=22, current_question_ids_changed=0, applied=False)))
