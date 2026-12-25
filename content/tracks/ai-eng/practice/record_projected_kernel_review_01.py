"""Bind a manual assessment-kernel review to the exact 350-question projection.

This records human decisions; it does not infer semantic distinctness from hashes,
kernel labels, lexical similarity, or automatically enumerate reviewed pairs.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import yaml

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/question-projected-kernel-review-01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def payload_sha(obj):return hashlib.sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def qid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def write(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    assert not OUT.exists(),'Keep earlier snapshot/receipt; create a new version for changed inputs'
    baseline_path=ROOT/'practice/runtime-evidence/question-semantic-review/ledger-01.json'
    baseline=read(baseline_path);original={(r['bank'],r['number']):r for r in baseline['questions']}
    assert len(original)==350
    banks={p.stem:yaml.safe_load(p.read_text(encoding='utf-8-sig')) for p in (ROOT/'questions').glob('*.yaml')}
    files=sorted(ROOT.glob('question-replacement-drafts-*.json'))+sorted(ROOT.glob('question-cross-bank-drafts-*.json'))
    replacements={};proposed_ids=set();draft_sources={}
    for p in files:
        for d in read(p)['drafts']:
            key=(d['bank'],d['number']);assert key in original and key not in replacements
            replacements[key]=d['question'];draft_sources[key]=p.name
            identity=qid(banks[d['bank']]['domain'],d['question']['stem']);assert identity not in proposed_ids
            proposed_ids.add(identity)
    assert len(replacements)==len(proposed_ids)==71
    rows=[];source_sha={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'questions').glob('*.yaml')}
    for bank,document in sorted(banks.items()):
        for number,q in enumerate(document['questions'],1):
            key=(bank,number);old=original[key]
            assert q==old['question'] and qid(document['domain'],q['stem'])==old['id']
            projected=replacements.get(key,q)
            rows.append(dict(bank=bank,number=number,live_id=old['id'],projected_id=qid(document['domain'],projected['stem']),
                question=projected,question_sha256=payload_sha(projected),proposal_file=draft_sources.get(key),proposal_applied=False))
    assert len(rows)==len({r['projected_id'] for r in rows})==350
    by_key={(r['bank'],r['number']):r for r in rows}
    authored_path=ROOT/'question-projected-kernel-decisions-01.json';authored=read(authored_path)
    profiles=authored['profiles'];assert authored['bank']=='foundations'
    assert len(profiles)==50 and {r['number'] for r in profiles}==set(range(1,51))
    by_number={r['number']:r for r in profiles};seen=set();adjudications=[]
    for d in authored['pair_decisions']:
        key=tuple(sorted([d['a'],d['b']]));assert len(set(key))==2 and key not in seen;seen.add(key)
        assert all(n in by_number for n in key) and len(d['why'])>30
        assert d['verdict'] in ['distinct','duplicate-candidate']
        if d['verdict']=='duplicate-candidate':assert by_number[key[0]]['kernel']==by_number[key[1]]['kernel']
        adjudications.append(dict(**d,a_question=by_key['foundations',d['a']],b_question=by_key['foundations',d['b']]))
    target_rows=[]
    for target in authored['new_target_objectives']:
        key=(target['bank'],target['number']);assert key not in replacements
        profile=by_number[target['number']];assert profile['candidate_replace'] and profile['keep']==target['keep']
        assert profile['kernel']==by_number[target['keep']]['kernel']
        target_rows.append(dict(**target,old_id=by_key[key]['live_id'],current_projected_id=by_key[key]['projected_id'],
                                canonical_id=by_key[target['bank'],target['keep']]['projected_id'],proposed_new_id=None,approval_received=False,applied=False))
    assert len(target_rows)==3 and {r['number'] for r in target_rows}=={36,43,49}
    spots=[]
    for d in authored['cross_bank_spot_checks']:
        a,b=tuple(d['a']),tuple(d['b']);assert a in by_key and b in by_key and a[0]!=b[0]
        spots.append(dict(**d,a_question=by_key[a],b_question=by_key[b]))
    assert len(spots)==1
    OUT.mkdir()
    write(OUT/'projected-inventory.json',dict(scope='Hypothetical projection only; all 350 live objects unchanged',questions=rows,proposals=71,applied=False))
    write(OUT/'manual-adjudications.json',dict(profiles=[dict(**r,question=by_key['foundations',r['number']]) for r in profiles],pairs=adjudications,cross_bank_spot_checks=spots,new_targets=target_rows))
    write(OUT/'teaching-chain-at-review.json',read(ROOT/'practice/runtime-evidence/teaching-review-chain.json'))
    decisions=Counter(d['verdict'] for d in authored['pair_decisions'])
    result=dict(passed=True,kind='manual-projected-foundations-kernel-review',live_questions_compared=350,projected_questions=350,unapplied_proposals=71,
                individual_questions_profiled=50,unprofiled_questions=300,explicit_within_bank_pair_decisions=len(adjudications),
                explicit_within_bank_verdicts=dict(decisions),cross_bank_spot_checks=1,new_target_count=3,new_targets=target_rows,
                possible_within_foundations_pairs=1225,possible_full_projection_pairs=61075,
                automatic_semantic_decisions=0,all_pair_semantic_review_complete=False,full_track_review_complete=False,fully_duplicate_free=False,
                actual_question_ID_changes=0,teaching_source_changes=0,live_question_file_sha256=source_sha,
                draft_sha256={p.name:sha(p) for p in files},baseline_ledger_sha256=sha(baseline_path),authored_sha256=sha(authored_path),helper_sha256=sha(Path(__file__)),
                evidence_sha256={p.name:sha(p) for p in OUT.iterdir() if p.is_file()},approval_received=False,applied=False,seeded=False,deployed=False)
    write(OUT/'review.json',result)
    print(json.dumps({k:result[k] for k in ['passed','projected_questions','individual_questions_profiled','explicit_within_bank_pair_decisions','cross_bank_spot_checks','new_target_count','actual_question_ID_changes']}))

if __name__=='__main__':main()
