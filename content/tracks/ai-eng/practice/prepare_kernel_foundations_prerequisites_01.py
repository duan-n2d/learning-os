"""Freeze the complete teaching state before adding three foundation modules."""
import hashlib
import json
from pathlib import Path
import shutil
from check_teaching_review_chain import verify

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'practice/runtime-evidence'
OUT=E/'kernel-foundations-prerequisite-review-01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))

assert not OUT.exists(),'Keep previous snapshots'
source=verify()['current_source_sha256']
index=read(E/'teaching-review-chain.json');assert len(index['phases'])==16
parent=index['phases'][-1]['receipt']
assert sha(E/parent)==index['phases'][-1]['receipt_sha256']
proposal=E/'question-kernel-replacement-drafts-01'
proof=read(proposal/'verification.json')
assert proof['passed'] and proof['draft_sha256']==sha(ROOT/'question-kernel-replacement-drafts-01.json')
OUT.mkdir();copies={}
for slug in ['http-api-failures','baseline-and-metrics']:
    name='library/'+slug+'.md';copy=slug+'.before.md'
    shutil.copyfile(ROOT/name,OUT/copy);copies[name]=copy
drafts=sorted([*ROOT.glob('question-replacement-drafts-*.json'),*ROOT.glob('question-cross-bank-drafts-*.json'),*ROOT.glob('question-kernel-replacement-drafts-*.json')])
assert len(drafts)==12
snapshot=dict(source_sha256=source,before_copies=copies,parent_receipt=parent,parent_receipt_sha256=sha(E/parent),
    pending_draft_sha256={p.name:sha(p) for p in drafts},prior_proposal_verification_sha256=sha(proposal/'verification.json'),
    prior_scope_review_sha256=sha(E/'question-projected-scope-review-01/review.json'),
    prior_map_sha256=sha(ROOT/'question-draft-assessment-map-09.json'),
    selected_targets=[['foundations',n] for n in [36,43,49]],scope='Three foundation prerequisite modules; articles only, retain all live IDs')
(OUT/'before.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Frozen 88 sources, two articles and all 74 proposed questions')
