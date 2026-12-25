"""Freeze phase17 before adding a short SQL/Python reading prerequisite."""
import hashlib,json,shutil
from pathlib import Path
from check_teaching_review_chain import verify
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
OUT=E/'ledger-reading-clarification-01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not OUT.exists()
source=verify()['current_source_sha256'];index=json.loads((E/'teaching-review-chain.json').read_text(encoding='utf-8'))
assert len(index['phases'])==17
parent=index['phases'][-1]['receipt'];assert sha(E/parent)==index['phases'][-1]['receipt_sha256']
OUT.mkdir();shutil.copyfile(ROOT/'library/http-api-failures.md',OUT/'http-api-failures.before.md')
drafts=[*ROOT.glob('question-replacement-drafts-*.json'),*ROOT.glob('question-cross-bank-drafts-*.json'),*ROOT.glob('question-kernel-replacement-drafts-*.json')]
before=dict(source_sha256=source,before_copies={'library/http-api-failures.md':'http-api-failures.before.md'},parent_receipt=parent,
    parent_receipt_sha256=sha(E/parent),pending_draft_sha256={p.name:sha(p) for p in drafts},
    previous_map_sha256=sha(ROOT/'question-draft-assessment-map-10.json'),previous_catalog_sha256=sha(ROOT/'question-kernel-draft-progress-01.json'))
(OUT/'before.json').write_text(json.dumps(before,indent=2)+'\n',encoding='utf-8')
print('Frozen phase17, one article and 74 unchanged proposals')
