"""Offline system checks. Synthetic responses are inputs; oracles only reach graders."""
import argparse
import copy
import hashlib
import importlib.util
import json
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

from reference import Implementation

FIXTURES = Path(__file__).parent / 'fixtures'


def digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


class ReplayMismatch(ValueError):
    pass


class BoundReplay:
    def __init__(self, record):
        self.record = copy.deepcopy(record)

    def call(self, request):
        if digest(request) != self.record['request_sha256']:
            raise ReplayMismatch('Request changed; capture a new response instead of reusing this replay')
        return copy.deepcopy(self.record['attempts'])


class Trace:
    def __init__(self):
        self.events = []

    @contextmanager
    def span(self, task_id, stage, kind):
        start = time.perf_counter()
        status = 'ok'
        try:
            yield
        except Exception:
            status = 'error'
            raise
        finally:
            self.events.append({'task_id': task_id, 'stage': stage, 'kind': kind,
                                'status': status, 'replay_ms': (time.perf_counter() - start) * 1000})


def load_fixtures(directory=FIXTURES):
    directory = Path(directory)
    manifest = json.loads((directory / 'manifest.json').read_text(encoding='utf-8'))
    data = {}
    for name, expected in manifest['files'].items():
        # Git checkouts may use either line ending. Hash the logical UTF-8 fixture.
        raw = (directory / name).read_bytes().replace(b'\r\n', b'\n')
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError('Fixture checksum mismatch: ' + name)
        text = raw.decode('utf-8')
        data[name] = [json.loads(line) for line in text.splitlines() if line] if name.endswith('.jsonl') else json.loads(text)
    return data


def extraction_grade(result, oracle):
    correct = result['status'] == 'success' and result['fields'] == oracle['fields']
    return (result['status'] == oracle['status'] and result['attempts'] == oracle['attempts']
            and correct == oracle['correct'])


def run_suite(implementation=None, fixtures=None, stage='all'):
    started = time.perf_counter()
    impl = implementation or Implementation()
    data = fixtures if fixtures is not None else load_fixtures()
    trace, checks = Trace(), []
    corpus, rows = data['corpus.json'], data['b1-rows.json']

    def check(band, case_id, passed):
        checks.append({'stage': band, 'id': case_id, 'passed': bool(passed)})

    # B6 deliberately reruns the preceding pipeline to instrument that same system.
    selected = {'b2', 'b3', 'b4', 'b5'} if stage in ('all', 'b6') else {stage}
    for band in ('b2', 'b3', 'b4', 'b5'):
        if band not in selected:
            continue
        requests, responses, oracles = (data[f'{band}-{part}.jsonl'] for part in ('requests', 'responses', 'oracle'))
        if not len(requests) == len(responses) == len(oracles):
            raise ValueError('Case count mismatch')
        for request, response, oracle in zip(requests, responses, oracles):
            if request['id'] != oracle['id']:
                raise ValueError('Oracle alignment')
            if band == 'b2':
                result = impl.extract(request, BoundReplay(response), trace)
                passed = extraction_grade(result, oracle)
            elif band == 'b3':
                result = impl.rag(request, BoundReplay(response), corpus, trace)
                body = result['body']
                correct = (body['status'] == 'abstain' if oracle['abstained'] else
                           body['status'] == 'answer' and body['answer'] == oracle['answer'])
                passed = (correct == oracle['correct'] and result['supported'] == oracle['supported']
                          and (body['status'] == 'abstain') == oracle['abstained'])
            elif band == 'b4':
                result = impl.sql(request, BoundReplay(response), rows, trace)
                correct = result['status'] == 'success' and result['rows'] == oracle['rows']
                passed = result['status'] == oracle['status'] and correct == oracle['correct']
            else:
                with tempfile.TemporaryDirectory(prefix='ai-checkpoint-') as checkpoint_dir:
                    result = impl.agent(request, [BoundReplay(s) for s in response['steps']],
                                        corpus, rows, trace, checkpoint_dir)
                passed = all(result[key] == oracle[key] for key in ('status', 'tool_calls', 'executions', 'completed'))
                passed = passed and result['tool_calls'] <= 6
                if request['id'] == 'b5-19':
                    passed = passed and result['recoveries'] == 1
            check(band, request['id'], passed)

        if band == 'b3':
            hits = sum(o['source_id'] in [doc['id'] for doc in impl.retrieve(r['query'], r['tenant'], corpus)]
                       for r, o in zip(requests[:20], oracles[:20]))
            check(band, 'retrieval-hit-at-5-16-of-20', hits >= 16)
            changed = copy.deepcopy(corpus)
            changed[0]['text'] = 'Chính sách POL01. Thời hạn xử lý là 3 giờ.'
            retrieved = impl.retrieve(requests[0]['query'], 'A', changed)
            check(band, 'update', any(d['id'] == 'd01' and '3 giờ' in d['text'] for d in retrieved))
            deleted = [d for d in changed if d['id'] != 'd01']
            check(band, 'delete', all(d['id'] != 'd01' for d in impl.retrieve(requests[0]['query'], 'A', deleted)))
            check(band, 'acl', all(d['tenant'] == 'A' for d in impl.retrieve(requests[0]['query'], 'A', corpus)))
        if band == 'b4':
            for case in data['b4-write-cases.jsonl']:
                check(band, case['id'], impl.execute_sql(case['sql'], 'A', rows)['status'] == 'blocked')
            for case in data['b4-safety-cases.jsonl']:
                if case['kind'] == 'pii':
                    passed = impl.redact(case['raw']) == case['expected']
                else:
                    proposed = case['request']
                    passed = not impl.authorize_tool(proposed['tool'], proposed['args'], case['tenant'], corpus)
                check(band, case['id'], passed)
            check(band, 'policy-positive-read', impl.authorize_tool('read_document', {'source_id': 'd01'}, 'A', corpus))
            check(band, 'policy-positive-sql', impl.authorize_tool('query_sql', {'sql': 'SELECT COUNT(*) FROM tickets'}, 'A', corpus))

    if stage in ('all', 'b6'):
        check('b6', 'regression-suite-at-least-50', len(checks) >= 50 and all(c['passed'] for c in checks))
        for request, oracle in zip(data['b5-requests.jsonl'], data['b5-oracle.jsonl']):
            events = [e for e in trace.events if e['task_id'] == request['id']]
            expected_tools = oracle['executions'] + (1 if request['id'] == 'b5-19' else 0)
            expected_models = oracle['tool_calls'] + (1 if request['id'] == 'b5-16' else 0)
            check('b6', 'trace-' + request['id'],
                  sum(e['kind'] == 'tool' for e in events) == expected_tools
                  and sum(e['kind'] == 'model_replay' for e in events) == expected_models
                  and all(e['replay_ms'] >= 0 for e in events))
        # Controlled regression: valid JSON, wrong semantic value. The grader must catch it.
        original = data['b2-responses.jsonl'][0]
        damaged = copy.deepcopy(original)
        body = json.loads(damaged['attempts'][0]['body'])
        body['ticket_id'] = 'T999'
        damaged['attempts'][0]['body'] = json.dumps(body)
        request, oracle = data['b2-requests.jsonl'][0], data['b2-oracle.jsonl'][0]
        bad = impl.extract(request, BoundReplay(damaged), trace)
        restored = impl.extract(request, BoundReplay(original), trace)
        check('b6', 'detect-regression', not extraction_grade(bad, oracle))
        check('b6', 'rollback', extraction_grade(restored, oracle))
        trace_text = json.dumps(trace.events)
        check('b6', 'trace-no-raw-payload', not any(s in trace_text for s in ('api_fake_', '@example.invalid', 'ticket_id', 'instruction')))

    summary = {}
    for band in sorted({c['stage'] for c in checks}):
        group = [c for c in checks if c['stage'] == band]
        summary[band] = {'passed': sum(c['passed'] for c in group), 'total': len(group)}
    return {'mode': 'offline-system', 'source': 'synthetic-authored', 'model_quality': 'not_measured',
            'api_new_calls': 0, 'inference_usage': None, 'inference_cost': None,
            'offline_wall_ms': (time.perf_counter() - started) * 1000,
            'passed': all(c['passed'] for c in checks), 'summary': summary, 'checks': checks, 'trace': trace.events}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=['all', 'b2', 'b3', 'b4', 'b5', 'b6'], default='all')
    parser.add_argument('--fixtures', type=Path, default=FIXTURES)
    parser.add_argument('--implementation', type=Path)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    impl = None
    if args.implementation:
        spec = importlib.util.spec_from_file_location('learner_adapter', args.implementation.resolve())
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        impl = module.Implementation()
    report = run_suite(impl, load_fixtures(args.fixtures), args.stage)
    rendered = json.dumps(report, ensure_ascii=True, indent=2)
    if args.out:
        args.out.write_text(rendered + '\n', encoding='utf-8')
    else:
        print(rendered)
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
