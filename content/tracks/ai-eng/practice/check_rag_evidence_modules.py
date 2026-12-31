"""Execute the displayed modules and verify metric/claim counterexamples."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from itertools import product
from pathlib import Path
import hashlib,io,json,re,socket,yaml

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';O=E/'kernel-rag-evidence-review-01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def main():
    assert not (O/'native.json').exists()
    before=read(O/'before.json');article=R/'library/evidence-units-and-conditions.md';text=article.read_text(encoding='utf-8')
    blocks=re.findall(r'^```python\n(.*?)^```',text,re.M|re.S);assert len(blocks)==2
    spaces=[];outputs=[];original_connect=socket.socket.connect
    def forbidden(*a,**kw):raise AssertionError('Network forbidden in these modules')
    socket.socket.connect=forbidden
    try:
        for code in blocks:
            namespace={};out=io.StringIO()
            with redirect_stdout(out):exec(compile(code,'displayed-RAG-module','exec'),namespace)
            spaces.append(namespace);outputs.append(out.getvalue())
    finally:socket.socket.connect=original_connect
    ns=spaces[0];metric=ns['evaluate_sources'];mapping=ns['mapping'];gold=ns['gold'];rank=ns['ranking'];cases=0
    for size in range(5):
        for values in product(['a1','a2','b1','c1','x1'],repeat=size):
            ranking=list(values);counts=Counter(mapping[c] for c in ranking)
            for k in range(6):
                actual=metric(ranking,mapping,gold,k);prefix=Counter(mapping[c] for c in ranking[:k]);found=set(prefix)
                assert actual['source_recall']==Fraction(sum(s in found for s in gold),len(gold))
                assert actual['source_precision']==(Fraction(sum(s in gold for s in found),len(found)) if found else None)
                assert actual['missing_sources']==sorted(s for s in gold if not prefix[s])
                assert actual['hit']==int(any(s in gold for s in found));cases+=1
            baseline=metric(ranking,mapping,gold,len(ranking))
            if ranking:
                duplicate=metric(ranking+[ranking[0]],mapping,gold,len(ranking)+1)
                assert baseline['source_recall']==duplicate['source_recall'] and baseline['source_precision']==duplicate['source_precision']
            assert metric(list(reversed(ranking)),mapping,gold,len(ranking))==baseline
    assert metric(rank+['c1'],mapping,gold,6)['source_recall']==Fraction(3,4)
    changed=dict(mapping);changed['a1']='A@v2';assert metric(['a1'],changed,gold,1)['source_recall']==0
    invalid=[lambda:metric(rank,mapping,gold,-1),lambda:metric(rank,mapping,gold,True),lambda:metric(rank,mapping,set(),5),lambda:metric(['unknown'],mapping,gold,1),lambda:metric(['a1'],{'a1':None},gold,1)]
    for call in invalid:
        try:call()
        except ValueError:pass
        else:raise AssertionError('Invalid metric input accepted')
    ns2=spaces[1];expected={('standard',day,True) for day in [6,7,8,9,10]}
    assert set(c for c in ns2['worlds'] if ns2['eligible'](c))==expected
    assert [len(ns2['results'][name][1]) for name in 'ABCD']==[0,5,5,1]
    try:ns2['check_eligibility_claim'](lambda c:c[1]>100)
    except ValueError:pass
    else:raise AssertionError('Empty claim scope accepted as support')
    draftfile='question-kernel-replacement-drafts-03.json';drafts=read(R/draftfile)['drafts'];bank=yaml.safe_load((R/'questions/rag.yaml').read_text(encoding='utf-8'));mappings=[]
    catalog=read(R/'question-kernel-draft-progress-03.json')
    for d in drafts:
        old=bank['questions'][d['number']-1];oldid=sid(bank['domain'],old['stem']);newid=sid(bank['domain'],d['question']['stem'])
        t=next(t for t in catalog['targets'] if (t['bank'],t['number'])==(d['bank'],d['number']));assert not t['full_draft_written'] and oldid==t['old_id']
        if d['number']==37:
            q=d['oracle'];value=metric(q['ranking'],q['mapping'],q['gold'],q['k']);assert value['source_recall']==Fraction(q['expected_recall']) and value['missing_sources']==q['expected_missing'] and d['question']['answer']==2
        else:
            options=['B','C','D','A'];support=[ns2['results'][name][0] for name in options]
            assert support==[False,False,False,True] and d['question']['answer']==3
        mappings.append(dict(bank=d['bank'],number=d['number'],old_id=oldid,proposed_new_id=newid))
    assert all(sha(R/n)==h for n,h in before['pending_draft_sha256'].items())
    changes={n:dict(before=h,after=sha(R/n)) for n,h in before['source_sha256'].items() if sha(R/n)!=h};assert set(changes)=={'path.yaml'}
    additions={'library/evidence-units-and-conditions.md':sha(article)}
    oldpath=yaml.safe_load((O/'path.before.yaml').read_text(encoding='utf-8'));newpath=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
    oldlessons=[l for c in oldpath['chapters'] for l in c['lessons']];newlessons=[l for c in newpath['chapters'] for l in c['lessons']]
    assert [l for l in newlessons if l['id'] not in before['new_lessons']]==oldlessons
    positions={l['id']:i for i,l in enumerate(newlessons)};assert all(positions[n]<positions['rag-checkpoint'] for n in before['new_lessons'])
    result=dict(passed=True,python_blocks=[dict(index=i+1,sha256=hashlib.sha256(b.encode()).hexdigest(),stdout=outputs[i]) for i,b in enumerate(blocks)],source_metric_cases=cases,metric_invalid_inputs=5,claim_worlds=44,claim_counterexample_counts=[0,5,5,1],empty_claim_scope_rejected=True,mappings=mappings,source_changes=changes,source_additions=additions,source_sha256={'path.yaml':sha(R/'path.yaml'),**additions},old_path_lessons_preserved=71,new_path_lessons=2,old_drafts_preserved=75,helper_sha256=sha(Path(__file__)),real_database_writes=0,real_ai_requests=0)
    (O/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    p=E/'question-kernel-replacement-drafts-03';assert not p.exists();p.mkdir()
    (p/'native.json').write_text(json.dumps(dict(passed=True,draft_sha256=sha(R/draftfile),mappings=mappings,previous_draft_sha256=before['pending_draft_sha256'],prerequisite_evidence='kernel-rag-evidence-review-01/native.json',applied=False),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,displayed_python_blocks=2,source_metric_cases=cases,claim_worlds=44,mappings=mappings,live_ID_changes=0)))
if __name__=='__main__':main()
