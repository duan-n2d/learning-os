"""Seal the current three proposal payloads and their bounded practice/UI evidence."""
import hashlib
import json
from pathlib import Path
import yaml
from check_teaching_review_chain import verify

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/question-kernel-replacement-drafts-01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

assert not (OUT/'verification.json').exists()
draftpath=ROOT/'question-kernel-replacement-drafts-01.json';drafts=read(draftpath)
native=read(OUT/'native.json');grading=read(OUT/'draft-worker-grading.json');ui=read(OUT/'draft-render.json');before=read(OUT/'before.json')
commands=read(OUT/'commands.json');ids=read(OUT/'node-ids-all.json')
assert commands==dict(validate=0,content_check=0,node_ids=0)
assert native['passed'] and native['drafts_checked']==3 and len(native['boundary_cases'])==22
for proof in [native,grading,ui,before]:assert proof['draft_sha256']==sha(draftpath)
assert native['helper_sha256']==sha(ROOT/'practice/check_kernel_replacement_drafts_01_v2.py')
assert grading['helper_sha256']==sha(ROOT/'practice/check_kernel_draft_grading.mjs')
assert ui['helper_sha256']==sha(ROOT/'practice/render_kernel_draft_batch.py')
assert grading['passed'] and grading['checks']==30 and grading['proposed_questions']==3
assert ui['passed'] and len(ui['cases'])==18 and not ui['page_errors']
assert ui['intercepted_check_posts']==18 and ui['all_api_requests_intercepted']
assert ui['worker_grading_sha256']==sha(OUT/'draft-worker-grading.json')
assert before['native_sha256']==sha(OUT/'native.json')
for name,digest in before['repo_sha256'].items():assert sha(ROOT.parents[2]/name)==digest
for name,digest in ui['ui_sha256'].items():assert sha(ROOT.parents[2]/name)==digest
for name,digest in ui['screenshots_sha256'].items():assert sha(OUT/name)==digest
for name,digest in native['source_sha256'].items():assert sha(ROOT/name)==digest
for name,digest in native['previous_draft_sha256'].items():assert sha(ROOT/name)==digest
assert ids['passed'] and ids['live_questions_compared']==350 and ids['total_proposed_IDs_verified']==74
assert ids['live_ID_changes']==ids['proposed_ID_collisions']==ids['additional_normalized_stem_duplicates']==0
path=yaml.safe_load((ROOT/'path.yaml').read_text(encoding='utf-8'))
lessons={lesson['id'] for chapter in path['chapters'] for lesson in chapter['lessons']}
for d in drafts['drafts']:
    assert d['proposed_earliest_checkpoint'] in lessons
    assert all((ROOT/n).is_file() for n in d['prerequisite_targets'])
teaching=verify();assert teaching['passed'] and teaching['current_source_sha256']==before['source_sha256']
report=ROOT/'question-kernel-replacement-drafts-01.md';text=report.read_text(encoding='utf-8')
for m in native['mappings']:assert m['old_id'] in text and m['proposed_new_id'] in text
result=dict(passed=True,report_sha256=sha(report),draft_sha256=sha(draftpath),
    evidence_sha256={p.name:sha(p) for p in OUT.iterdir() if p.is_file()},
    helper_sha256={n:sha(ROOT/'practice'/n) for n in ['check_kernel_replacement_drafts_01_v2.py','prepare_kernel_draft_ui.py','check_kernel_draft_grading.mjs','render_kernel_draft_batch.py','check_question_draft_ids_v3.mjs']},
    finalizer_sha256=sha(Path(__file__)),drafts_written=3,total_complete_question_drafts=74,remaining_unwritten_targets=35,
    current_questions_compared=350,live_ID_changes=0,proposed_ID_collisions=0,teaching_source_changes=0,
    teaching_phases=len(teaching['phases']),prerequisite_teaching_complete=False,mobile_screenshots_manually_viewed=3,
    known_visual_limit='Chat launcher overlaps part of the final question feedback in the 390px screenshot; no complete visual/hit-target acceptance.',
    production_or_app_database_writes_by_tests=0,local_SQLite_fixture_writes=True,applied=False,seeded=False,deployed=False)
(OUT/'verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:result[k] for k in ['passed','drafts_written','total_complete_question_drafts','remaining_unwritten_targets','live_ID_changes','teaching_source_changes']}))
