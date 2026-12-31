"""Bind the article transition and version the proposal map/catalog; no seed."""
import hashlib
import json
from pathlib import Path

import yaml
from apply_card_stage_review import inventories

ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
OUT=E/'cross-bank-rag-prerequisite-review-03'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not (OUT/'transition.json').exists(),'Keep prior transition before rerunning'
before=read(OUT/'before.json');native=read(OUT/'native.json');render=read(OUT/'render.json')
assert native['passed'] and len(native['python_blocks'])==5 and len(native['boundary_cases'])==49
assert len(native['draft_fixture_transfers'])==5 and native['preserved_existing_python_blocks']==7
assert render['passed'] and len(render['cases'])==18 and not render['page_errors']
assert read(OUT/'commands.json')==dict(validate=0,content_check=0)
assert read(OUT/'node-ids.json')==dict(passed=True,current_questions_compared=350,proposed_ids_verified=29,current_ids_changed=0,applied=False)
ids=read(OUT/'node-ids-all.json');assert ids['passed'] and ids['total_proposed_IDs_verified']==47 and ids['live_ID_changes']==0
index=read(E/'teaching-review-chain.json');assert len(index['phases'])==10
assert index['phases'][-1]['receipt']==before['parent_receipt']
assert sha(E/before['parent_receipt'])==before['parent_receipt_sha256']
source={name:sha(ROOT/name) for name in before['source_sha256']}
changes={name:dict(before=digest,after=source[name]) for name,digest in before['source_sha256'].items() if source[name]!=digest}
assert set(changes)==set(before['before_copies'])
assert native['source_sha256']==render['source_sha256']=={name:source[name] for name in changes}
for name,copy in before['before_copies'].items():assert sha(OUT/copy)==changes[name]['before']
for name,digest in before['pending_draft_sha256'].items():assert sha(ROOT/name)==digest
for name,digest in render['ui_sha256'].items():assert sha(ROOT.parents[2]/name)==digest
for name,digest in render['screenshots_sha256'].items():assert sha(OUT/name)==digest
cards,questions=inventories();original=read(E/'b1-card-review/before.json')
assert cards==original['card_inventory'] and questions==original['question_ids']
assert len(cards)==324 and len(questions)==350

# Reuse frozen question grading/UI only after proving every bound input is identical.
proposal=E/'question-cross-bank-drafts-03'
assert sha(proposal/'review.json')==before['prior_proposal_review_sha256']
grading=read(proposal/'draft-worker-grading.json');ui=read(proposal/'draft-render.json')
assert grading['passed'] and grading['checks']==50 and ui['passed'] and len(ui['cases'])==30
assert grading['draft_sha256']==ui['draft_sha256']==sha(ROOT/'question-cross-bank-drafts-03.json')
assert grading['worker_sha256']==sha(ROOT.parents[2]/'worker/exam.ts')
for name,digest in ui['ui_sha256'].items():assert sha(ROOT.parents[2]/name)==digest
write(OUT/'proposal-prior-checks.json',dict(scope='Reuse exact unchanged proposal/Worker/UI inputs; not a rerun',
    prior_sha256={f'question-cross-bank-drafts-03/{name}':sha(proposal/name) for name in ['review.json','draft-worker-grading.json','draft-render.json']},
    worker_checks=50,proposal_presentations=30,rerun=False,full_Worker_HTTP_auth_D1_tested=False))

old_map=ROOT/'question-draft-assessment-map-03.json';mapping=read(old_map)
mapping['previous_map']=old_map.name;mapping['previous_map_sha256']=sha(old_map)
details={
    ('llm-basics',37):dict(stage='B2',required_lessons=['llm-prompt-structured','llm-eval-baseline'],required_readings=['library/structured-contracts-eval.md'],required_sections=['Exact-match cần giữ alignment theo record'],earliest_checkpoint='llm-apps-checkpoint'),
    ('rag',50):dict(stage='B3',required_lessons=['rag-chunk-retrieve'],required_readings=['library/retrieval-worked-example.md'],required_sections=['Vector đồ chơi để tính tay'],earliest_checkpoint='rag-checkpoint'),
    ('rag',47):dict(stage='B3',required_lessons=['rag-vector-db','rag-budget-evaluation'],required_readings=['library/vector-search-and-rag-cheatsheet.md'],required_sections=['P95 gộp phải giữ population request'],earliest_checkpoint='rag-data-checkpoint'),
    ('rag',10):dict(stage='B3',required_lessons=['rag-eval-failures'],required_readings=['library/retrieval-worked-example.md'],required_sections=['nDCG giữ mức độ relevant và vị trí'],earliest_checkpoint='rag-checkpoint'),
    ('rag',49):dict(stage='B3',required_lessons=['metadata-and-acl','rag-budget-evaluation'],required_readings=['library/retrieval-worked-example.md','library/ingestion-acl-freshness.md'],required_sections=['Chọn bằng chứng theo coverage trong ngân sách'],earliest_checkpoint='rag-data-checkpoint')}
drafts=read(ROOT/'question-cross-bank-drafts-03.json')['drafts']
native_draft=read(proposal/'native.json');id_map={(row['bank'],row['number']):row for row in native_draft['mappings']}
for d in drafts:
    key=(d['bank'],d['number']);q=d['question'];bank=yaml.safe_load((ROOT/f"questions/{d['bank']}.yaml").read_text(encoding='utf-8-sig'))
    row=dict(bank=d['bank'],number=d['number'],old_id=id_map[key]['old_id'],proposed_new_id=id_map[key]['proposed_new_id'],domain=bank['domain'],difficulty=q['difficulty'],
             **details[key],optional=False,draft_file='question-cross-bank-drafts-03.json',question_applied=False,runtime_checkpoint_filter_enforced=False)
    mapping['rows'].append(row)
assert len(mapping['rows'])==47 and len({row['proposed_new_id'] for row in mapping['rows']})==47
assert sum(row['optional'] for row in mapping['rows'])==3
path=yaml.safe_load((ROOT/'path.yaml').read_text(encoding='utf-8-sig'))
lessons=[lesson for chapter in path['chapters'] for lesson in chapter['lessons']]
positions={lesson['id']:i for i,lesson in enumerate(lessons)};assert len(positions)==71
for row in mapping['rows']:
    assert row['earliest_checkpoint'] in positions
    assert all(positions[lesson]<positions[row['earliest_checkpoint']] for lesson in row['required_lessons'])
    for reading in row['required_readings']:assert (ROOT/reading).is_file()
    for heading in row.get('required_sections',[]):
        assert any('\n## '+heading+'\n' in (ROOT/reading).read_text(encoding='utf-8') for reading in row['required_readings'])
mapping['scope']='Proposed map for 47 unapplied drafts, current article versions; not a map for all 350 live questions'
mapping['source_sha256']={name:sha(ROOT/name) for name in mapping['source_sha256']}
mapping['source_sha256']['question-cross-bank-drafts-03.json']=sha(ROOT/'question-cross-bank-drafts-03.json')
mapping['five_RAG_LLM_prerequisite_topics_taught']=True
new_map=ROOT/'question-draft-assessment-map-04.json';assert not new_map.exists();write(new_map,mapping)
lines=['# Đề xuất map47 nháp sau prerequisite — chưa áp dụng','',
       'Map04 giữ42 hàng trước và thêm5 hàng RAG/LLM. Đối chiếu lesson trước checkpoint, reading/section và source hash hiện hành;3 hàng graph vẫn tùy chọn. Không ánh xạ toàn350 câu hoặc triển khai lọc chapter vào app.','',
       '| Câu | Bậc | Lesson cần học | Mốc sớm nhất | Tùy chọn |','|---|---|---|---|---|']
for row in mapping['rows']:lines.append(f"| {row['bank']} #{row['number']} | {row['stage']} | {', '.join(row['required_lessons'])} | {row['earliest_checkpoint']} | {'có' if row['optional'] else 'không'} |")
lines+=['','Nguồn chi tiết: [JSON map04](question-draft-assessment-map-04.json), [review ba bài](cross-bank-rag-prerequisite-review-03.md). Đây là kế hoạch yêu cầu đọc, không khẳng định domain test hiện tại tự chọn đúng lesson. Các bản map03 và receipt cũ giữ nguyên.','']
(ROOT/'question-draft-assessment-map-04.md').write_text('\n'.join(lines),encoding='utf-8')
write(OUT/'assessment-map.json',mapping)

old_catalog=ROOT/'question-cross-bank-draft-progress-05.json';catalog=read(old_catalog)
catalog['previous_catalog']=old_catalog.name;catalog['previous_catalog_sha256']=sha(old_catalog)
for row in catalog['targets']:
    if (row['bank'],row['number']) in details:
        assert row['full_draft_written'] and not row['prerequisite_teaching_complete']
        row.update(prerequisite_teaching_complete=True,prerequisite_evidence='practice/runtime-evidence/cross-bank-rag-prerequisite-review-03/native.json')
assert sum(row.get('prerequisite_teaching_complete',False) for row in catalog['targets'])==18
catalog.update(scope='18 of 42 additional targets drafted and prerequisite topics taught; 24 remain unwritten; no live changes',
               additional_draft_prerequisites_taught=18,additional_drafts_missing_prerequisites=0)
new_catalog=ROOT/'question-cross-bank-draft-progress-06.json';assert not new_catalog.exists();write(new_catalog,catalog)

report=ROOT/'cross-bank-rag-prerequisite-review-03.md'
receipt=dict(passed=True,kind='three-article-RAG-LLM-prerequisite-teaching-transition',
    before_snapshot_sha256=sha(OUT/'before.json'),parent_chain_sha256=before['parent_receipt_sha256'],
    source_changes=changes,source_sha256=source,card_ID_changes=0,question_ID_changes=0,article_ID_changes=0,
    pending_draft_bindings=before['pending_draft_sha256'],
    additional_helper_sha256={name:sha(ROOT/'practice'/name) for name in ['prepare_rag_prerequisites_03.py','finalize_rag_prerequisites_03.py','check_cross_bank_draft_ids_v2.mjs']},
    evidence_sha256={p.name:sha(p) for p in OUT.iterdir() if p.is_file()},
    added_python_blocks=4,revised_python_blocks=1,preserved_existing_python_blocks=7,draft_fixture_transfers=5,
    boundary_cases=49,article_presentations=18,proposal_checks_reused=True,assessment_map_rows=47,
    five_RAG_LLM_prerequisite_topics_taught=True,report_sha256=sha(report),catalog_sha256=sha(new_catalog),
    runtime_checkpoint_filter_enforced=False,full_track_review_complete=False,fully_duplicate_free=False,
    checkpoint_question_replacements_applied=False,seeded=False,deployed=False)
write(OUT/'transition.json',receipt)
index['phases'].append(dict(receipt='cross-bank-rag-prerequisite-review-03/transition.json',receipt_sha256=sha(OUT/'transition.json'),
    native_helper='check_rag_prerequisites_03.py',render_helper='render_library_revision_v4.py',python_blocks=5,article_presentations=18))
write(E/'teaching-review-chain.json',index)
validation=read(ROOT/'lecture-review-validation.json')
validation['cross_bank_RAG_LLM_prerequisite_teaching_transition_03']={k:receipt[k] for k in ['passed','kind','added_python_blocks','revised_python_blocks','preserved_existing_python_blocks','draft_fixture_transfers','boundary_cases','article_presentations','assessment_map_rows','five_RAG_LLM_prerequisite_topics_taught','runtime_checkpoint_filter_enforced','full_track_review_complete','fully_duplicate_free','seeded','deployed']}
validation['cross_bank_RAG_LLM_prerequisite_teaching_transition_03'].update(report=report.name,evidence='practice/runtime-evidence/cross-bank-rag-prerequisite-review-03/transition.json',committed=False)
validation['current_additional_proposal_catalog']=dict(catalog=new_catalog.name,additional_full_drafts=18,prerequisites_taught=18,remaining_targets_without_full_draft=24,total_proposals=47,applied=False)
validation['current_proposal_assessment_map']=dict(map=new_map.name,rows=47,optional_rows=3,all_350_live_questions_mapped=False,runtime_checkpoint_filter_enforced=False,applied=False)
write(ROOT/'lecture-review-validation.json',validation)
print(json.dumps(dict(passed=True,articles=3,executed_blocks=5,transfers=5,boundary_cases=49,presentations=18,map_rows=47,additional_topics_taught=18,remaining_targets=24)))
