"""Freeze existing injection/SQL articles before the final five cross-bank modules."""
from pathlib import Path
import hashlib
import json
import shutil
from check_teaching_review_chain import verify
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
OUT=E/'cross-bank-safety-prerequisite-review-07'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not OUT.exists(),'Preserve previous attempt'
source=verify()['current_source_sha256'];index=json.loads((E/'teaching-review-chain.json').read_text(encoding='utf-8'))
parent=index['phases'][-1]['receipt'];assert sha(E/parent)==index['phases'][-1]['receipt_sha256']
OUT.mkdir();copies={}
for slug in ['injection-boundaries','sqlite-ticket-lab']:
    name='library/'+slug+'.md';shutil.copyfile(ROOT/name,OUT/(slug+'.before.md'));copies[name]=slug+'.before.md'
drafts=[f'question-replacement-drafts-{i:02}.json' for i in range(1,5)]+[f'question-cross-bank-drafts-{i:02}.json' for i in range(1,8)]
snapshot=dict(source_sha256=source,before_copies=copies,parent_receipt=parent,parent_receipt_sha256=sha(E/parent),
              pending_draft_sha256={name:sha(ROOT/name) for name in drafts},prior_proposal_review_sha256=sha(E/'question-cross-bank-drafts-07/review.json'),
              selected_targets=[['safety',n] for n in [9,20,34,28,31]],scope='Before five safety modules in two articles; live IDs retained')
(OUT/'before.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Frozen injection/SQL articles and 88-source snapshot')
