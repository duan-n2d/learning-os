"""Real CLI probes against loopback identity; reject mutations, never contact a workspace."""
from pathlib import Path
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import copy
import hashlib
import json
import os
import re
import subprocess
import tempfile
import threading

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]


def main():
    binary = Path(tempfile.gettempdir()) / 'learning-os-databricks-cli-1.29.0/databricks.exe'
    assert binary.exists()
    source = ROOT / 'library/asset-bundles-and-cicd.md'
    text = source.read_text(encoding='utf-8')
    blocks = re.findall(r'```yaml\s*\n(.*?)```', text, re.S)
    assert len(blocks) == 2
    config = yaml.safe_load(blocks[0])
    workflow = yaml.load(blocks[1], Loader=yaml.BaseLoader)
    steps = workflow['jobs']['deploy']['steps']
    validate = next(s for s in steps if s.get('run', '').startswith('databricks bundle validate'))
    deploy = next(s for s in steps if s.get('run', '').startswith('databricks bundle deploy'))
    assert 'env' not in validate and set(deploy['env']) == {
        'DATABRICKS_HOST', 'DATABRICKS_CLIENT_ID', 'DATABRICKS_CLIENT_SECRET'}
    schema_result = subprocess.run([str(binary), 'bundle', 'schema'], capture_output=True, timeout=30)
    assert schema_result.returncode == 0
    schema = json.loads(schema_result.stdout)
    errors = list(jsonschema.Draft202012Validator(schema).iter_errors(config))
    assert not errors, [e.message for e in errors]
    calls = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            calls.append(dict(method='GET', path=self.path))
            if self.path.split('?')[0] == '/api/2.0/preview/scim/v2/Me':
                body = dict(id='999', userName='sandbox-review@example.invalid', displayName='Sandbox Reviewer',
                            active=True, groups=[], roles=[])
                status = 200
            else:
                body, status = dict(error_code='NOT_FOUND', message='Loopback fixture has no such endpoint'), 404
            raw = json.dumps(body).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def reject(self):
            calls.append(dict(method=self.command, path=self.path))
            self.send_error(405)

        do_POST = do_PUT = do_PATCH = do_DELETE = reject

    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    results = []
    try:
        with tempfile.TemporaryDirectory(prefix='learning-os-bundle-review-') as directory:
            root = Path(directory)
            (root / 'src').mkdir()
            (root / 'resources').mkdir()
            (root / 'src/ingest.py').write_text('# Databricks notebook source\nprint("fixture")\n', encoding='utf-8')
            (root / 'resources/daily_job.yml').write_text('{}\n', encoding='utf-8')
            cfg = root / 'empty-databrickscfg'
            cfg.write_text('', encoding='utf-8')
            env = {k: v for k, v in os.environ.items() if not k.upper().startswith(('DATABRICKS_', 'ARM_', 'AZURE_'))}
            env.update(DATABRICKS_CONFIG_FILE=str(cfg), DATABRICKS_AUTH_TYPE='pat',
                       DATABRICKS_TOKEN='loopback-fixture-only-not-a-real-token',
                       DATABRICKS_CLI_USAGE_STATS_ENABLED='false')
            local = copy.deepcopy(config)
            for target in local['targets'].values():
                target.setdefault('workspace', {})['host'] = f'http://127.0.0.1:{server.server_port}'
            for name in ['source-layout', 'corrected-layout']:
                if name == 'corrected-layout':
                    local['resources']['jobs']['daily_etl']['tasks'][0]['notebook_task']['notebook_path'] = './src/ingest.py'
                (root / 'databricks.yml').write_text(yaml.safe_dump(local, sort_keys=False), encoding='utf-8')
                proc = subprocess.run([str(binary), 'bundle', 'validate', '-t', 'dev', '-o', 'json'],
                                      cwd=root, env=env, capture_output=True, timeout=40)
                results.append(dict(name=name, exit_code=proc.returncode,
                                    stdout=proc.stdout.decode('utf-8', errors='replace'),
                                    stderr=proc.stderr.decode('utf-8', errors='replace')))
            gc_path = root
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    # Keep actual diagnostics if the CLI changes behavior; do not replace them with fabricated passes.
    result = dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),
                  scope='Actual CLI against loopback identity fixture rejecting writes;not successful Databricks validation/deployment',
                  cli_version=subprocess.check_output([str(binary), 'version']).decode().strip(),
                  binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                  download_receipt=json.loads((binary.parent / 'download-receipt.json').read_text()),
                  schema_command_exit_code=schema_result.returncode,
                  schema_sha256=hashlib.sha256(schema_result.stdout).hexdigest(),
                  source_yaml_json_schema_errors=[], cli_validations=results,
                  identity_is_fixture=True, network_requests=calls,
                  article_ci_validate_step_missing_auth_env=True,
                  source_sha256={'library/asset-bundles-and-cicd.md': hashlib.sha256(source.read_bytes()).hexdigest()},
                  fixture_directory_removed=not gc_path.exists(), source_edits=0, ids_changed=0,
                  real_workspace_contacted=False, deployed=False, job_executed=False)
    result['source_layout_rejected_outside_sync_root'] = (
        results[0]['exit_code'] != 0 and 'not contained in sync root path' in results[0]['stderr'])
    result['corrected_layout_reached_workspace_permission_probe'] = (
        results[1]['exit_code'] != 0 and '/api/2.0/workspace/mkdirs' in results[1]['stderr'])
    result['mutations_rejected_by_fixture'] = any(
        x['method'] == 'POST' and x['path'] == '/api/2.0/workspace/mkdirs' for x in calls)
    result['successful_bundle_validation'] = False
    result['passed'] = (result['source_layout_rejected_outside_sync_root'] and
                        result['corrected_layout_reached_workspace_permission_probe'] and
                        result['mutations_rejected_by_fixture'] and result['fixture_directory_removed'])
    output = ROOT / 'practice/runtime-evidence/bundle-cli-reference.json'
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['passed', 'cli_version', 'fixture_directory_removed',
                       'real_workspace_contacted', 'deployed']}))
    print(json.dumps({k: result[k] for k in ['source_layout_rejected_outside_sync_root',
                      'corrected_layout_reached_workspace_permission_probe',
                      'mutations_rejected_by_fixture', 'successful_bundle_validation']}))
    assert result['passed']


if __name__ == '__main__':
    main()
