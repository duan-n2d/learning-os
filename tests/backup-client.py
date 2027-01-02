"""Run the weekly backup script against a local server and a stub Hugging Face client."""
import contextlib
import http.server
import io
import json
import os
import runpy
import sys
import threading
import types
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / 'scripts' / 'backup_hf.py'
EXPORT = {'version': 1, 'tables': {'practice_attempts': [{'id': 1, 'response': 'Trả lời 你好'}]}}


class App(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        # Cloudflare answers the default agent with 403 (error 1010) before the Worker runs.
        blocked = self.headers.get('User-Agent', '').startswith('Python-urllib')
        ok = self.path == '/api/export' and self.headers.get('Authorization') == 'Bearer synthetic'
        self.send_response(403 if blocked else 200 if ok else 401)
        self.end_headers()
        self.wfile.write(json.dumps(EXPORT).encode())

    def log_message(self, *args):
        pass


def run(private):
    uploads = {}

    class HfApi:
        def __init__(self, token):
            assert token == 'hf-synthetic'

        def create_repo(self, repo, repo_type, private, exist_ok):
            assert (repo, repo_type, private, exist_ok) == ('me/backup', 'dataset', True, True)

        def repo_info(self, repo, repo_type):
            return types.SimpleNamespace(private=private)

        def upload_file(self, path_or_fileobj, path_in_repo, **_):
            uploads[path_in_repo] = json.loads(path_or_fileobj)

    sys.modules['huggingface_hub'] = types.SimpleNamespace(HfApi=HfApi)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        code = runpy.run_path(str(SCRIPT))['main']()
    return code, uploads


server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), App)
threading.Thread(target=server.serve_forever, daemon=True).start()
os.environ.update(APP_URL=f'http://127.0.0.1:{server.server_port}/', APP_TOKEN='synthetic', HF_TOKEN='hf-synthetic', HF_DATASET='me/backup')
code, uploads = run(private=True)
assert code == 0 and len(uploads) == 2 and 'latest.json' in uploads
assert all(saved == EXPORT for saved in uploads.values())
assert run(private=False) == (1, {}), 'A public dataset must never receive a backup'
server.shutdown()
print('Weekly backup: export fetched, dated and latest files uploaded, public dataset refused.')
