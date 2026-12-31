"""Bind authored follow-up decisions to previous scope rows without recounting pairs."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'practice/runtime-evidence'
PRIOR=E/'question-projected-kernel-review-08'
OUT=E/'question-projected-scope-review-01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

assert not OUT.exists(),'Preserve prior receipt'
prior=read(PRIOR/'review.json');verification=read(PRIOR/'verification.json')
assert verification['passed'] and verification['review_sha256']==sha(PRIOR/'review.json')
assert verification['report_sha256']==sha(ROOT/'question-projected-kernel-review-08.md')
for field in ['live_question_file_sha256','draft_sha256']:
    assert all(sha(ROOT/n)==h for n,h in prior[field].items())
inventory=E/'question-projected-kernel-review-01/projected-inventory.json'
assert sha(inventory)==prior['projected_inventory_sha256']
questions={(r['bank'],r['number']):r for r in read(inventory)['questions']}
pending={(r['bank'],r['number']):r for r in prior['pending_scope_followups']}
authored_path=ROOT/'question-projected-scope-decisions-01.json'
authored=read(authored_path)
assert len(authored['decisions'])==len(pending)==2
old_pairs={};unique_pairs=set()
for n in range(1,9):
    p=E/f'question-projected-kernel-review-{n:02}/manual-adjudications.json'
    d=read(p)
    for field in ['pairs','cross_bank_decisions','cross_bank_spot_checks']:
        for row in d.get(field,[]):
            key=tuple(sorted((q['bank'],q['number']) for q in [row['a_question'],row['b_question']]))
            assert key not in unique_pairs;unique_pairs.add(key)
            if row['verdict']=='scope-review':old_pairs[key]=dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),row=row)
coverage=read(PRIOR/'coverage.json')
assert len(unique_pairs)==coverage['unique_explicit_pairs_in_all_kernel_batches']==327
targets=list(prior['cumulative_new_targets']);existing={(r['bank'],r['number']) for r in targets}
decisions=[]
for row in authored['decisions']:
    key=(row['bank'],row['number']);keep=tuple(row['keep'])
    assert key in pending and key not in existing and questions[key]['proposal_file'] is None
    assert {tuple(k) for k in row['compare_with']}=={tuple(k) for k in pending[key]['compare_with']}
    assert row['verdict']=='duplicate-candidate' and keep in {tuple(k) for k in row['compare_with']}
    assert len(row['why'])>80 and len(row['objective'])>60 and not row['full_draft_written']
    pair=tuple(sorted([key,keep]));assert pair in old_pairs and pair in unique_pairs
    q=questions[key]
    target=dict(bank=key[0],number=key[1],keep=keep[1],keep_bank=keep[0],objective=row['objective'],
        full_draft_written=False,old_id=q['live_id'],current_projected_id=q['projected_id'],canonical_bank=keep[0],
        canonical_id=questions[keep]['projected_id'],proposed_new_id=None,approval_received=False,applied=False)
    targets.append(target);existing.add(key)
    decisions.append(dict(**row,target_question=q,canonical_question=questions[keep],previous_scope=old_pairs[pair],previous_pending=pending.pop(key)))
assert not pending and len(targets)==len(existing)==38
OUT.mkdir()
write(OUT/'manual-adjudications.json',dict(decisions=decisions))
result=dict(passed=True,previous_review_sha256=sha(PRIOR/'review.json'),previous_verification_sha256=sha(PRIOR/'verification.json'),
    authored_sha256=sha(authored_path),helper_sha256=sha(Path(__file__)),manual_sha256=sha(OUT/'manual-adjudications.json'),
    projected_inventory_sha256=sha(inventory),live_question_file_sha256=prior['live_question_file_sha256'],draft_sha256=prior['draft_sha256'],
    profiled_questions=350,new_profiles=0,unique_explicit_pairs=327,new_unique_pairs=0,scope_resolution_count=2,pending_scope_followups=[],
    new_target_count=2,cumulative_new_target_count=38,cumulative_new_targets=targets,existing_complete_proposals=71,
    potential_replacements_if_all_targets_drafted=109,live_ID_changes=0,automatic_semantic_decisions=0,applied=False,
    all_pair_semantic_review_complete=False,full_track_review_complete=False,fully_duplicate_free=False,seeded=False,deployed=False)
write(OUT/'review.json',result)
print(json.dumps({k:result[k] for k in ['passed','profiled_questions','new_unique_pairs','scope_resolution_count','cumulative_new_target_count','live_ID_changes']}))
