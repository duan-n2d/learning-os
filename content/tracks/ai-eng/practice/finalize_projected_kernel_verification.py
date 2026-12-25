"""Seal a completed manual report after read-only source and teaching checks."""
import hashlib
import json
from pathlib import Path
import sys
from check_teaching_review_chain import verify

ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

batch=sys.argv[1]
out=ROOT/'practice/runtime-evidence'/('question-projected-kernel-review-'+batch)
target=out/'verification.json'
assert not target.exists(),'Preserve completed verification'
proof=read(out/'review.json')
commands=read(out/'commands.json')
assert commands and all(v==0 for v in commands.values())
for field in ['live_question_file_sha256','draft_sha256']:
    assert all(sha(ROOT/n)==h for n,h in proof[field].items()),field
assert all(sha(out/n)==h for n,h in proof['evidence_sha256'].items())
assert sha(ROOT/('question-projected-kernel-decisions-'+batch+'.json'))==proof['authored_sha256']
assert sha(ROOT/'practice/record_projected_kernel_review_v6.py')==proof['helper_sha256']
ids=read(out/'node-ids-all.json')
assert ids['passed'] and ids['live_questions_compared']==350 and ids['total_proposed_IDs_verified']==71
assert ids['live_ID_changes']==ids['proposed_ID_collisions']==ids['additional_normalized_stem_duplicates']==0
teaching=verify()
assert teaching['passed'] and len(teaching['phases'])==16
result=dict(passed=True,review_sha256=sha(out/'review.json'),report_sha256=sha(ROOT/('question-projected-kernel-review-'+batch+'.md')),
    commands=commands,commands_sha256=sha(out/'commands.json'),node_ids_sha256=sha(out/'node-ids-all.json'),
    teaching_phases=16,source_changes=0,ID_changes=0,verification_helper_sha256=sha(Path(__file__)))
target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(passed=True,batch=batch,profiled=proof['cumulative_individual_questions_profiled'],ID_changes=0)))
