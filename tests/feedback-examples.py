"""Run the exact released code blocks, including an actual MCP stdio subprocess."""
from pathlib import Path
from contextlib import redirect_stdout
import argparse,hashlib,io,json,os,re,site,socket,subprocess,sys
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    if os.environ.get('AI_CHECK_DEPS'):site.addsitedir(os.environ['AI_CHECK_DEPS'])
    root=Path(__file__).resolve().parents[1]
    manifest=json.loads((root/'docs/releases/2026-12-05-feedback.json').read_text(encoding='utf-8'))
    rows=[];total=0;mcp_blocks=None
    original=socket.socket.connect
    def forbidden(*a,**kw):raise AssertionError('Unexpected network request in local article examples')
    socket.socket.connect=forbidden
    try:
        for name in manifest['source_sha256']:
            raw=(root/name).read_text(encoding='utf-8')
            blocks=re.findall(r'^\x60\x60\x60python\n(.*?)^\x60\x60\x60',raw,re.M|re.S)
            if name.endswith('/mcp-schema-alternatives.md'):
                assert len(blocks)==3;mcp_blocks=blocks;continue
            for i,code in enumerate(blocks):
                ns={'__name__':'__main__'};out=io.StringIO()
                with redirect_stdout(out):exec(compile(code,name+':'+str(i+1),'exec'),ns)
                rows.append(dict(article=name,block=i+1,sha256=hashlib.sha256(code.encode()).hexdigest(),passed=True));total+=1
    finally:socket.socket.connect=original
    assert mcp_blocks is not None
    course=args.output.with_suffix('');course.mkdir(exist_ok=False)
    for name,code in zip(['schema_contract.py','schema_server.py','schema_client.py'],mcp_blocks):
        (course/name).write_text(code,encoding='utf-8')
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONIOENCODING='utf-8')
    if env.get('AI_CHECK_DEPS'):
        boot=course/'bootstrap';boot.mkdir()
        (boot/'sitecustomize.py').write_text("import site,os\nsite.addsitedir(os.environ['AI_CHECK_DEPS'])\n",encoding='utf-8')
        env['PYTHONPATH']=os.pathsep.join([str(boot.resolve()),env['AI_CHECK_DEPS']])
    flags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0
    contract=subprocess.run([sys.executable,str(course/'schema_contract.py')],capture_output=True,text=True,env=env,timeout=20,creationflags=flags)
    assert contract.returncode==0,contract.stderr
    wire=subprocess.run([sys.executable,str(course/'schema_client.py')],capture_output=True,text=True,env=env,timeout=45,creationflags=flags)
    (course/'client.stdout.json').write_text(wire.stdout,encoding='utf-8');(course/'server.stderr.log').write_text(wire.stderr,encoding='utf-8')
    assert wire.returncode==0,wire.stderr
    result=json.loads(wire.stdout);assert result['passed'] and len(result['calls'])==7
    assert [x['business_calls'] for x in result['calls']]==[1,2,2,2,2,2,3]
    for i,code in enumerate(mcp_blocks):rows.append(dict(article='content/tracks/ai-eng/library/mcp-schema-alternatives.md',block=i+1,sha256=hashlib.sha256(code.encode()).hexdigest(),passed=True))
    data=dict(passed=True,displayed_python_blocks=total+3,blocks=rows,real_MCP_stdio=True,MCP_protocol=result['protocol_version'],MCP_requests=7,MCP_rejected=4,real_learner_or_app_database_writes=0,real_model_calls=0)
    args.output.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in data.items() if k!='blocks'}))
if __name__=='__main__':main()
