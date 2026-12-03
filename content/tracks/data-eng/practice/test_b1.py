"""Run actual SQLite, loopback HTTP and Markdown examples; no paid services."""
import contextlib
import copy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import threading
import unittest
from urllib.error import HTTPError
from urllib.parse import urlparse, parse_qs

from b1_lab import ContractError, connect, fetch_pages, fixture, load_batch, normalize

HERE = Path(__file__).resolve().parent


class Lab(unittest.TestCase):
    def test_ingestion_replay_and_reconciliation(self):
        with contextlib.closing(connect()) as db:
            a = load_batch(db, fixture()); b = load_batch(db, fixture())
            self.assertEqual((a['received'], a['inserted'], a['duplicates'], len(a['rejected'])), (12, 5, 1, 6))
            self.assertEqual((b['inserted'], b['duplicates'], len(b['rejected'])), (0, 6, 6))
            self.assertEqual(db.execute('SELECT COUNT(*) FROM orders').fetchone()[0], 5)
            self.assertEqual(db.execute("SELECT SUM(amount_cents) FROM orders WHERE status='paid'").fetchone()[0], 17000)
            changed = copy.deepcopy(fixture()[0]); changed['amount'] = '200.00'
            c = load_batch(db, [changed]); self.assertEqual(c['rejected'][0]['code'], 'conflicting_id')
            self.assertEqual(db.execute("SELECT amount_cents FROM orders WHERE order_id='O001'").fetchone()[0], 10000)

    def test_atomic_failure_and_restart(self):
        with contextlib.closing(connect()) as db:
            with self.assertRaises(RuntimeError): load_batch(db, fixture(), fail_after=2)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM orders').fetchone()[0], 0)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM checkpoints').fetchone()[0], 0)
            self.assertEqual(load_batch(db, fixture())['inserted'], 5)

    def test_contract_boundaries(self):
        valid = fixture()[0]
        cases = [('amount', '-1'), ('amount', '1.001'), ('amount', 1.0), ('amount', True),
                 ('amount', 'Infinity'), ('amount', '1e2'), ('amount', None),
                 ('order_id', ''), ('order_id', ' O001'), ('customer_id', None),
                 ('event_time', '2026-01-01T08:00:00'), ('event_time', '2026-01-01T08:00:00.1Z'),
                 ('status', ['paid'])]
        for name, value in cases:
            with self.subTest(name=name, value=value):
                with self.assertRaises(ContractError): normalize({**valid, name: value})
        for bad in [[], None, True]:
            with self.assertRaises(ContractError): normalize(bad)
        self.assertEqual(normalize({**valid, 'order_id': '001'})['order_id'], '001')
        self.assertEqual(normalize({**valid, 'event_time': '2026-01-01T15:00:00+07:00'})['event_time'], valid['event_time'])

    def test_markdown_sql_and_python(self):
        expected = {'paid-total': [(17000,)], 'customer-total': [('C001',2,15000),('C002',1,2000)],
                    'fanout-wrong': [(32000,)], 'fanout-fixed': [(17000,)],
                    'null-not-in': [(0,)], 'null-not-exists': [(2,)],
                    'range-peers': [('O001',15000),('O002',15000),('O003',2000)],
                    'rows-tiebreak': [('O001',10000),('O002',15000),('O003',2000)]}
        observed = set()
        with contextlib.closing(connect()) as db:
            load_batch(db, fixture())
            for path in sorted((HERE.parent/'library').glob('b1-*.md')):
                text = path.read_text(encoding='utf-8')
                for language, code in re.findall(r'```(sql|python)\n(.*?)```', text, re.S):
                    if language == 'python': exec(compile(code, str(path), 'exec'), {})
                    else:
                        label = re.search(r'-- lab: ([\w-]+)', code).group(1)
                        self.assertEqual(db.execute(code).fetchall(), expected[label], label); observed.add(label)
            self.assertEqual(observed, set(expected))

    def test_real_http_pagination_and_failures(self):
        hits = {}
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_): pass
            def do_GET(self):
                url = urlparse(self.path); hits[url.path] = hits.get(url.path, 0) + 1
                code, headers = 200, {}
                if url.path == '/retry' and hits[url.path] == 1: code, headers, body = 429, {'Retry-After':'0'}, b'{}'
                elif url.path == '/bad-request': code, body = 400, b'{}'
                elif url.path == '/always-retry': code, headers, body = 429, {'Retry-After':'0'}, b'{}'
                elif url.path == '/invalid-json': body = b'not json'
                elif url.path == '/invalid-shape': body = b'[]'
                elif url.path == '/large': body = b'x' * 65537
                elif url.path == '/loop': body = json.dumps({'items':[], 'next_cursor':'same'}).encode()
                else:
                    cursor = parse_qs(url.query).get('cursor')
                    body = json.dumps({'items':[3] if cursor else [1,2], 'next_cursor':None if cursor else 'p2'}).encode()
                self.send_response(code)
                for key, value in headers.items(): self.send_header(key, value)
                self.end_headers(); self.wfile.write(body)
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        base = f'http://127.0.0.1:{server.server_port}'
        try:
            self.assertEqual(fetch_pages(base+'/pages'), [1,2,3])
            self.assertEqual(fetch_pages(base+'/retry'), [1,2,3]); self.assertEqual(hits['/retry'], 3)
            with self.assertRaises(HTTPError): fetch_pages(base+'/bad-request')
            self.assertEqual(hits['/bad-request'], 1)
            with self.assertRaises(HTTPError): fetch_pages(base+'/always-retry')
            self.assertEqual(hits['/always-retry'], 3)
            for path, error in [('/invalid-json',json.JSONDecodeError),('/invalid-shape',ContractError),('/large',ContractError),('/loop',ContractError)]:
                with self.subTest(path=path):
                    with self.assertRaises(error): fetch_pages(base+path)
            with self.assertRaises(ContractError): fetch_pages(base+'/pages', max_pages=1)
        finally:
            server.shutdown(); server.server_close(); thread.join(timeout=2)


if __name__ == '__main__': unittest.main(verbosity=2)
