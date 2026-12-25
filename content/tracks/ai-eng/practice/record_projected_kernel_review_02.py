"""Bind the second manual kernel review to the unchanged 350-question projection."""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
OUT=E/'question-projected-kernel-review-02';PRIOR=E/'question-projected-kernel-review-01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    assert not OUT.exists(),'Preserve earlier receipt; version changed inputs separately'
    prior=read(PRIOR/'review.json');verification=read(PRIOR/'verification.json')
    assert verification['review_sha256']==sha(PRIOR/'review.json') and verification['report_sha256']==sha(ROOT/'question-projected-kernel-review-01.md')
    assert all(sha(ROOT/name)==digest for name,digest in prior['live_question_file_sha256'].items())
    assert all(sha(ROOT/name)==digest for name,digest in prior['draft_sha256'].items())
    assert all(sha(PRIOR/name)==digest for name,digest in prior['evidence_sha256'].items())
    inventory=read(PRIOR/'projected-inventory.json')['questions'];by_key={(r['bank'],r['number']):r for r in inventory};assert len(by_key)==350
    authored_path=ROOT/'question-projected-kernel-decisions-02.json';authored=read(authored_path);bank=authored['bank'];assert bank=='llm-basics'
    profiles=authored['profiles'];assert len(profiles)==40 and {r['number'] for r in profiles}==set(range(1,41))
    by_number={r['number']:r for r in profiles};seen=set();pairs=[];cross=[]
    for d in authored['pair_decisions']:
        key=tuple(sorted([d['a'],d['b']]));assert len(set(key))==2 and key not in seen;seen.add(key)
        assert all(n in by_number for n in key) and len(d['why'])>30
        assert d['verdict'] in ['distinct','duplicate-candidate']
        if d['verdict']=='duplicate-candidate':assert by_number[d['a']]['kernel']==by_number[d['b']]['kernel']
        pairs.append(dict(**d,a_question=by_key[bank,d['a']],b_question=by_key[bank,d['b']]))
    cross_seen=set()
    for d in authored['cross_bank_decisions']:
        a,b=tuple(d['a']),tuple(d['b']);key=tuple(sorted([a,b]));assert a in by_key and b in by_key and a[0]!=b[0] and key not in cross_seen;cross_seen.add(key)
        assert d['verdict'] in ['distinct','scope-review'] and len(d['why'])>30
        cross.append(dict(**d,a_question=by_key[a],b_question=by_key[b]))
    targets=[]
    for target in authored['new_target_objectives']:
        key=(target['bank'],target['number']);row=by_key[key];profile=by_number[target['number']]
        assert key[0]==bank and row['proposal_file'] is None and profile['candidate_replace'] and profile['keep']==target['keep']
        assert profile['kernel']==by_number[target['keep']]['kernel']
        targets.append(dict(**target,old_id=row['live_id'],current_projected_id=row['projected_id'],canonical_id=by_key[bank,target['keep']]['projected_id'],
                            proposed_new_id=None,approval_received=False,applied=False))
    assert len(targets)==1 and targets[0]['number']==14
    prior_manual=read(PRIOR/'manual-adjudications.json')
    previous_profile_keys={(r['question']['bank'],r['number']) for r in prior_manual['profiles']}
    current_profile_keys={(bank,r['number']) for r in profiles}
    assert len(previous_profile_keys|current_profile_keys)==90 and not previous_profile_keys&current_profile_keys
    all_targets=prior['new_targets']+targets;assert len(all_targets)==len({(t['bank'],t['number']) for t in all_targets})==4
    OUT.mkdir()
    write(OUT/'manual-adjudications.json',dict(profiles=[dict(**r,question=by_key[bank,r['number']]) for r in profiles],pairs=pairs,cross_bank_decisions=cross,new_targets=targets,scope_followups=authored['scope_followups'],factual_scope_notes=authored['factual_scope_notes']))
    write(OUT/'coverage.json',dict(profiled_question_keys=[list(k) for k in sorted(previous_profile_keys|current_profile_keys)],
        individual_questions_profiled=90,remaining_unprofiled_questions=260,possible_pairs_within_llm=780,possible_full_projection_pairs=61075,
        explicit_within_bank_pairs_this_batch=len(pairs),explicit_cross_bank_pairs_this_batch=len(cross),
        cumulative_explicit_within_bank_pairs=prior['explicit_within_bank_pair_decisions']+len(pairs),
        cumulative_explicit_cross_bank_pairs=prior['cross_bank_spot_checks']+len(cross),
        distinct_kernel_names_not_proof_of_pair_distinctness=True,all_pair_semantic_review_complete=False))
    result=dict(passed=True,kind='manual-projected-LLM-kernel-review',projected_questions=350,live_questions_compared=350,unapplied_proposals=71,
        individual_questions_profiled_this_batch=40,cumulative_individual_questions_profiled=90,remaining_unprofiled_questions=260,
        explicit_within_bank_pair_decisions=len(pairs),explicit_within_bank_verdicts=dict(Counter(d['verdict'] for d in pairs)),
        explicit_cross_bank_pair_decisions=len(cross),explicit_cross_bank_verdicts=dict(Counter(d['verdict'] for d in cross)),
        new_target_count=1,new_targets=targets,cumulative_new_target_count=4,cumulative_new_targets=all_targets,pending_scope_followups=authored['scope_followups'],
        previous_review_sha256=sha(PRIOR/'review.json'),previous_verification_sha256=sha(PRIOR/'verification.json'),projected_inventory_sha256=sha(PRIOR/'projected-inventory.json'),
        live_question_file_sha256=prior['live_question_file_sha256'],draft_sha256=prior['draft_sha256'],authored_sha256=sha(authored_path),helper_sha256=sha(Path(__file__)),
        evidence_sha256={p.name:sha(p) for p in OUT.iterdir() if p.is_file()},automatic_semantic_decisions=0,
        actual_question_ID_changes=0,teaching_source_changes=0,all_pair_semantic_review_complete=False,full_track_review_complete=False,fully_duplicate_free=False,
        approval_received=False,applied=False,seeded=False,deployed=False)
    write(OUT/'review.json',result)
    print(json.dumps({k:result[k] for k in ['passed','individual_questions_profiled_this_batch','cumulative_individual_questions_profiled','explicit_within_bank_pair_decisions','explicit_cross_bank_pair_decisions','new_target_count','cumulative_new_target_count','actual_question_ID_changes']}))

if __name__=='__main__':main()
