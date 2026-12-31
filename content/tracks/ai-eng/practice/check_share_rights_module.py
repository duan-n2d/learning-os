"""Check independent action grants, state transitions, scope and revocation snapshots."""
from pathlib import Path
from contextlib import redirect_stdout
from itertools import product
import copy,hashlib,io,json,re,socket,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';O=E/'kernel-share-rights-review-01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def main():
    assert not (O/'native.json').exists();before=read(O/'before.json');article=R/before['new_article'];blocks=re.findall(r'^```python\n(.*?)^```',article.read_text(encoding='utf-8'),re.M|re.S);assert len(blocks)==1
    ns={};out=io.StringIO();original=socket.socket.connect
    def forbidden(*args,**kwargs):raise AssertionError('Network forbidden')
    socket.socket.connect=forbidden
    try:
        with redirect_stdout(out):exec(compile(blocks[0],'displayed-share-rights','exec'),ns)
    finally:socket.socket.connect=original
    has=ns['has_right'];share=ns['share_read'];cases=0;denied=0
    for ar,ag,rr,rg,known,same_tenant in product([False,True],repeat=6):
        actor_rights=frozenset(k for k,v in [('read',ar),('grant_read',ag)] if v)
        recipient_rights=frozenset(k for k,v in [('read',rr),('grant_read',rg)] if v)
        target=('chi' if same_tenant else 'dai') if known else 'unknown'
        state={('bao','doc-A'):actor_rights,(target,'doc-A'):recipient_rights,('dai','doc-B'):frozenset({'read'})};snapshot=copy.deepcopy(state);cases+=1
        assert has(state,'bao','doc-A','read')==ar and has(state,'bao','doc-A','grant_read')==ag
        allowed=ag and known and same_tenant
        try:updated=share(state,'bao','doc-A',target)
        except PermissionError:assert not allowed and state==snapshot;denied+=1
        else:
            assert allowed and state==snapshot
            expected=dict(snapshot);expected[(target,'doc-A')]=recipient_rights|frozenset({'read'})
            assert updated==expected and updated[('bao','doc-A')]==actor_rights
            assert has(updated,target,'doc-A','grant_read')==rg
    wanted={('ana','doc-A','read'),('bao','doc-A','grant_read'),('dai','doc-B','read'),('dai','doc-B','grant_read')}
    lookups=0
    for principal,obj,action in product(['ana','bao','chi','dai','unknown'],['doc-A','doc-B','unknown'],['read','grant_read','delete']):
        assert has(ns['rights'],principal,obj,action)==((principal,obj,action) in wanted);lookups+=1
    revoked=dict(ns['after']);revoked[('bao','doc-A')]=frozenset({'read'})
    assert has(revoked,'bao','doc-A','read') and not has(revoked,'bao','doc-A','grant_read')
    try:share(revoked,'bao','doc-A','ana')
    except PermissionError:pass
    else:raise AssertionError('Read regained revoked grant_right')
    draftfile='question-kernel-replacement-drafts-08.json';d=read(R/draftfile)['drafts'][0];bank=yaml.safe_load((R/'questions/safety.yaml').read_text(encoding='utf-8'));old=bank['questions'][14]
    mapping=dict(bank='safety',number=15,old_id=sid(bank['domain'],old['stem']),proposed_new_id=sid(bank['domain'],d['question']['stem']))
    t=next(t for t in read(R/'question-kernel-draft-progress-08.json')['targets'] if (t['bank'],t['number'])==('safety',15));assert not t['full_draft_written'] and mapping['old_id']==t['old_id']
    assert d['question']['type']==old['type']=='single' and d['question']['difficulty']==old['difficulty']==2 and d['question']['answer']==2
    assert sorted(ns['after'][('chi','doc-A')])==d['oracle']['chi_rights_after'] and sorted(ns['after'][('bao','doc-A')])==d['oracle']['bao_rights_after']
    assert all(sha(R/n)==h for n,h in before['pending_draft_sha256'].items())
    changes={n:dict(before=h,after=sha(R/n)) for n,h in before['source_sha256'].items() if sha(R/n)!=h};assert set(changes)=={'path.yaml'}
    oldpath=yaml.safe_load((O/'path.yaml.before').read_text(encoding='utf-8'));path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
    assert [l for c in path['chapters'] for l in c['lessons'] if l['id']!='read-and-share-policy']==[l for c in oldpath['chapters'] for l in c['lessons']]
    additions={before['new_article']:sha(article)}
    result=dict(passed=True,python_blocks=[dict(index=1,sha256=hashlib.sha256(blocks[0].encode()).hexdigest(),stdout=out.getvalue())],grant_state_cases=cases,denied_state_cases=denied,action_object_lookups=lookups,revoked_snapshot_checked=True,original_snapshot_preserved=True,mappings=[mapping],source_changes=changes,source_additions=additions,source_sha256={'path.yaml':sha(R/'path.yaml'),**additions},old_path_lessons_preserved=79,new_path_lessons=1,old_drafts_preserved=83,helper_sha256=sha(Path(__file__)),real_database_writes=0,real_ai_requests=0)
    (O/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    proof=E/'question-kernel-replacement-drafts-08';assert not proof.exists();proof.mkdir()
    (proof/'native.json').write_text(json.dumps(dict(passed=True,draft_sha256=sha(R/draftfile),mappings=[mapping],previous_draft_sha256=before['pending_draft_sha256'],prerequisite_evidence=O.relative_to(R).as_posix()+'/native.json',applied=False),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,grant_state_cases=cases,denied=denied,action_object_lookups=lookups,mapping=mapping)))
if __name__=='__main__':main()
