"""Freeze four articles before teaching the four remaining batch05 prerequisites."""
from pathlib import Path
import hashlib
import json
import shutil
from check_teaching_review_chain import verify

ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
OUT=E/'cross-bank-ops-remaining-prerequisite-review-05'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not OUT.exists(),'Preserve any previous attempt first'
source=verify()['current_source_sha256'];index=json.loads((E/'teaching-review-chain.json').read_text(encoding='utf-8'))
parent=index['phases'][-1]['receipt'];assert sha(E/parent)==index['phases'][-1]['receipt_sha256']
OUT.mkdir();copies={}
for slug in ['ingestion-acl-freshness','tracing-redaction','offline-quality-gates','pii-rights-bias']:
    name='library/'+slug+'.md';shutil.copyfile(ROOT/name,OUT/(slug+'.before.md'));copies[name]=slug+'.before.md'
drafts=[f'question-replacement-drafts-{i:02}.json' for i in range(1,5)]+[f'question-cross-bank-drafts-{i:02}.json' for i in range(1,6)]
snapshot=dict(source_sha256=source,before_copies=copies,parent_receipt=parent,parent_receipt_sha256=sha(E/parent),
              pending_draft_sha256={name:sha(ROOT/name) for name in drafts},prior_proposal_review_sha256=sha(E/'question-cross-bank-drafts-05/review.json'),
              selected_targets=[['llmops',15],['llmops',33],['llmops',46],['llmops',9]],
              scope='Before four article revisions for the four remaining batch05 topics; preserve live IDs')
(OUT/'before.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Frozen four articles and 88-source snapshot')
