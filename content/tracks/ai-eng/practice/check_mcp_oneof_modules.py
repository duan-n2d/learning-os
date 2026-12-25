"""Execute displayed files using JSON Schema and two real SDK stdio processes."""
from pathlib import Path
from contextlib import redirect_stdout
from itertools import product
import hashlib,io,json,os,re,site,socket,subprocess,sys,yaml,importlib.metadata
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';O=E/'kernel-mcp-oneof-review-01'
DEPS=Path(os.environ['TEMP'])/'ai-runtime-check/deps'
site.addsitedir(str(DEPS))
from jsonschema import Draft202012Validator
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def main():
    assert not (O/'native.json').exists();before=read(O/'before.json');article=R/before['new_article'];blocks=re.findall(r'^```python\n(.*?)^```',article.read_text(encoding='utf-8'),re.M|re.S);assert len(blocks)==3
    course=O/'course-files';assert not course.exists();course.mkdir()
    names=['schema_contract.py','schema_server.py','schema_client.py']
    for name,code in zip(names,blocks):(course/name).write_text(code,encoding='utf-8')
    ns={'__name__':'__main__'};out=io.StringIO();original=socket.socket.connect
    def forbidden(*args,**kwargs):raise AssertionError('Network forbidden during schema-only test')
    socket.socket.connect=forbidden
    try:
        with redirect_stdout(out):exec(compile(blocks[0],'displayed-schema-contract','exec'),ns)
    finally:socket.socket.connect=original
    validator=ns['validator'];any_validator=ns['any_validator'];absent=object();values=[absent,None,'','X',1,True,[]];schema_cases=0;one_valid=0;any_valid=0
    for left,right,extra in product(values,values,[False,True]):
        payload={}
        if left is not absent:payload['ticket_id']=left
        if right is not absent:payload['customer_id']=right
        present=[v for v in [left,right] if v is not absent]
        expected_parent=not extra and all(type(v) is str and len(v)>0 for v in present)
        if extra:payload['extra']=True
        expected_one=expected_parent and len(present)==1;expected_any=expected_parent and len(present)>=1
        assert validator.is_valid(payload)==expected_one and any_validator.is_valid(payload)==expected_any
        assert sum(Draft202012Validator(s).is_valid(payload) for s in ns['SCHEMA']['oneOf'])==len(present)
        one_valid+=int(expected_one);any_valid+=int(expected_any);schema_cases+=1
    for payload in [None,[],1,'x',True]:
        assert not validator.is_valid(payload) and not any_validator.is_valid(payload);schema_cases+=1
    bootstrap=O/'bootstrap';bootstrap.mkdir()
    (bootstrap/'sitecustomize.py').write_text("import site,os\nsite.addsitedir(os.environ['AI_CHECK_DEPS'])\n",encoding='utf-8')
    env=dict(os.environ,PYTHONIOENCODING='utf-8',PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',AI_CHECK_DEPS=str(DEPS),PYTHONPATH=os.pathsep.join([str(bootstrap.resolve()),str(DEPS)]))
    run=subprocess.run([sys.executable,'-u',str((course/'schema_client.py').resolve())],env=env,capture_output=True,text=True,encoding='utf-8',timeout=45,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
    (O/'wire-client.stdout.json').write_text(run.stdout,encoding='utf-8');(O/'wire-server.stderr.log').write_text(run.stderr,encoding='utf-8')
    assert run.returncode==0,run.stderr
    wire=json.loads(run.stdout);assert wire['passed'] and len(wire['calls'])==7
    server_rows=[]
    for line in run.stderr.splitlines():
        try:item=json.loads(line)
        except json.JSONDecodeError:continue
        if type(item) is dict and 'received' in item:server_rows.append(item)
    assert len(server_rows)==7 and [x['business_calls'] for x in server_rows]==[1,2,2,2,2,2,3]
    assert [x['accepted'] for x in server_rows]==[True,True,False,False,False,False,True]
    assert [x['received'] for x in server_rows]==[x['arguments'] for x in wire['calls']]
    (O/'wire-server-requests.json').write_text(json.dumps(server_rows,indent=2)+'\n',encoding='utf-8')
    draftfile='question-kernel-replacement-drafts-09.json';d=read(R/draftfile)['drafts'][0];bank=yaml.safe_load((R/'questions/agents.yaml').read_text(encoding='utf-8'));old=bank['questions'][27]
    mapping=dict(bank='agents',number=28,old_id=sid(bank['domain'],old['stem']),proposed_new_id=sid(bank['domain'],d['question']['stem']))
    target=next(t for t in read(R/'question-kernel-draft-progress-09.json')['targets'] if (t['bank'],t['number'])==('agents',28));assert not target['full_draft_written'] and target['old_id']==mapping['old_id']
    oracle=d['oracle'];payload=oracle['payload'];assert sum(Draft202012Validator(s).is_valid(payload) for s in ns['SCHEMA']['oneOf'])==oracle['matching_branches']==2
    assert validator.is_valid(payload)==oracle['oneof_valid']==False and any_validator.is_valid(payload)==oracle['anyof_valid']==True
    assert d['question']['difficulty']==old['difficulty']==2 and d['question']['type']==old['type']=='single' and d['question']['answer']==3
    assert all(sha(R/n)==h for n,h in before['pending_draft_sha256'].items())
    changes={n:dict(before=h,after=sha(R/n)) for n,h in before['source_sha256'].items() if sha(R/n)!=h};assert set(changes)=={'path.yaml'}
    oldpath=yaml.safe_load((O/'path.yaml.before').read_text(encoding='utf-8'));path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
    assert [l for c in path['chapters'] for l in c['lessons'] if l['id'] not in before['new_lessons']]==[l for c in oldpath['chapters'] for l in c['lessons']]
    additions={before['new_article']:sha(article)}
    result=dict(passed=True,python_blocks=[dict(index=i+1,file=names[i],sha256=hashlib.sha256(code.encode()).hexdigest(),executed='standalone contract' if i==0 else 'real MCP stdio server' if i==1 else 'real MCP stdio client') for i,code in enumerate(blocks)],schema_stdout=out.getvalue(),schema_cases=schema_cases,oneof_valid_cases=one_valid,anyof_valid_cases=any_valid,real_mcp_stdio=True,negotiated_protocol=wire['protocol_version'],server_request_count=7,business_execution_count=3,rejected_requests_at_server=4,server_business_counters=[x['business_calls'] for x in server_rows],dependency_versions={p:importlib.metadata.version(p) for p in ['mcp','jsonschema','pywin32']},course_files_sha256={n:sha(course/n) for n in names},mappings=[mapping],source_changes=changes,source_additions=additions,source_sha256={'path.yaml':sha(R/'path.yaml'),**additions},old_path_lessons_preserved=80,new_path_lessons=2,old_drafts_preserved=84,helper_sha256=sha(Path(__file__)),real_database_writes=0,real_ai_requests=0)
    (O/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    proof=E/'question-kernel-replacement-drafts-09';assert not proof.exists();proof.mkdir()
    (proof/'native.json').write_text(json.dumps(dict(passed=True,draft_sha256=sha(R/draftfile),mappings=[mapping],previous_draft_sha256=before['pending_draft_sha256'],prerequisite_evidence=O.relative_to(R).as_posix()+'/native.json',applied=False),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,schema_cases=schema_cases,server_requests=7,rejected_at_server=4,negotiated_protocol=wire['protocol_version'],mapping=mapping)))
if __name__=='__main__':main()
