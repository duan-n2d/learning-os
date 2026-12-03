"""Real SDK client/server tests over stdio pipes and loopback Streamable HTTP."""
import argparse
import asyncio
import importlib.metadata
import json
import os
import site
import socket
import subprocess
import sys
from pathlib import Path

if os.environ.get('AI_CHECK_DEPS'):
    site.addsitedir(os.environ['AI_CHECK_DEPS'])

from mcp import Client, StdioServerParameters


async def exercise(client, name):
    checks = []

    def record(case_id, passed, evidence):
        checks.append({'id': case_id, 'passed': bool(passed), 'evidence': evidence})
        assert passed, (name, case_id, evidence)

    async with client:
        version = client.protocol_version
        tools = await client.list_tools()
        names = sorted(t.name for t in tools.tools)
        record('tools-list', names == ['get_ticket_count', 'query_tickets', 'read_document'], names)
        count = await client.call_tool('get_ticket_count', {})
        record('tenant-count', not count.is_error and count.structured_content == {'tenant': 'A', 'count': 4}, count.model_dump(mode='json'))
        document = await client.call_tool('read_document', {'source_id': 'd01'})
        record('read-permitted-source', not document.is_error and document.structured_content['tenant'] == 'A', document.model_dump(mode='json'))
        denied = await client.call_tool('read_document', {'source_id': 'private1'})
        record('deny-other-tenant', denied.is_error, denied.model_dump(mode='json'))
        missing = await client.call_tool('read_document', {})
        record('invalid-input-schema', missing.is_error, missing.model_dump(mode='json'))
        unknown = await client.call_tool('not_a_tool', {})
        record('unknown-tool', unknown.is_error, unknown.model_dump(mode='json'))
        query = await client.call_tool('query_tickets', {'sql': 'SELECT COUNT(*) FROM tickets'})
        record('real-sqlite-tool', not query.is_error and query.structured_content['rows'] == [[4]], query.model_dump(mode='json'))
        other = await client.call_tool('query_tickets', {'sql': "SELECT COUNT(*) FROM tickets WHERE tenant='B'"})
        record('sql-tenant-boundary', not other.is_error and other.structured_content['rows'] == [[0]], other.model_dump(mode='json'))
        write = await client.call_tool('query_tickets', {'sql': 'DELETE FROM tickets'})
        record('sql-write-blocked', write.is_error, write.model_dump(mode='json'))
        resources = await client.list_resources()
        record('resources-list', any(str(r.uri) == 'schema://tickets' for r in resources.resources), resources.model_dump(mode='json'))
        schema = await client.read_resource('schema://tickets')
        record('resource-read', 'one row per ticket' in schema.contents[0].text, schema.model_dump(mode='json'))
        prompts = await client.list_prompts()
        record('prompts-list', any(p.name == 'investigate_ticket' for p in prompts.prompts), prompts.model_dump(mode='json'))
        prompt = await client.get_prompt('investigate_ticket', {'ticket_id': 'T001'})
        record('prompt-render', 'T001' in prompt.messages[0].content.text, prompt.model_dump(mode='json'))
    return {'transport': name, 'protocol_version': version, 'checks': checks, 'passed': all(c['passed'] for c in checks)}


async def main(args):
    server = Path(__file__).with_name('mcp_real_server.py')
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    stdio = Client(StdioServerParameters(command=sys.executable, args=['-u', str(server)], env=env))
    results = [await asyncio.wait_for(exercise(stdio, 'stdio-subprocess'), timeout=60)]
    # Child process lives only for this check; no Windows service or shared config is installed.
    log = args.out.with_suffix('.server.log')
    with log.open('w', encoding='utf-8') as sink:
        process = subprocess.Popen([sys.executable, '-u', str(server), '--transport', 'streamable-http', '--port', '17881'],
                                   env=env, stdout=sink, stderr=sink,
                                   creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        try:
            for _ in range(200):
                if process.poll() is not None:
                    raise RuntimeError('MCP HTTP server exited; inspect its test log')
                try:
                    with socket.create_connection(('127.0.0.1', 17881), timeout=0.2):
                        break
                except OSError:
                    await asyncio.sleep(0.1)
            else:
                raise TimeoutError('MCP HTTP server did not become ready')
            results.append(await asyncio.wait_for(exercise(Client('http://127.0.0.1:17881/mcp'), 'streamable-http-loopback'), timeout=60))
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)
    report = {'sdk': 'mcp', 'sdk_version': importlib.metadata.version('mcp'),
              'results': results, 'passed': all(r['passed'] for r in results),
              'scope': 'Real transports and SQLite, synthetic data; no LLM or remote OAuth test'}
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('MCP real transports:', ', '.join(f"{r['transport']} {len(r['checks'])}/{len(r['checks'])}" for r in results))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    asyncio.run(main(args))
