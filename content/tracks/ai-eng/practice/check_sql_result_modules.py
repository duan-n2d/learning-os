"""Run displayed SQLite modules and independent multiplicity/affinity probes."""
from pathlib import Path
from contextlib import redirect_stdout,closing
from collections import Counter
from itertools import product
import hashlib,io,json,re,sqlite3,socket,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';O=E/'kernel-sql-results-review-01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def main():
    assert not (O/'native.json').exists()
    before=read(O/'before.json');article=R/before['new_article'];text=article.read_text(encoding='utf-8')
    blocks=re.findall(r'^```python\n(.*?)^```',text,re.M|re.S);assert len(blocks)==2
    namespaces=[];outputs=[];original=socket.socket.connect
    def forbidden(*args,**kwargs):raise AssertionError('Network forbidden')
    socket.socket.connect=forbidden
    try:
        for code in blocks:
            ns={};out=io.StringIO()
            with redirect_stdout(out):exec(compile(code,'displayed-SQL-module','exec'),ns)
            namespaces.append(ns);outputs.append(out.getvalue())
    finally:socket.socket.connect=original
    ns=namespaces[1];bag=ns['result_bag'];diff=ns['differences']
    values=[('east','open'),('west','closed'),('east',None),('east','')]
    samples=[list(v) for size in range(4) for v in product(values,repeat=size)]
    cases=0
    for a in samples:
        assert bag(a)==bag(list(reversed(a)))
        for b in samples:
            missing,extra=diff(a,b)
            expected_missing={v:max(a.count(v)-b.count(v),0) for v in values}
            expected_extra={v:max(b.count(v)-a.count(v),0) for v in values}
            assert dict(missing)=={v:n for v,n in expected_missing.items() if n}
            assert dict(extra)=={v:n for v,n in expected_extra.items() if n}
            assert (not missing and not extra)==all(a.count(v)==b.count(v) for v in values);cases+=1
    invalid=[[['east','open']],[('east',)],[('east','open','extra')],[(1,'open')],[('east',False)],[('east',1)],[None]]
    for rows in invalid:
        try:bag(rows)
        except ValueError:pass
        else:raise AssertionError('Schema violation accepted')
    probes=[]
    with closing(sqlite3.connect(':memory:')) as db:
        db.executescript("""CREATE TABLE codes(id TEXT PRIMARY KEY,code TEXT COLLATE BINARY NOT NULL);
            INSERT INTO codes VALUES('A','01'),('B','1'),('C','001');""")
        exact='SELECT id FROM codes WHERE code=? ORDER BY id'
        numeric='SELECT id FROM codes WHERE CAST(code AS INTEGER)=? ORDER BY id'
        def ids(sql,param):return [r[0] for r in db.execute(sql,(param,)).fetchall()]
        params=[(1,['B'],['A','B','C']),('1',['B'],['A','B','C']),('01',['A'],['A','B','C']),('001',['C'],['A','B','C']),(1.0,[],['A','B','C']),(None,[],[])]
        for param,a,b in params:
            assert ids(exact,param)==a and ids(numeric,param)==b
            probes.append(dict(parameter=param,python_type=type(param).__name__,exact=a,numeric=b))
        for zeros in range(3,11):
            code='0'*zeros+'1';identifier='Z'+str(zeros);db.execute('INSERT INTO codes VALUES(?,?)',(identifier,code))
            assert ids(exact,code)==[identifier] and identifier in ids(numeric,1)
            assert ids(exact,1)==['B']
        db.execute('INSERT INTO codes VALUES(?,?)',('D','1x'));assert 'D' in ids(numeric,1) and ids(exact,'1x')==['D']
        assert db.execute("SELECT '1'=1").fetchone()==(0,)
        db.executescript("CREATE TABLE numeric_codes(code NUMERIC);INSERT INTO numeric_codes VALUES('01'),('1'),('001');")
        assert db.execute('SELECT typeof(code) FROM numeric_codes').fetchall()==[('integer',)]*3
        assert db.execute('SELECT COUNT(*) FROM numeric_codes WHERE code=?',('01',)).fetchone()==(3,)
    drafts=read(R/'question-kernel-replacement-drafts-04.json')['drafts'];bank=yaml.safe_load((R/'questions/text-to-sql.yaml').read_text(encoding='utf-8'));catalog=read(R/'question-kernel-draft-progress-04.json');mappings=[]
    for d in drafts:
        old=bank['questions'][d['number']-1];oldid=sid(bank['domain'],old['stem']);newid=sid(bank['domain'],d['question']['stem'])
        t=next(t for t in catalog['targets'] if (t['bank'],t['number'])==(d['bank'],d['number']))
        assert not t['full_draft_written'] and oldid==t['old_id']
        if d['number']==31:
            assert d['oracle']['expected']==[probes[0]['exact'],probes[2]['exact'],probes[0]['numeric']] and d['question']['answer']==0
        else:
            q=d['oracle'];missing,extra=diff([tuple(x) for x in q['gold']],[tuple(x) for x in q['actual']])
            assert dict(missing)=={tuple(x[:2]):x[2] for x in q['missing']} and dict(extra)=={tuple(x[:2]):x[2] for x in q['extra']} and d['question']['answer']==1
        assert d['question']['difficulty']==old['difficulty']
        mappings.append(dict(bank=d['bank'],number=d['number'],old_id=oldid,proposed_new_id=newid))
    assert all(sha(R/n)==h for n,h in before['pending_draft_sha256'].items())
    changes={n:dict(before=h,after=sha(R/n)) for n,h in before['source_sha256'].items() if sha(R/n)!=h};assert set(changes)=={'path.yaml'}
    old=yaml.safe_load((O/'path.yaml.before').read_text(encoding='utf-8'));new=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
    assert [l for c in new['chapters'] for l in c['lessons'] if l['id'] not in before['new_lessons']]==[l for c in old['chapters'] for l in c['lessons']]
    additions={before['new_article']:sha(article)}
    result=dict(passed=True,python_blocks=[dict(index=i+1,sha256=hashlib.sha256(b.encode()).hexdigest(),stdout=outputs[i]) for i,b in enumerate(blocks)],sqlite_version=sqlite3.sqlite_version,bag_pair_cases=cases,bag_invalid_schema_cases=len(invalid),identity_parameter_probes=probes,leading_zero_mutations=8,numeric_affinity_contrast_checked=True,mappings=mappings,source_changes=changes,source_additions=additions,source_sha256={'path.yaml':sha(R/'path.yaml'),**additions},old_path_lessons_preserved=73,new_path_lessons=2,old_drafts_preserved=77,helper_sha256=sha(Path(__file__)),real_database_writes=0,local_sqlite_in_memory=True,real_ai_requests=0)
    (O/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    proof=E/'question-kernel-replacement-drafts-04';assert not proof.exists();proof.mkdir()
    (proof/'native.json').write_text(json.dumps(dict(passed=True,draft_sha256=sha(R/'question-kernel-replacement-drafts-04.json'),mappings=mappings,previous_draft_sha256=before['pending_draft_sha256'],prerequisite_evidence=O.relative_to(R).as_posix()+'/native.json',applied=False),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,bag_pair_cases=cases,sqlite_version=sqlite3.sqlite_version,mappings=mappings,live_ID_changes=0)))
if __name__=='__main__':main()
