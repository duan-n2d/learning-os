"""Execute B5 article code, two stdio servers and actual loopback MCP HTTP frames."""
from pathlib import Path
from contextlib import redirect_stdout
import ast
import copy
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import os
import re
import site
import socket
import subprocess
import sys
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError

if os.environ.get('AI_CHECK_DEPS'):
    site.addsitedir(os.environ['AI_CHECK_DEPS'])

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'practice/runtime-evidence/b5-prerequisite-review'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def blocks(slug,language='python'):
    return re.findall(r'^```'+language+r'\n(.*?)^```',(ROOT/f'library/{slug}.md').read_text(encoding='utf-8'),re.M|re.S)


def main():
    assert not (OUT/'native.json').exists(), 'Preserve runtime receipts'
    rows,cases = [],[]
    loop_blocks = blocks('tool-loop-worked-example')
    assert len(loop_blocks) == 2
    loop_spaces = []
    for number,block in enumerate(loop_blocks,1):
        namespace,output = {'__name__':'__main__'},io.StringIO()
        with redirect_stdout(output):
            exec(compile(block,f'tool-loop:block-{number}','exec'),namespace)
        loop_spaces.append(namespace)
        rows.append(dict(slug='tool-loop-worked-example',block=number,passed=True,stdout=output.getvalue(),code_sha256=hashlib.sha256(block.encode()).hexdigest()))
    loop = loop_spaces[0]
    calls = []
    blocked = loop['run'](lambda _:dict(call_id='blocked',tool='send_http',args={}),lambda p:calls.append(p),loop['allowed'])
    assert blocked['status']=='blocked' and calls == []
    repeated = loop['run'](lambda _:dict(call_id='repeat',tool='read_ticket',args={'id':'T001'}),lambda p:calls.append(p) or {},loop['allowed'])
    assert repeated['status']=='budget' and len(calls)==6
    cases.extend([dict(name='blocked_before_execute',passed=True),dict(name='six_attempt_budget',passed=True)])
    mcp_blocks = blocks('mcp-and-agents-cheatsheet')
    assert len(mcp_blocks) == 3
    course = OUT/'course-files'
    course.mkdir(exist_ok=True)
    filenames = ['mcp_contract.py','mcp_count_server.py','mcp_count_client.py']
    for number,(name,block) in enumerate(zip(filenames,mcp_blocks),1):
        target = course/name
        if target.exists():
            assert target.read_text(encoding='utf-8') == block
        else:
            target.write_text(block,encoding='utf-8')
        rows.append(dict(slug='mcp-and-agents-cheatsheet',block=number,course_file=name,passed=True,code_sha256=hashlib.sha256(block.encode()).hexdigest()))
    contract_spec = importlib.util.spec_from_file_location('b5_article_contract',course/filenames[0])
    contract = importlib.util.module_from_spec(contract_spec)
    sys.modules[contract_spec.name] = contract
    contract_spec.loader.exec_module(contract)
    original = {'isError':False,'structuredContent':{'count':3},'content':[{'type':'text','text':'{"count":3}'}]}
    assert contract.check_result(original)=={'count':3}
    for name,mutate,expected in [
        ('mismatched_text',lambda x:x['content'][0].update(text='{"count":4}'),'representations_disagree'),
        ('tool_error',lambda x:x.update(isError=True),'tool_error'),
        ('multiple_text_blocks',lambda x:x['content'].append(dict(type='text',text='{"count":3}')),'text_contract'),
        ('structured_string',lambda x:x['structuredContent'].update(count='3'),None),
        ('structured_bool',lambda x:x['structuredContent'].update(count=True),None),
        ('missing_count',lambda x:x['structuredContent'].clear(),None)]:
        value = copy.deepcopy(original)
        mutate(value)
        try:
            contract.check_result(value)
        except ValueError as exc:
            if expected: assert str(exc)==expected
            cases.append(dict(name=name,rejected=True,passed=True))
        else:
            raise AssertionError(name)
    # Dedicated venv: SDK stdio sanitizes inherited env; do not rely on PYTHONPATH.
    # The three article files above remain unchanged, as in a learner's normal venv.
    course_python = os.environ['AI_COURSE_PYTHON']
    env = dict(os.environ,PYTHONIOENCODING='utf-8',PYTHONDONTWRITEBYTECODE='1')
    flags = subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0
    client = subprocess.run([course_python,'-u',str((course/filenames[2]).resolve())],env=env,capture_output=True,timeout=60,creationflags=flags)
    (OUT/'stdio-client.stdout.log').write_bytes(client.stdout)
    (OUT/'stdio-client.stderr.log').write_bytes(client.stderr)
    assert client.returncode==0,client.stderr.decode(errors='replace')
    actual = json.loads(client.stdout.decode('utf-8'))
    assert actual['counts']==[{'count':3},{'count':3}]
    assert actual['catalog']==[['configured-A','count_tickets'],['configured-B','count_tickets']]
    assert actual['display_names']==['demo-docs','demo-docs']
    assert actual['protocols']==['2026-07-28','2026-07-28']
    probe = socket.socket()
    try:
        probe.bind(('127.0.0.1',0))
        port = probe.getsockname()[1]
    finally:
        probe.close()
    server_path = (course/filenames[1]).resolve()
    launch = "import os,runpy,sys,site;site.addsitedir(os.environ['AI_CHECK_DEPS']);sys.path.insert(0,str(__import__('pathlib').Path(sys.argv[1]).parent));d=runpy.run_path(sys.argv[1],run_name='http_course');d['server'].run('streamable-http',host='127.0.0.1',port=int(sys.argv[2]))"
    wire = []
    with (OUT/'http-server.log').open('wb') as log:
        # Use the base interpreter for the owned HTTP process, without a venv launcher.
        proc = subprocess.Popen([sys.executable,'-u','-c',launch,str(server_path),str(port)],env=env,stdout=log,stderr=log,creationflags=flags)
        (OUT/'owned-http-runtime.json').write_text(json.dumps(dict(pid=proc.pid,port=port,server=str(server_path)))+'\n',encoding='utf-8')
        try:
            for _ in range(100):
                assert proc.poll() is None,'Owned MCP HTTP process exited'
                try:
                    with socket.create_connection(('127.0.0.1',port),timeout=.1):break
                except OSError:time.sleep(.05)
            else:raise TimeoutError('MCP HTTP startup')
            meta={'io.modelcontextprotocol/protocolVersion':'2026-07-28',
                  'io.modelcontextprotocol/clientInfo':{'name':'b5-article-check','version':'1'},
                  'io.modelcontextprotocol/clientCapabilities':{}}
            for method,request_id in [('notifications/course_probe',None),('ping','course-ping'),('tools/list','course-list')]:
                message = dict(jsonrpc='2.0',method=method,params={'_meta':meta})
                if request_id is not None:message['id']=request_id
                headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream',
                         'MCP-Protocol-Version':'2026-07-28','MCP-Method':method}
                req=Request(f'http://127.0.0.1:{port}/mcp',data=json.dumps(message).encode(),headers=headers,method='POST')
                try:
                    with urlopen(req,timeout=10) as response:status,body=response.status,response.read().decode()
                except HTTPError as exc:status,body=exc.code,exc.read().decode()
                if request_id is None:
                    assert status==202 and not body,(status,body)
                else:
                    parsed=json.loads(body)
                    assert parsed['id']==request_id,(status,body)
                    if method=='ping':
                        assert status==404 and parsed['error']['code']==-32601,(status,body)
                    else:
                        assert status==200 and [tool['name'] for tool in parsed['result']['tools']]==['count_tickets'],(status,body)
                wire.append(dict(request=message,http_status=status,body=body))
        finally:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=10)
    port_closed = False
    for close_attempt in range(50):
        with socket.socket() as closed_probe:
            closed_probe.settimeout(.1)
            if closed_probe.connect_ex(('127.0.0.1',port))!=0:
                port_closed=True
                break
        time.sleep(.1)
    assert port_closed, 'Owned HTTP listener still live after bounded shutdown observation'
    # Observe that SDK stdio contexts left no course server behind on this Windows host.
    env['AI_COURSE_SERVER_PATH']=str(server_path)
    cmd="$mcpCourseServerPath=$env:AI_COURSE_SERVER_PATH; @(Get-CimInstance Win32_Process | Where-Object {$_.Name -match '^python' -and $_.CommandLine -like ('*'+$mcpCourseServerPath+'*')}).ProcessId | ConvertTo-Json -Compress"
    remaining=subprocess.run(['powershell.exe','-NoProfile','-Command',cmd],env=env,capture_output=True,timeout=15,creationflags=flags)
    assert remaining.returncode==0 and not remaining.stdout.strip(),remaining.stdout
    frames=[json.loads(frame) for frame in blocks('mcp-and-agents-cheatsheet','json')]
    assert len(frames)==2 and 'id' not in frames[0] and 'id' in frames[1]
    result=dict(passed=True,python_blocks=rows,boundary_cases=cases,
                actual_mcp_stdio_server_instances=2,stdio=actual,actual_mcp_http_server_instances=1,http_wire=wire,
                mcp_sdk=importlib.metadata.version('mcp'),pydantic=importlib.metadata.version('pydantic'),
                owned_http_process_exited=True,http_port_closed=True,course_stdio_server_processes_remaining=0,
                owned_http_pid=proc.pid,port_shutdown_observations=close_attempt+1,
                source_sha256={f'library/{n}.md':sha(ROOT/f'library/{n}.md') for n in ['tool-loop-worked-example','mcp-and-agents-cheatsheet']},
                helper_sha256=sha(Path(__file__)),course_file_sha256={p.name:sha(p) for p in course.glob('*.py')},
                private_venv_dependency_link_sha256=sha(Path(course_python).parents[1]/'Lib/site-packages/course-private-deps.pth'),
                real_mcp_cancellation_or_external_side_effect_rollback_tested=False,
                oauth_or_remote_identity_or_full_protocol_conformance_tested=False,
                production_database_writes=0,real_model_calls=0,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,python_blocks=len(rows),boundary_cases=len(cases),real_stdio_servers=2,real_http_servers=1,http_messages=len(wire),protocol='2026-07-28')))


if __name__=='__main__':
    main()
