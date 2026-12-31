"""Version the proposal catalog and bind the completed batch evidence; no seed."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from check_teaching_review_chain import verify

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/question-cross-bank-drafts-03'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,value):p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not (OUT/'review.json').exists(),'Keep previous review receipt before rerunning'
native=read(OUT/'native.json');grading=read(OUT/'draft-worker-grading.json');render=read(OUT/'draft-render.json')
commands=read(OUT/'commands.json');assert all(value==0 for value in commands.values())
assert native['passed'] and len(native['oracles'])==5 and len(native['boundary_cases'])==52
assert grading['passed'] and grading['checks']==50
assert render['passed'] and len(render['cases'])==30
source=verify()['current_source_sha256'];assert source==native['source_sha256']
before=read(OUT/'before.json');assert source==before['source_sha256']
assert sha(ROOT/'question-cross-bank-drafts-03.json')==native['draft_sha256']==grading['draft_sha256']==render['draft_sha256']
for name,digest in before['repo_sha256'].items():assert sha(ROOT.parents[2]/name)==digest
for name,digest in render['ui_sha256'].items():assert sha(ROOT.parents[2]/name)==digest
for name,digest in render['screenshots_sha256'].items():assert sha(OUT/name)==digest
for name,digest in native['previous_draft_sha256'].items():assert sha(ROOT/name)==digest

previous=ROOT/'question-cross-bank-draft-progress-04.json'
catalog=read(previous);catalog['previous_catalog']=previous.name;catalog['previous_catalog_sha256']=sha(previous)
mapped={(m['bank'],m['number']):m for m in native['mappings']}
for row in catalog['targets']:
    key=(row['bank'],row['number'])
    if key not in mapped:continue
    assert not row['full_draft_written'] and row['old_id']==mapped[key]['old_id']
    row.update(full_draft_written=True,proposed_new_id=mapped[key]['proposed_new_id'],
               draft_file='question-cross-bank-drafts-03.json',prerequisite_teaching_complete=False,
               native_oracle_passed=True,worker_grading_function_checked=True,proposal_presentations=6,
               render_fixture_only=True,approval_received=False,applied=False)
written=sum(row['full_draft_written'] for row in catalog['targets'])
assert written==18 and len(catalog['targets'])==42
remaining=Counter(row['kind'] for row in catalog['targets'] if not row['full_draft_written'])
assert remaining=={'duplicate-replacement':22,'assessment-scope-revision':2}
catalog.update(scope='18 of 42 additional targets drafted; 13 taught and 5 await prerequisites; 24 remain unwritten; no live changes',
               additional_full_drafts=18,remaining_targets_without_full_draft=24,total_full_draft_proposals=47,
               additional_draft_prerequisites_taught=13,additional_drafts_missing_prerequisites=5)
target=ROOT/'question-cross-bank-draft-progress-05.json';assert not target.exists();write(target,catalog)

ledger=read(ROOT/'practice/runtime-evidence/question-semantic-review/ledger-01.json')
drafts=[]
for name in list(native['previous_draft_sha256'])+['question-cross-bank-drafts-03.json']:drafts.extend(read(ROOT/name)['drafts'])
assert len(drafts)==47
replacements={(d['bank'],d['number']):d['question'] for d in drafts}
assert len(replacements)==47
actual={};projected={}
for row in ledger['questions']:
    actual.setdefault(row['bank'],Counter()).update([row['question']['difficulty']])
    projected.setdefault(row['bank'],Counter()).update([replacements.get((row['bank'],row['number']),row['question'])['difficulty']])
projection={bank:dict(current=[actual[bank][i] for i in [1,2,3]],proposed=[projected[bank][i] for i in [1,2,3]]) for bank in actual}
assert projection['rag']['proposed']==[10,31,9] and projection['text-to-sql']['proposed']==[8,26,6]
write(OUT/'difficulty-projection.json',dict(proposal_count=47,domains=projection,applied=False))

report=ROOT/'question-cross-bank-drafts-03.md'
for mapping in native['mappings']:
    assert mapping['old_id'] in report.read_text(encoding='utf-8') and mapping['proposed_new_id'] in report.read_text(encoding='utf-8')
files=['native.json','before.json','draft-worker-grading.json','draft-render.json','difficulty-projection.json','commands.json','validate.log','content-check.log','identity-check.log']
review=dict(passed=True,kind='five-additional-unapplied-RAG-LLM-proposals',drafts=5,native_oracles=5,boundary_cases=52,
            worker_function_checks=50,proposal_presentations=30,mobile_screenshots_visually_reviewed=5,
            floating_chat_occlusion_observed=True,full_hit_target_review_passed=False,
            teaching_source_changes=0,live_question_ID_changes=0,live_questions_compared=350,total_proposed_IDs=47,
            additional_targets_drafted=18,remaining_additional_targets=24,prerequisite_teaching_complete=False,
            assessment_map_current_rows=42,all_47_mapped=False,source_sha256=source,
            report_sha256=sha(report),catalog_sha256=sha(target),catalog=target.name,
            evidence_sha256={name:sha(OUT/name) for name in files},
            helpers_sha256={name:sha(ROOT/'practice'/name) for name in ['check_cross_bank_drafts_03.py','prepare_cross_bank_03_ui.py','finalize_cross_bank_drafts_03.py','check_draft_batch_grading.mjs','render_draft_batch.py','check_cross_bank_draft_ids_v2.mjs']},
            all_pair_semantic_review_complete=False,fully_duplicate_free=False,full_track_review_complete=False,
            production_or_app_database_writes=0,approval_received=False,applied=False,seeded=False,deployed=False)
write(OUT/'review.json',review)
validation=read(ROOT/'lecture-review-validation.json')
validation['question_cross_bank_draft_batch_03']={**{k:v for k,v in review.items() if k not in ['source_sha256','evidence_sha256','helpers_sha256','report_sha256','catalog_sha256']},
                                               'report':report.name,'evidence':'practice/runtime-evidence/question-cross-bank-drafts-03/review.json'}
validation['latest_completed_release']=dict(commit='644a09776841a8ec214662274d9a89a51a712897',
    report='../../../docs/releases/2026-12-05-ai-sql-graph.md',articles=9,new_article_ids=3,new_concepts=2,
    workflow='https://github.com/duan-n2d/learning-os/actions/runs/47473419607',
    existing_IDs_removed=0,exact_published_articles_verified=9,seeded=True,deployed=True,
    excludes_batch_03_drafts=True,full_track_review_complete=False)
write(ROOT/'lecture-review-validation.json',validation)
print(json.dumps(dict(passed=True,total_proposals=47,additional_written=18,remaining=24,source_changes=0,live_ID_changes=0)))
