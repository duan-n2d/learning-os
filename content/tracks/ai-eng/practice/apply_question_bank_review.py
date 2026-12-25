"""Apply manually authored field-level review, never stems or identities."""
from pathlib import Path
from collections import Counter
import argparse
import copy
import hashlib
import json
import random
import yaml

ROOT=Path(__file__).resolve().parents[1]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sid(domain,q):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('config');args=parser.parse_args()
    config_path=ROOT/args.config;cfg=json.loads(config_path.read_text(encoding='utf-8'))
    bank=cfg['bank'];out=ROOT/'practice/runtime-evidence'/cfg['batch'];out.mkdir(exist_ok=True)
    snapshot=out/'before.json';assert not snapshot.exists(),'Do not overwrite a prior review baseline'
    chain=json.loads((ROOT/'practice/runtime-evidence/question-review-chain.json').read_text(encoding='utf-8'))
    assert chain['reviewed_questions']==cfg['expected_prior_reviewed'] and all(sha(ROOT/n)==h for n,h in chain['source_sha256'].items())
    p=ROOT/'questions'/(bank+'.yaml');old=yaml.safe_load(p.read_text(encoding='utf-8'));new=copy.deepcopy(old)
    assert len(old['questions'])==len(cfg['notes'])
    before=dict(before=old,before_text=p.read_text(encoding='utf-8'),before_sha256=sha(p),
                protected_sources={n:h for n,h in chain['source_sha256'].items() if n!='questions/'+bank+'.yaml'},prior_chain=chain)
    snapshot.write_text(json.dumps(before,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    rng=random.Random(cfg['seed']);count=sum(q['type']=='single' for q in new['questions'])
    positions=[i%4 for i in range(count)];rng.shuffle(positions);j=0;rows=[]
    for i,(a,b,note) in enumerate(zip(old['questions'],new['questions'],cfg['notes']),1):
        if b['type']=='single':
            order=[n for n in range(len(a['options'])) if n!=a['answer']];rng.shuffle(order);order.insert(positions[j],a['answer']);j+=1
            b['options']=[a['options'][n] for n in order];b['answer']=order.index(a['answer'])
        elif b['type']=='multi':
            order=list(range(len(a['options'])));rng.shuffle(order);b['options']=[a['options'][n] for n in order];b['answer']=sorted(order.index(n) for n in a['answer'])
        if str(i) in cfg['explanations']:b['explanation']=cfg['explanations'][str(i)]
        assert sid(old['domain'],a)==sid(new['domain'],b)
        if a['type']=='single':assert a['options'][a['answer']]==b['options'][b['answer']]
        elif a['type']=='multi':assert sorted(a['options'][n] for n in a['answer'])==sorted(b['options'][n] for n in b['answer'])
        else:assert a['answer']==b['answer']
        rows.append(dict(number=i,id=sid(old['domain'],a),old=a,after=b,review_note=note,changed_fields=[k for k in a if a[k]!=b[k]]))
    p.write_text(yaml.safe_dump(new,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
    assert all(sha(ROOT/n)==h for n,h in before['protected_sources'].items())
    result=dict(reviewed_questions=len(rows),rows=rows,explanations_changed=len(cfg['explanations']),
        source_sha256=sha(p),before_snapshot_sha256=sha(snapshot),helper_sha256=sha(Path(__file__)),config_sha256=sha(config_path),
        id_changes=0,stem_changes=0,difficulty_changes=0,correct_answer_meaning_changes=0,
        single_answer_positions=dict(Counter(q['answer'] for q in new['questions'] if q['type']=='single')),seeded=False,deployed=False)
    (out/'review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    pairs=[]
    for pair in cfg['semantic_candidates']:
        a=rows[pair['keep']-1];b=rows[pair['replace']-1]
        pairs.append(dict(keep=dict(bank=bank,number=a['number'],id=a['id'],stem=a['after']['stem']),candidate_replace=dict(bank=bank,number=b['number'],id=b['id'],stem=b['after']['stem']),reason=pair['reason'],approval_received=False,applied=False,replacement_stem_proposed=False))
    (out/'semantic-candidates.json').write_text(json.dumps(dict(rows=pairs,fully_duplicate_free=False),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'}))


if __name__=='__main__':main()
