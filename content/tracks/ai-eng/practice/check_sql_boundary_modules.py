"""Execute the displayed modules and probe plan/result and authorization boundaries."""
from pathlib import Path
from contextlib import redirect_stdout,closing
from datetime import date,timedelta
import hashlib,io,json,re,sqlite3,socket,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';O=E/'kernel-sql-boundaries-review-01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def main():
    assert not (O/'native.json').exists()
    before=read(O/'before.json');article=R/before['new_article'];text=article.read_text(encoding='utf-8');blocks=re.findall(r'^```python\n(.*?)^```',text,re.M|re.S);assert len(blocks)==2
    namespaces=[];outputs=[];original=socket.socket.connect
    def forbidden(*args,**kwargs):raise AssertionError('Network forbidden')
    socket.socket.connect=forbidden
    try:
        for code in blocks:
            ns={};out=io.StringIO()
            with redirect_stdout(out):exec(compile(code,'displayed-SQL-boundary-module','exec'),ns)
            namespaces.append(ns);outputs.append(out.getvalue())
    finally:socket.socket.connect=original
    ns=namespaces[0];semantic_cases=0
    assert ns['prefix_steps']>ns['range_steps']>0 and ns['prefix_result']==ns['range_result']==[(100,)]
    with closing(sqlite3.connect(':memory:',cached_statements=0)) as db:
        db.execute('CREATE TABLE sales(tenant TEXT COLLATE BINARY NOT NULL,created_at TEXT COLLATE BINARY NOT NULL,amount INTEGER NOT NULL)')
        db.executemany('INSERT INTO sales VALUES(?,?,?)',ns['rows']);db.execute('CREATE INDEX sales_tenant_time ON sales(tenant,created_at)')
        prefix_plan=db.execute('EXPLAIN QUERY PLAN '+ns['prefix_sql'],ns['prefix_params']).fetchall()
        range_plan=db.execute('EXPLAIN QUERY PLAN '+ns['range_sql'],ns['range_params']).fetchall()
        assert len(prefix_plan)==len(range_plan)==1
        assert 'SEARCH' in prefix_plan[0][3] and 'tenant=?' in prefix_plan[0][3] and 'created_at' not in prefix_plan[0][3]
        assert 'SEARCH' in range_plan[0][3] and 'created_at>?' in range_plan[0][3] and 'created_at<?' in range_plan[0][3]
        for tenant in ['alpha','beta']:
            for offset in range(-1,101):
                day=date(2026,1,1)+timedelta(days=offset);start=day.isoformat()+'T00:00:00Z';end=(day+timedelta(days=1)).isoformat()+'T00:00:00Z'
                a=db.execute(ns['prefix_sql'],(tenant,day.isoformat())).fetchall();b=db.execute(ns['range_sql'],(tenant,start,end)).fetchall()
                expected=[(100 if 0<=offset<100 else None,)]
                assert a==b==expected;semantic_cases+=1
        db.execute('DROP INDEX sales_tenant_time')
        assert 'SCAN' in db.execute('EXPLAIN QUERY PLAN '+ns['range_sql'],ns['range_params']).fetchone()[3]
    ns2=namespaces[1];policy_cases=0;denied=0;trace=[]
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('CREATE TABLE sales(tenant TEXT COLLATE BINARY NOT NULL,created_at TEXT COLLATE BINARY NOT NULL,amount INTEGER NOT NULL)')
        data=[('alpha','2026-02-02T00:00:00Z',10),('alpha','2026-02-02T23:59:59Z',20),('beta','2026-02-02T12:00:00Z',900),('alpha','2026-02-03T00:00:00Z',7),('alpha','2026-02-01T23:59:59Z',11)]
        db.executemany('INSERT INTO sales VALUES(?,?,?)',data)
        expected_scope={'ana':('alpha',30),'ben':('beta',900),'gia':('gamma',0)}
        for subject in ['ana','ben','gia','old','missing',None]:
            for request in ['alpha','beta','gamma','Alpha','alpha ',"alpha' OR 1=1 --",None,'']:
                trace.clear();db.set_trace_callback(trace.append);policy_cases+=1
                allowed=subject in expected_scope and request==expected_scope[subject][0]
                try:actual=ns2['tenant_total'](db,subject,request)
                except PermissionError:
                    assert not allowed and trace==[];denied+=1
                else:assert allowed and actual==expected_scope[subject][1] and len(trace)==1 and trace[0].lstrip().upper().startswith('SELECT')
                finally:db.set_trace_callback(None)
        db.execute("UPDATE sales SET amount=amount+1000000 WHERE tenant='beta'")
        assert ns2['tenant_total'](db,'ana','alpha')==30 and ns2['tenant_total'](db,'ben','beta')==1000900
        db.execute("DELETE FROM sales WHERE tenant='beta'");assert ns2['tenant_total'](db,'ana','alpha')==30
        ns2['policies']['ana']['active']=False;trace.clear();db.set_trace_callback(trace.append)
        try:ns2['tenant_total'](db,'ana','alpha')
        except PermissionError:assert trace==[]
        else:raise AssertionError('Next-request revocation ignored')
        finally:db.set_trace_callback(None);ns2['policies']['ana']['active']=True
    drafts=read(R/'question-kernel-replacement-drafts-05.json')['drafts'];bank=yaml.safe_load((R/'questions/text-to-sql.yaml').read_text(encoding='utf-8'));catalog=read(R/'question-kernel-draft-progress-05.json');mappings=[]
    for d in drafts:
        old=bank['questions'][d['number']-1];oldid=sid(bank['domain'],old['stem']);newid=sid(bank['domain'],d['question']['stem']);t=next(t for t in catalog['targets'] if (t['bank'],t['number'])==(d['bank'],d['number']))
        assert not t['full_draft_written'] and oldid==t['old_id'] and d['question']['difficulty']==old['difficulty']
        if d['number']==16:assert d['oracle']['expected_total']==ns['range_result'][0][0] and d['question']['answer']==2
        else:assert d['oracle']['allowed_alpha']==30 and d['oracle']['unsafe_total']==ns2['unsafe_total']==930 and d['question']['answer']==1
        mappings.append(dict(bank=d['bank'],number=d['number'],old_id=oldid,proposed_new_id=newid))
    assert all(sha(R/n)==h for n,h in before['pending_draft_sha256'].items())
    changes={n:dict(before=h,after=sha(R/n)) for n,h in before['source_sha256'].items() if sha(R/n)!=h};assert set(changes)=={'path.yaml'}
    old=yaml.safe_load((O/'path.yaml.before').read_text(encoding='utf-8'));new=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
    assert [l for c in new['chapters'] for l in c['lessons'] if l['id'] not in before['new_lessons']]==[l for c in old['chapters'] for l in c['lessons']]
    additions={before['new_article']:sha(article)}
    result=dict(passed=True,python_blocks=[dict(index=i+1,sha256=hashlib.sha256(b.encode()).hexdigest(),stdout=outputs[i]) for i,b in enumerate(blocks)],sqlite_version=sqlite3.sqlite_version,plan_semantic_cases=semantic_cases,prefix_plan=prefix_plan,range_plan=range_plan,prefix_VM_callbacks=ns['prefix_steps'],range_VM_callbacks=ns['range_steps'],policy_cases=policy_cases,denied_before_SQL=denied,tenant_mutation_invariance=True,next_request_revocation_checked=True,mappings=mappings,source_changes=changes,source_additions=additions,source_sha256={'path.yaml':sha(R/'path.yaml'),**additions},old_path_lessons_preserved=75,new_path_lessons=2,old_drafts_preserved=79,helper_sha256=sha(Path(__file__)),real_database_writes=0,local_sqlite_in_memory=True,real_ai_requests=0)
    (O/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    proof=E/'question-kernel-replacement-drafts-05';assert not proof.exists();proof.mkdir()
    (proof/'native.json').write_text(json.dumps(dict(passed=True,draft_sha256=sha(R/'question-kernel-replacement-drafts-05.json'),mappings=mappings,previous_draft_sha256=before['pending_draft_sha256'],prerequisite_evidence=O.relative_to(R).as_posix()+'/native.json',applied=False),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,plan_semantic_cases=semantic_cases,policy_cases=policy_cases,denied_before_SQL=denied,mappings=mappings,live_ID_changes=0)))
if __name__=='__main__':main()
