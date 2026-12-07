"""Run the three displayed blocks, Python delivery cases and shared CDC oracle."""
from pathlib import Path
from contextlib import redirect_stdout,closing
from itertools import permutations
import copy,hashlib,io,json,re,socket,sys,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';O=E/'kernel-rag-replay-review-01';REPO=R.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def main():
    assert not (O/'native.json').exists()
    before=read(O/'before.json');article=R/'library/ingestion-acl-freshness.md';text=article.read_text(encoding='utf-8');blocks=re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)
    oldblocks=re.findall(r'^```python\n(.*?)^```',(O/'ingestion-acl-freshness.before.md').read_text(encoding='utf-8'),re.M|re.S)
    assert len(blocks)==3 and [blocks[0],blocks[2]]==oldblocks
    spaces=[];outputs=[];original=socket.socket.connect
    def forbidden(*args,**kwargs):raise AssertionError('Network forbidden')
    socket.socket.connect=forbidden
    try:
        for code in blocks:
            ns={};out=io.StringIO()
            with redirect_stdout(out):exec(compile(code,'displayed-RAG-replay-module','exec'),ns)
            spaces.append(ns);outputs.append(out.getvalue())
    finally:socket.socket.connect=original
    ns=spaces[1];apply=ns['apply_event'];visible=ns['visible_chunks'];events=ns['events'];indexed=ns['indexed'];deliveries=0
    for p in permutations(range(3)):
        for replay in [None,0,1,2,3,4,5]:
            order=list(p)
            if replay is not None:
                idx=replay%3
                if replay<3:order.insert(0,idx)
                else:order.append(idx)
            latest,seen={},{};received=[]
            for idx in order:
                latest,seen,status=apply(latest,seen,events[idx]);received.append(idx);highest=max(received)
                assert latest['refund']==events[highest][1:]
                assert len(seen)==len(set(received))
                assert visible('refund',latest,indexed)==([] if highest==2 else [events[highest][3][0]])
            assert latest=={'refund':(3,'delete',())};deliveries+=1
    latest,seen={},{}
    for event in events:latest,seen,_=apply(latest,seen,event)
    snapshot=copy.deepcopy((latest,seen));conflicts=0
    for version in [1,2,3]:
        for op,chunks in [('upsert',('different',)),('delete',())]:
            if (op,chunks)==(events[version-1][2],events[version-1][3]):continue
            try:apply(latest,seen,('refund',version,op,chunks))
            except ValueError:assert (latest,seen)==snapshot;conflicts+=1
            else:raise AssertionError('Conflict accepted')
    invalid=[('refund',True,'delete',()),('refund',0,'delete',()),(' refund',1,'delete',()),('refund',1,'upsert',()),('refund',1,'delete',('r',)),('refund',1,'upsert',['r']),('refund',1,'upsert',('r','r'))]
    for event in invalid:
        try:apply(latest,seen,event)
        except ValueError:assert (latest,seen)==snapshot
        else:raise AssertionError('Invalid event accepted')
    live,ledger,_=apply({}, {},events[1]);mixed=indexed+[('rogue','refund',2),('r2','other',2),('r2','refund',1)]
    assert visible('refund',live,mixed)==['r2'] and visible('unknown',live,mixed)==[]
    other,_,_=apply(live,ledger,('other',2,'upsert',('r2',)));assert other['refund']==live['refund'] and len(other)==2
    # Reuse data-eng's implementation as a second version-order oracle, without editing it.
    for n,h in before['external_repo_sha256'].items():assert sha(REPO/n)==h
    sys.path.insert(0,str(REPO/'content/tracks/data-eng/practice'));import b3_cdc
    assert Path(b3_cdc.__file__).resolve()==(REPO/'content/tracks/data-eng/practice/b3_cdc.py').resolve()
    shared_cases=0
    for order in permutations(range(3)):
        with closing(b3_cdc.prepare()) as db:
            db.execute('BEGIN')
            db.execute("UPDATE source_orders SET amount_cents=2100 WHERE order_id='O003'")
            db.execute("UPDATE source_orders SET amount_cents=2200 WHERE order_id='O003'")
            db.execute("DELETE FROM source_orders WHERE order_id='O003'")
            db.execute('COMMIT')
            names=['seq','op','order_id','customer_id','event_time','amount_cents','status']
            changes=[dict(zip(names,row)) for row in db.execute('SELECT * FROM change_log ORDER BY seq')]
            assert len(changes)==3 and [x['seq'] for x in changes]==[1,2,3]
            b3_cdc.apply_events(db,[changes[i] for i in order]);b3_cdc.apply_events(db,[changes[2]])
            assert db.execute("SELECT source_seq,is_deleted,amount_cents FROM mirror_orders WHERE order_id='O003'").fetchone()==(3,1,None)
            shared_cases+=1
    draftfile='question-kernel-replacement-drafts-06.json';draft=read(R/draftfile)['drafts'][0];bank=yaml.safe_load((R/'questions/rag.yaml').read_text(encoding='utf-8'));old=bank['questions'][25]
    mapping=dict(bank='rag',number=26,old_id=sid(bank['domain'],old['stem']),proposed_new_id=sid(bank['domain'],draft['question']['stem']))
    target=next(t for t in read(R/'question-kernel-draft-progress-06.json')['targets'] if (t['bank'],t['number'])==('rag',26));assert not target['full_draft_written'] and mapping['old_id']==target['old_id']
    assert old['difficulty']==draft['old_difficulty']==1 and draft['question']['difficulty']==draft['proposed_difficulty']==2
    assert draft['difficulty_change_requires_approval'] and draft['question']['answer']==0
    assert draft['oracle']['statuses']==ns['statuses'] and draft['oracle']['visible_chunks']==visible('refund',ns['latest'],ns['indexed'])
    assert all(sha(R/n)==h for n,h in before['pending_draft_sha256'].items())
    changes={n:dict(before=h,after=sha(R/n)) for n,h in before['source_sha256'].items() if sha(R/n)!=h};assert set(changes)=={'path.yaml','library/ingestion-acl-freshness.md'}
    oldpath=yaml.safe_load((O/'path.yaml.before').read_text(encoding='utf-8'));path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
    assert [l for c in path['chapters'] for l in c['lessons'] if l['id']!='rag-version-replay']==[l for c in oldpath['chapters'] for l in c['lessons']]
    result=dict(passed=True,python_blocks=[dict(index=i+1,sha256=hashlib.sha256(b.encode()).hexdigest(),stdout=outputs[i]) for i,b in enumerate(blocks)],preserved_existing_python_blocks=2,new_python_blocks=1,delivery_cases=deliveries,conflict_cases=conflicts,invalid_event_cases=len(invalid),shared_CDC_permutations=shared_cases,shared_code_sha256=before['external_repo_sha256'],mappings=[mapping],source_changes=changes,source_sha256={n:sha(R/n) for n in changes},old_path_lessons_preserved=77,new_path_lessons=1,old_drafts_preserved=81,helper_sha256=sha(Path(__file__)),real_database_writes=0,shared_SQLite_in_memory=True,real_ai_requests=0)
    (O/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    proof=E/'question-kernel-replacement-drafts-06';assert not proof.exists();proof.mkdir()
    (proof/'native.json').write_text(json.dumps(dict(passed=True,draft_sha256=sha(R/draftfile),mappings=[mapping],previous_draft_sha256=before['pending_draft_sha256'],prerequisite_evidence=O.relative_to(R).as_posix()+'/native.json',applied=False),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,delivery_cases=deliveries,conflict_cases=conflicts,shared_CDC_cases=shared_cases,mapping=mapping)))
if __name__=='__main__':main()
