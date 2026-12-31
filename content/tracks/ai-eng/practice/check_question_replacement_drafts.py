"""Exercise three draft question oracles with stdlib CSV, HTTP and date parsing."""
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.request import Request, urlopen
import argparse
import csv
import hashlib
import io
import json
import platform

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/question-semantic-review'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def qid(domain, stem):
    return 's_' + hashlib.sha1(('ai-eng\0' + domain + '\0' + stem.strip()).encode()).hexdigest()[:16]

@contextmanager
def job_server():
    calls = []
    reads = []
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass
        def respond(self, code, payload):
            raw = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        def do_POST(self):
            calls.append(('POST', self.path))
            assert self.path == '/exports'
            self.respond(202, dict(job_id='J1', state='pending'))
        def do_GET(self):
            calls.append(('GET', self.path))
            assert self.path == '/exports/J1'
            reads.append(self.path)
            self.respond(200, dict(job_id='J1', state='pending') if len(reads) == 1
                else dict(job_id='J1', state='done', result_id='R1'))
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f'http://127.0.0.1:{server.server_port}', calls
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
        assert not thread.is_alive()

def verify():
    draft_path = ROOT / 'question-replacement-drafts-01.json'
    drafts = read(draft_path)
    ledger_path = OUT / 'ledger-01.json'
    ledger = read(ledger_path)
    assert drafts['approval_received'] is False and drafts['applied'] is False
    assert all(sha(ROOT / name) == digest for name, digest in ledger['source_sha256'].items())
    by_id = {row['id']: row for row in ledger['questions']}
    mappings = []
    for draft in drafts['drafts']:
        old = by_id[draft['old_id']]
        assert old['bank'] == draft['bank'] and old['number'] == draft['number']
        question = draft['question']
        assert question['type'] == old['question']['type'] == 'single'
        assert question['difficulty'] == old['question']['difficulty'] == 2
        assert len(question['options']) == len(set(question['options'])) == 4
        assert 0 <= question['answer'] < 4
        new_id = qid(old['id_domain'], question['stem'])
        assert new_id not in by_id
        assert all(question['stem'] != row['question']['stem'] for row in ledger['questions'])
        mappings.append(dict(bank=draft['bank'], number=draft['number'], old_id=draft['old_id'],
            proposed_new_id=new_id, new_question=question, prerequisite_status=draft['prerequisite_status']))
    assert len({row['proposed_new_id'] for row in mappings}) == 3
    raw = 'ticket_id,note\nT1,"a,b\nc"\n'
    rows = list(csv.DictReader(io.StringIO(raw, newline=''), delimiter=',', quotechar='"'))
    assert rows == [dict(ticket_id='T1', note='a,b\nc')]
    naive = [line.split(',') for line in raw.splitlines()[1:]]
    assert len(naive) == 2 and naive != [['T1', 'a,b\nc']]
    observed = []
    with job_server() as (base, calls):
        with urlopen(Request(base + '/exports', data=b'', method='POST'), timeout=5) as response:
            assert response.status == 202
            body = json.load(response)
            observed.append(dict(status=response.status, **body))
        assert body == dict(job_id='J1', state='pending') and 'result_id' not in body
        for _attempt in range(2):
            with urlopen(base + '/exports/J1', timeout=5) as response:
                body = json.load(response)
                observed.append(dict(status=response.status, **body))
        assert body == dict(job_id='J1', state='done', result_id='R1')
        assert Counter(method for method, _path in calls) == dict(POST=1, GET=2)
        call_snapshot = [list(call) for call in calls]
    now = parsedate_to_datetime('Fri, 04 Dec 2026 12:00:00 GMT')
    retry_at = parsedate_to_datetime('Fri, 04 Dec 2026 12:00:12 GMT')
    assert now == datetime(2026, 12, 4, 12, tzinfo=timezone.utc)
    wait = (retry_at - now).total_seconds()
    remaining = 5
    assert wait == 12 and wait > remaining
    # Simulated schedule decision: no real sleep, retry or network call for 429.
    decision = 'budget_exhausted' if wait >= remaining else 'retry_allowed'
    assert decision == 'budget_exhausted'
    assert all(sha(ROOT / name) == digest for name, digest in ledger['source_sha256'].items())
    return dict(passed=True, python=platform.python_version(), drafts_sha256=sha(draft_path),
        semantic_ledger_sha256=sha(ledger_path), helper_sha256=sha(Path(__file__)), mappings=mappings,
        csv=dict(parsed_rows=rows, naive_physical_records=len(naive), correct_records=len(rows)),
        http=dict(local_loopback=True, calls=call_snapshot, observations=observed, server_stopped=True),
        retry_after=dict(wait_seconds=wait, remaining_seconds=remaining, decision=decision, real_sleep=False),
        exact_stem_collisions=0, semantic_replacement_acceptance_complete=False,
        current_question_ids_changed=0, study_file_changes=0, prerequisites_applied=False,
        approval_received=False, applied=False, seeded=False, deployed=False,
        limits=['Local synthetic job API defines its own status contract; not a vendor or production API test.',
            '429 timing uses fixed synchronized clocks and a scheduling decision; no real rate-limited provider.',
            'Exact-stem collision check is not proof of semantic uniqueness; cross-bank audit and prerequisite teaching remain.'])

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = verify()
    target = OUT / 'replacement-drafts-01-v2.json'
    if args.check:
        assert read(target) == result
    else:
        assert not target.exists(), 'Preserve previous receipt'
        target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, draft_count=3, csv_rows=1, http_requests=3,
        retry_after_wait_seconds=12, current_question_ids_changed=0, applied=False)))
