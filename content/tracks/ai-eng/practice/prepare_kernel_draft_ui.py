"""Freeze a proposal-only snapshot before supplementary grading/UI verification."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from check_teaching_review_chain import verify

ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
parser=argparse.ArgumentParser();parser.add_argument('batch');args=parser.parse_args()
assert re.fullmatch(r'[0-9]{2}',args.batch)
phase='question-kernel-replacement-drafts-'+args.batch
OUT=ROOT/'practice/runtime-evidence'/phase
assert not (OUT/'before.json').exists(),'Preserve prior snapshot before rerun'
native=json.loads((OUT/'native.json').read_text(encoding='utf-8'))
assert native['passed'] and native['draft_sha256']==sha(ROOT/(phase+'.json'))
snapshot=dict(scope='Before supplemental Worker function/UI fixture checks; not a teaching transition',
              source_sha256=verify()['current_source_sha256'],native_sha256=sha(OUT/'native.json'),
              draft_sha256=sha(ROOT/(phase+'.json')),
              repo_sha256={name:sha(ROOT.parents[2]/name) for name in ['worker/exam.ts','src/screens/Exam.tsx']},
              prerequisite_teaching_complete=False,applied=False)
(OUT/'before.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Frozen proposal-only before snapshot: '+phase)
