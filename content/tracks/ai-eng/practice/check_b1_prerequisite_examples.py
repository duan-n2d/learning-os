"""Run every Python block in the two revised B1 articles, plus job fault cases."""
from contextlib import redirect_stdout
from pathlib import Path
import hashlib
import io
import json
import re
import threading

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/b1-prerequisite-review'
NAMES = ['python-data-contracts', 'http-api-failures']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    target = OUT / 'native.json'
    assert not target.exists(), 'Keep previous runtime receipts'
    rows, http = [], None
    for name in NAMES:
        text = (ROOT / f'library/{name}.md').read_text(encoding='utf-8')
        blocks = re.findall(r'^```python\n(.*?)^```', text, re.M | re.S)
        assert len(blocks) == 2
        for number, block in enumerate(blocks, 1):
            namespace, output = {}, io.StringIO()
            with redirect_stdout(output):
                exec(compile(block, name + f':block-{number}', 'exec'), namespace)
            rows.append(dict(article=name, block=number, passed=True, stdout=output.getvalue(),
                             code_sha256=hashlib.sha256(block.encode()).hexdigest()))
            if name == 'http-api-failures' and number == 1:
                http = namespace
            if name == 'http-api-failures' and number == 2:
                parse = namespace['retry_after_seconds']
                now = namespace['now']
                assert parse(' 0 ', now) == 0
                for value in ['-1', 'tomorrow', '']:
                    try:
                        parse(value, now)
                    except ValueError:
                        pass
                    else:
                        raise AssertionError('Accepted invalid header: ' + value)
    assert http is not None
    faults = []
    for case in ['always_pending', 'empty_result', 'unexpected_state']:
        http['seen'].clear()

        class FaultHandler(http['Handler']):
            def do_GET(self):
                http['seen'].append(('GET', self.path))
                body = {'always_pending': {'state': 'pending'},
                        'empty_result': {'state': 'done', 'result_id': ''},
                        'unexpected_state': {'state': 'surprise'}}[case]
                self.reply(200, body)

        server = http['ThreadingHTTPServer'](('127.0.0.1', 0), FaultHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            try:
                result = http['run_job']('http://127.0.0.1:' + str(server.server_port))
            except ValueError as exc:
                assert case != 'always_pending'
                assert str(exc) == {'empty_result': 'result_contract',
                                    'unexpected_state': 'unexpected_job_state'}[case]
                result = {'error': str(exc)}
            else:
                assert case == 'always_pending'
                assert result == {'state': 'pending', 'job_id': 'J1', 'reason': 'poll_limit'}
            expected_gets = 3 if case == 'always_pending' else 1
            assert http['seen'] == [('POST', '/exports')] + [('GET', '/exports/J1')] * expected_gets
            faults.append(dict(case=case, result=result, trace=list(http['seen']), passed=True))
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)
            assert not thread.is_alive()
    result = dict(passed=True, python_blocks=rows, real_loopback_fault_cases=faults,
                  extra_invalid_retry_after_inputs=3, zero_delay_header=True,
                  source_sha256={f'library/{n}.md': sha(ROOT / f'library/{n}.md') for n in NAMES},
                  helper_sha256=sha(Path(__file__)),
                  external_api_requests=0, database_writes=0, seeded=False, deployed=False,
                  limits=['No absolute wall-clock deadline test against arbitrary/trickling servers.',
                          'Email date parser is not a strict HTTP-date grammar validator.'])
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, article_python_blocks=len(rows), real_loopback_fault_cases=len(faults))))


if __name__ == '__main__':
    main()
