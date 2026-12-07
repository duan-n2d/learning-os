"""Version manual bank profiles, preserving explicit pair coverage and prior receipts.

Kernel names and hashes do not decide semantic equivalence. All verdicts must be
authored; this recorder only checks bindings, references and declared coverage.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def pair_key(row):
    return tuple(sorted((r['bank'],r['number']) for r in [row['a_question'],row['b_question']]))

def main():
    parser=argparse.ArgumentParser();parser.add_argument('batch');args=parser.parse_args()
    assert re.fullmatch(r'[0-9]{2}',args.batch) and int(args.batch)>=3
    previous=f'{int(args.batch)-1:02}'
    OUT=E/('question-projected-kernel-review-'+args.batch);PRIOR=E/('question-projected-kernel-review-'+previous)
    assert not OUT.exists(),'Preserve existing review; version changed inputs'
    prior=read(PRIOR/'review.json');verification=read(PRIOR/'verification.json')
    assert verification['review_sha256']==sha(PRIOR/'review.json')
    assert verification['report_sha256']==sha(ROOT/('question-projected-kernel-review-'+previous+'.md'))
    assert all(sha(ROOT/name)==digest for name,digest in prior['live_question_file_sha256'].items())
    assert all(sha(ROOT/name)==digest for name,digest in prior['draft_sha256'].items())
    assert all(sha(PRIOR/name)==digest for name,digest in prior['evidence_sha256'].items())
    inventory_path=E/'question-projected-kernel-review-01/projected-inventory.json'
    assert sha(inventory_path)==prior['projected_inventory_sha256']
    inventory=read(inventory_path)['questions'];by_key={(r['bank'],r['number']):r for r in inventory};assert len(by_key)==350
    authored_path=ROOT/('question-projected-kernel-decisions-'+args.batch+'.json');authored=read(authored_path);bank=authored['bank']
    expected_keys={k for k in by_key if k[0]==bank};profiles=authored['profiles'];keys={(bank,r['number']) for r in profiles}
    assert len(profiles)==len(keys)==len(expected_keys) and keys==expected_keys
    by_number={r['number']:r for r in profiles};pairs=[];cross=[];seen=set()
    previous_pairs=set();previous_profile_keys=set();previous_scope_pairs={}
    for number in range(1,int(args.batch)):
        historical=read(E/f'question-projected-kernel-review-{number:02}/manual-adjudications.json')
        previous_profile_keys.update((r['question']['bank'],r['number']) for r in historical['profiles'])
        for field in ['pairs','cross_bank_decisions','cross_bank_spot_checks']:
            for row in historical.get(field,[]):
                key=pair_key(row);assert key not in previous_pairs;previous_pairs.add(key)
                if row['verdict']=='scope-review':
                    path=E/f'question-projected-kernel-review-{number:02}/manual-adjudications.json'
                    previous_scope_pairs[key]=dict(row=row,path=str(path.relative_to(ROOT)).replace('\\','/'),sha256=sha(path))
    for d in authored['pair_decisions']:
        a,b=(bank,d['a']),(bank,d['b']);key=tuple(sorted([a,b]))
        assert len(set(key))==2 and key not in seen|previous_pairs;seen.add(key)
        assert a in keys and b in keys and len(d['why'])>30 and d['verdict'] in ['distinct','duplicate-candidate']
        if d['verdict']=='duplicate-candidate':assert by_number[d['a']]['kernel']==by_number[d['b']]['kernel']
        pairs.append(dict(**d,a_question=by_key[a],b_question=by_key[b]))
    for d in authored['cross_bank_decisions']:
        a,b=tuple(d['a']),tuple(d['b']);key=tuple(sorted([a,b]))
        assert a in by_key and b in by_key and a[0]!=b[0] and key not in seen|previous_pairs;seen.add(key)
        assert bank in {a[0],b[0]} and len(d['why'])>30 and d['verdict'] in ['distinct','duplicate-candidate','scope-review']
        cross.append(dict(**d,a_question=by_key[a],b_question=by_key[b]))
    targets=[]
    for target in authored['new_target_objectives']:
        key=(target['bank'],target['number']);row=by_key[key];profile=by_number[target['number']]
        assert key[0]==bank and row['proposal_file'] is None and profile['candidate_replace'] and profile['keep']==target['keep']
        keep_bank=target.get('keep_bank',bank);canonical=(keep_bank,target['keep'])
        assert profile.get('keep_bank',bank)==keep_bank and canonical in by_key
        if keep_bank==bank:
            assert profile['kernel']==by_number[target['keep']]['kernel']
        else:
            assert canonical in previous_profile_keys
            assert any(d['verdict']=='duplicate-candidate' and tuple(d.get('keep',()))==canonical
                       and tuple(d.get('replace',()))==key for d in authored['cross_bank_decisions'])
        targets.append(dict(**target,old_id=row['live_id'],current_projected_id=row['projected_id'],canonical_bank=keep_bank,canonical_id=by_key[canonical]['projected_id'],
                            proposed_new_id=None,approval_received=False,applied=False))
    assert {t['number'] for t in targets}=={r['number'] for r in profiles if r.get('candidate_replace')}
    old_coverage=read(PRIOR/'coverage.json');old_keys={tuple(k) for k in old_coverage['profiled_question_keys']}
    assert len(old_keys)==old_coverage['individual_questions_profiled'] and not keys&old_keys
    all_keys=old_keys|keys
    all_targets=prior['cumulative_new_targets']+targets
    assert len(all_targets)==len({(r['bank'],r['number']) for r in all_targets})
    pending={(r['bank'],r['number']):r for r in prior.get('pending_scope_followups',[])}
    assert len(pending)==len(prior.get('pending_scope_followups',[]))
    resolutions=[]
    for resolution in authored.get('scope_resolutions',[]):
        key=(resolution['bank'],resolution['number'])
        assert key in pending and resolution['verdict'] in ['distinct','duplicate-candidate'] and len(resolution['why'])>40
        assert {tuple(k) for k in resolution['compare_with']}=={tuple(k) for k in pending[key]['compare_with']}
        evidence=[];context_only={tuple(k) for k in resolution.get('context_only_compare_with',[])}
        assert context_only<={tuple(k) for k in resolution['compare_with']}
        for other in resolution['compare_with']:
            canonical_pair=tuple(sorted([key,tuple(other)]))
            if canonical_pair in previous_scope_pairs:
                assert tuple(other) not in context_only
                evidence.append(previous_scope_pairs[canonical_pair])
            else:
                assert tuple(other) in context_only,'Do not invent a previous pair for a contextual cluster member'
        assert evidence,'A resolution must bind at least one actual previous scope pair'
        resolutions.append(dict(**resolution,previous_pending_scope=pending.pop(key),previous_scope_evidence=evidence,
                                context_members_not_previously_adjudicated_as_pairs=[list(k) for k in sorted(context_only)]))
    scope=list(pending.values())+authored.get('scope_followups',[])
    OUT.mkdir()
    write(OUT/'manual-adjudications.json',dict(profiles=[dict(**r,question=by_key[bank,r['number']]) for r in profiles],pairs=pairs,cross_bank_decisions=cross,new_targets=targets,
        scope_followups=authored.get('scope_followups',[]),scope_resolutions=resolutions,factual_scope_notes=authored.get('factual_scope_notes',[])))
    coverage=dict(profiled_question_keys=[list(k) for k in sorted(all_keys)],individual_questions_profiled=len(all_keys),remaining_unprofiled_questions=350-len(all_keys),
        possible_pairs_in_this_bank=len(keys)*(len(keys)-1)//2,possible_full_projection_pairs=61075,
        explicit_within_bank_pairs_this_batch=len(pairs),explicit_cross_bank_pairs_this_batch=len(cross),
        cumulative_explicit_within_bank_pairs=old_coverage['cumulative_explicit_within_bank_pairs']+len(pairs),
        cumulative_explicit_cross_bank_pairs=old_coverage['cumulative_explicit_cross_bank_pairs']+len(cross),
        unique_explicit_pairs_in_all_kernel_batches=len(previous_pairs|seen),distinct_kernel_names_not_proof_of_pair_distinctness=True,all_pair_semantic_review_complete=False)
    assert coverage['unique_explicit_pairs_in_all_kernel_batches']==coverage['cumulative_explicit_within_bank_pairs']+coverage['cumulative_explicit_cross_bank_pairs']
    write(OUT/'coverage.json',coverage)
    result=dict(passed=True,kind='manual-projected-bank-kernel-review',bank=bank,projected_questions=350,live_questions_compared=350,unapplied_proposals=71,
        individual_questions_profiled_this_batch=len(keys),cumulative_individual_questions_profiled=len(all_keys),remaining_unprofiled_questions=350-len(all_keys),
        explicit_within_bank_pair_decisions=len(pairs),explicit_within_bank_verdicts=dict(Counter(r['verdict'] for r in pairs)),
        explicit_cross_bank_pair_decisions=len(cross),explicit_cross_bank_verdicts=dict(Counter(r['verdict'] for r in cross)),
        new_target_count=len(targets),new_targets=targets,cumulative_new_target_count=len(all_targets),cumulative_new_targets=all_targets,pending_scope_followups=scope,
        scope_resolution_count=len(resolutions),scope_resolutions=resolutions,
        previous_review_sha256=sha(PRIOR/'review.json'),previous_verification_sha256=sha(PRIOR/'verification.json'),projected_inventory_sha256=sha(inventory_path),
        live_question_file_sha256=prior['live_question_file_sha256'],draft_sha256=prior['draft_sha256'],authored_sha256=sha(authored_path),helper_sha256=sha(Path(__file__)),
        evidence_sha256={p.name:sha(p) for p in OUT.iterdir() if p.is_file()},automatic_semantic_decisions=0,
        actual_question_ID_changes=0,teaching_source_changes=0,all_pair_semantic_review_complete=False,full_track_review_complete=False,fully_duplicate_free=False,
        approval_received=False,applied=False,seeded=False,deployed=False)
    write(OUT/'review.json',result)
    print(json.dumps({k:result[k] for k in ['passed','bank','individual_questions_profiled_this_batch','cumulative_individual_questions_profiled','explicit_within_bank_pair_decisions','explicit_cross_bank_pair_decisions','new_target_count','cumulative_new_target_count','actual_question_ID_changes']}))

if __name__=='__main__':main()
