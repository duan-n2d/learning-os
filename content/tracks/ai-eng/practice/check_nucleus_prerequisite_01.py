"""Execute displayed Python, exact boundary cases and the unapplied draft oracle."""
from pathlib import Path
from fractions import Fraction
from contextlib import redirect_stdout
from itertools import accumulate
import hashlib,io,json,re,socket,yaml

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'
O=E/'kernel-nucleus-prerequisite-review-01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def main():
    assert not (O/'native.json').exists()
    snapshot=read(O/'before.json');text=(R/'library/attention-and-context.md').read_text(encoding='utf-8')
    before=(O/'attention-and-context.before.md').read_text(encoding='utf-8')
    blocks=lambda s:re.findall(r'^```python\n(.*?)^```',s,re.M|re.S)
    old=blocks(before);current=blocks(text);assert len(old)==1 and len(current)==2 and current[0]==old[0]
    outputs=[];spaces=[];original_connect=socket.socket.connect
    def forbidden(*args,**kwargs):raise AssertionError('No network in displayed examples')
    socket.socket.connect=forbidden
    try:
        for code in current:
            namespace={};out=io.StringIO()
            with redirect_stdout(out):exec(compile(code,'displayed-library-code','exec'),namespace)
            outputs.append(out.getvalue());spaces.append(namespace)
    finally:socket.socket.connect=original_connect
    nucleus=spaces[1]['nucleus'];cases=0
    # All four-token probability tables in tenths, including ties and zeros.
    # Assert independent properties: original order for ties, mass, minimality,
    # exact normalization, and exclusion of zero probability candidates.
    for a in range(11):
        for b in range(11-a):
            for c in range(11-a-b):
                units=[a,b,c,10-a-b-c];rows=list(zip('ABCD',map(lambda x:str(Fraction(x,10)),units)))
                ordered=sorted(zip('ABCD',units),key=lambda row:(-row[1],'ABCD'.index(row[0])))
                positive=[(t,Fraction(n,10)) for t,n in ordered if n]
                totals=list(accumulate(p for t,p in positive))
                for threshold in range(1,11):
                    p=Fraction(threshold,10);kept,mass=nucleus(rows,str(p))
                    first=next(i for i,total in enumerate(totals) if total>=p)
                    expected=positive[:first+1]
                    assert [t for t,_ in kept]==[t for t,_ in expected]
                    assert mass==sum(v for _,v in expected)>=p
                    assert mass-expected[-1][1]<p
                    assert all(v>0 for _,v in kept) and sum(v for _,v in kept)==1
                    assert kept==[(t,v/mass) for t,v in expected]
                    cases+=1
    invalid=[([],'.5'),([('A','1')],'0'),([('A','1')],'1.1'),([('A','.9')],'.5'),([('A','1.1'),('B','-.1')],'.5'),([('A','.5'),('A','.5')],'.5')]
    for rows,p in invalid:
        try:nucleus(rows,p)
        except ValueError:pass
        else:raise AssertionError('Invalid input accepted')
    draft_name='question-kernel-replacement-drafts-02.json';draft=read(R/draft_name)['drafts'][0];oracle=draft['oracle']
    kept,mass=nucleus(oracle['distribution'],oracle['threshold'])
    assert [t for t,_ in kept]==oracle['expected_tokens'] and str(mass)==oracle['expected_mass']
    assert [str(v) for _,v in kept]==oracle['expected_normalized']
    bank=yaml.safe_load((R/'questions/llm-basics.yaml').read_text(encoding='utf-8'))
    old_id=sid(bank['domain'],bank['questions'][13]['stem']);new_id=sid(bank['domain'],draft['question']['stem'])
    catalog=read(R/'question-kernel-draft-progress-02.json');target=next(x for x in catalog['targets'] if x['bank']=='llm-basics' and x['number']==14)
    assert target['old_id']==old_id and not target['full_draft_written']
    assert all(sha(R/n)==h for n,h in snapshot['pending_draft_sha256'].items())
    changed=[n for n,h in snapshot['source_sha256'].items() if sha(R/n)!=h]
    assert changed==['library/attention-and-context.md']
    mapping=dict(bank='llm-basics',number=14,old_id=old_id,proposed_new_id=new_id)
    result=dict(passed=True,displayed_python_blocks_executed=2,old_block_preserved=True,outputs=outputs,probability_table_threshold_cases=cases,invalid_input_cases=len(invalid),draft_transfer=dict(**mapping,tokens=oracle['expected_tokens'],mass=str(mass)),source_sha256={n:sha(R/n) for n in changed},helper_sha256=sha(Path(__file__)),source_changes=changed,prior_drafts_preserved=74,real_model_calls=0,real_database_writes=0)
    (O/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    proof=E/'question-kernel-replacement-drafts-02';assert not proof.exists();proof.mkdir()
    (proof/'native.json').write_text(json.dumps(dict(passed=True,draft_sha256=sha(R/draft_name),mappings=[mapping],previous_draft_sha256=snapshot['pending_draft_sha256'],prerequisite_evidence='kernel-nucleus-prerequisite-review-01/native.json',applied=False),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))
if __name__=='__main__':main()
