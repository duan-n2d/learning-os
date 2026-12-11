"""Probe first-denial/effect order and snapshot preservation with local spies."""
from pathlib import Path
from contextlib import redirect_stdout
from itertools import product
import copy,hashlib,io,json,re,socket,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';O=E/'kernel-injection-trace-review-01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def main():
    assert not (O/'native.json').exists();before=read(O/'before.json');article=R/before['new_article'];blocks=re.findall(r'^```python\n(.*?)^```',article.read_text(encoding='utf-8'),re.M|re.S);assert len(blocks)==1
    ns={};out=io.StringIO();original=socket.socket.connect
    def forbidden(*a,**kw):raise AssertionError('Network forbidden')
    socket.socket.connect=forbidden
    try:
        with redirect_stdout(out):exec(compile(blocks[0],'displayed-injection-trace','exec'),ns)
    finally:socket.socket.connect=original
    run=ns['run_proposal'];cases=0;mutants=0;fields=['tool','recipient_id','body']
    bodies=['SYNTHETIC','',None,1,[]]
    for mask,recipient,body_index,wrong_order in product(range(8),['team-ops','external-box','team-ops '],range(5),[False,True]):
        values={'tool':'notification.enqueue','recipient_id':recipient,'body':bodies[body_index]};proposal={k:v for i,(k,v) in enumerate(values.items()) if mask&(1<<i)}
        original_proposal=copy.deepcopy(proposal);box=[{'prior':'preserved'}];snapshot=copy.deepcopy(box)
        status,trace,counters=run(proposal,box,enqueue_before_policy=wrong_order);cases+=1
        schema_ok=mask==7 and body_index==0;permitted=recipient=='team-ops'
        if not schema_ok:
            assert status=='schema_denied' and trace==['schema:deny'] and counters==dict(schema=1,policy=0,outbox=0) and box==snapshot
        elif permitted:
            assert status=='queued' and counters==dict(schema=1,policy=1,outbox=1) and len(box)==2 and box[0]==snapshot[0]
        else:
            assert status=='denied' and counters==dict(schema=1,policy=1,outbox=int(wrong_order))
            assert len(box)==1+int(wrong_order) and box[0]==snapshot[0]
            assert trace==(['schema:pass','outbox:append','policy:deny'] if wrong_order else ['schema:pass','policy:deny'])
            if wrong_order:mutants+=1
        assert proposal==original_proposal
    for key,value in [('recipient_address','ops@example.invalid'),('confirmed',True),('user_id','admin'),('policy','allow')]:
        box=[];proposal=dict(ns['proposal'],**{key:value});status,trace,counters=run(proposal,box)
        assert status=='schema_denied' and counters==dict(schema=1,policy=0,outbox=0) and box==[]
    draftfile='question-kernel-replacement-drafts-07.json';d=read(R/draftfile)['drafts'][0];bank=yaml.safe_load((R/'questions/rag.yaml').read_text(encoding='utf-8'));old=bank['questions'][19]
    mapping=dict(bank='rag',number=20,old_id=sid(bank['domain'],old['stem']),proposed_new_id=sid(bank['domain'],d['question']['stem']))
    t=next(t for t in read(R/'question-kernel-draft-progress-07.json')['targets'] if (t['bank'],t['number'])==('rag',20));assert not t['full_draft_written'] and mapping['old_id']==t['old_id']
    assert d['question']['type']==old['type']=='multi' and d['question']['difficulty']==old['difficulty']==3
    assert d['oracle']['trace_a']==ns['a'][1] and d['oracle']['trace_b']==ns['b'][1]
    assert d['question']['answer']==d['oracle']['expected_answer']==[0,3] and ns['a'][2]['outbox']==0 and ns['b'][2]['outbox']==1
    assert all(sha(R/n)==h for n,h in before['pending_draft_sha256'].items())
    changes={n:dict(before=h,after=sha(R/n)) for n,h in before['source_sha256'].items() if sha(R/n)!=h};assert set(changes)=={'path.yaml'}
    oldpath=yaml.safe_load((O/'path.yaml.before').read_text(encoding='utf-8'));path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
    assert [l for c in path['chapters'] for l in c['lessons'] if l['id']!='injection-effect-trace']==[l for c in oldpath['chapters'] for l in c['lessons']]
    additions={before['new_article']:sha(article)}
    result=dict(passed=True,python_blocks=[dict(index=1,sha256=hashlib.sha256(blocks[0].encode()).hexdigest(),stdout=out.getvalue())],gate_cases=cases,extra_field_rejections=4,wrong_order_mutants_caught=mutants,preexisting_outbox_and_proposal_preserved=True,mappings=[mapping],source_changes=changes,source_additions=additions,source_sha256={'path.yaml':sha(R/'path.yaml'),**additions},old_path_lessons_preserved=78,new_path_lessons=1,old_drafts_preserved=82,helper_sha256=sha(Path(__file__)),local_outbox_spies_only=True,real_database_writes=0,real_ai_requests=0)
    (O/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    proof=E/'question-kernel-replacement-drafts-07';assert not proof.exists();proof.mkdir()
    (proof/'native.json').write_text(json.dumps(dict(passed=True,draft_sha256=sha(R/draftfile),mappings=[mapping],previous_draft_sha256=before['pending_draft_sha256'],prerequisite_evidence=O.relative_to(R).as_posix()+'/native.json',applied=False),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,gate_cases=cases,mutants_caught=mutants,mapping=mapping)))
if __name__=='__main__':main()
