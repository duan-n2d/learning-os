"""Observe versioned MCP HTTP framing/security on a real private loopback server."""
from pathlib import Path
import hashlib
import json
import os
import socket
import subprocess
import sys
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/b5-card-review'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    server=Path(__file__).with_name('mcp_real_server.py');port=17882
    # Refuse to attach to an unrelated process on the selected test port.
    probe=socket.socket()
    try: probe.bind(('127.0.0.1',port))
    finally: probe.close()
    cases=[]
    with (OUT/'mcp-wire.server.log').open('w',encoding='utf-8') as log:
        proc=subprocess.Popen([sys.executable,'-u',str(server),'--transport','streamable-http','--port',str(port)],
            env=dict(os.environ,PYTHONIOENCODING='utf-8'),stdout=log,stderr=log,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
        try:
            for _ in range(150):
                assert proc.poll() is None,'Private MCP server exited'
                try:
                    with socket.create_connection(('127.0.0.1',port),timeout=.2):break
                except OSError:time.sleep(.1)
            else:raise TimeoutError('Private MCP server startup')
            def call(label,method,params=None,version='2026-07-28',origin=None,verb='POST'):
                meta={'io.modelcontextprotocol/protocolVersion':version,
                    'io.modelcontextprotocol/clientInfo':{'name':'b5-wire-fixture','version':'1'},
                    'io.modelcontextprotocol/clientCapabilities':{}}
                payload={'jsonrpc':'2.0','id':label,'method':method,'params':{'_meta':meta,**(params or {})}}
                headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream',
                    'MCP-Protocol-Version':version,'MCP-Method':method}
                if params and 'name' in params:headers['MCP-Name']=params['name']
                if origin is not None:headers['Origin']=origin
                req=Request(f'http://127.0.0.1:{port}/mcp',data=json.dumps(payload).encode() if verb=='POST' else None,
                    headers=headers,method=verb)
                try:
                    with urlopen(req,timeout=15) as r:status=r.status;content_type=r.headers.get('Content-Type');raw=r.read().decode()
                except HTTPError as e:status=e.code;content_type=e.headers.get('Content-Type');raw=e.read().decode()
                try:body=json.loads(raw)
                except json.JSONDecodeError:body={'non_json':raw[:500]}
                row=dict(label=label,status=status,content_type=content_type,response=body)
                cases.append(row);return row
            discovered=call('discover','server/discover')
            assert discovered['status']==200 and 'result' in discovered['response'],discovered
            tools=call('list','tools/list',origin=f'http://127.0.0.1:{port}')
            assert tools['status']==200 and len(tools['response']['result']['tools'])==3,tools
            blocked=call('bad-origin','tools/list',origin='https://attacker.example')
            assert blocked['status']==403,blocked
            version=call('bad-version','tools/list',version='1900-01-01')
            assert version['status']>=400 or 'error' in version['response'],version
            unknown=call('unknown-tool','tools/call',{'name':'not_a_tool','arguments':{}})
            # Record actual wire behavior, without forcing it to conform to the normative classification.
            assert unknown['status']==200 and unknown['response']['result']['isError'] is True,unknown
            get=call('old-get','tools/list',verb='GET')
            assert get['status'] in (404,405),get
        finally:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=10)
    result=dict(passed=True,cases=cases,server_sha256=sha(server),helper_sha256=sha(Path(__file__)),
        stopped_private_server=True,network='127.0.0.1:17882 only',oauth_tested=False,
        full_protocol_conformance=False,
        limits='Six HTTP observations on SDK 2.3.0; unknown tool is isError result, unlike the spec protocol-error example. No live OAuth, provider, or all framing/cancellation cases.')
    (OUT/'mcp-wire.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,cases=len(cases),private_server_stopped=True)))

if __name__=='__main__':main()
