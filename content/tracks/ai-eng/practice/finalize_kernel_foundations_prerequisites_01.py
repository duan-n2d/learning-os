"""Append a teaching transition and map three kernel proposals without live edits."""
import hashlib
import json
from pathlib import Path
import yaml
from apply_card_stage_review import inventories

ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
PHASE='kernel-foundations-prerequisite-review-01';OUT=E/PHASE
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

assert not (OUT/'transition.json').exists(),'Preserve prior transition'
before=read(OUT/'before.json');native=read(OUT/'native.json');render=read(OUT/'render.json');section=read(OUT/'section-render.json')
assert native['passed'] and len(native['python_blocks'])==3 and len(native['boundary_cases'])==47
assert native['preserved_existing_python_blocks']==len(native['preserved_blocks_reexecuted'])==4
assert len(native['draft_fixture_transfers'])==3 and native['all_batch_topics_taught_cumulatively']
assert native['preserved_HTTP_fixture_threads_remaining']==0 and native['preserved_HTTP_fixture_ports_closed']
assert native['helper_sha256']==sha(ROOT/'practice/check_kernel_foundations_prerequisites_01.py')
assert render['passed'] and len(render['cases'])==12 and not render['page_errors']
assert render['all_api_requests_intercepted'] and render['real_database_writes']==render['real_ai_requests']==0
assert section['passed'] and len(section['cases'])==3 and not section['page_errors']
assert section['api_GETs_only'] and section['real_database_writes']==section['real_ai_requests']==0
assert section['helper_sha256']==sha(ROOT/'practice/render_kernel_foundations_sections_01.py')
for row in section['cases']:
    assert row['article_DOM_instances']==row['heading_DOM_instances']==1
    assert sha(OUT/row['screenshot'])==row['sha256']
for proof in [render,section]:
    for n,h in proof['ui_sha256'].items():assert sha(ROOT.parents[2]/n)==h
for n,h in render['screenshots_sha256'].items():assert sha(OUT/n)==h
assert read(OUT/'commands.json')==dict(validate=0,content_check=0)
assert read(OUT/'node-ids.json')==dict(passed=True,current_questions_compared=350,proposed_ids_verified=29,current_ids_changed=0,applied=False)
ids=read(OUT/'node-ids-all.json');assert ids['passed'] and ids['total_proposed_IDs_verified']==74 and ids['live_ID_changes']==0
index=read(E/'teaching-review-chain.json');assert len(index['phases'])==16
assert index['phases'][-1]['receipt']==before['parent_receipt']
assert sha(E/before['parent_receipt'])==before['parent_receipt_sha256']
source={n:sha(ROOT/n) for n in before['source_sha256']}
changes={n:dict(before=h,after=source[n]) for n,h in before['source_sha256'].items() if source[n]!=h}
assert set(changes)==set(before['before_copies']) and len(changes)==2
assert native['source_sha256']==render['source_sha256']==section['source_sha256']=={n:source[n] for n in changes}
for n,copy in before['before_copies'].items():assert sha(OUT/copy)==changes[n]['before']
for n,h in before['pending_draft_sha256'].items():assert sha(ROOT/n)==h
cards,questions=inventories();baseline=read(E/'b1-card-review/before.json')
assert cards==baseline['card_inventory'] and questions==baseline['question_ids'] and len(cards)==324 and len(questions)==350

proposal=E/'question-kernel-replacement-drafts-01'
assert sha(proposal/'verification.json')==before['prior_proposal_verification_sha256']
grade=read(proposal/'draft-worker-grading.json');ui=read(proposal/'draft-render.json');proposal_native=read(proposal/'native.json')
draft_name='question-kernel-replacement-drafts-01.json';drafts=read(ROOT/draft_name)['drafts']
assert grade['passed'] and grade['checks']==30 and ui['passed'] and len(ui['cases'])==18
assert grade['draft_sha256']==ui['draft_sha256']==sha(ROOT/draft_name)
assert grade['worker_sha256']==sha(ROOT.parents[2]/'worker/exam.ts')
for n,h in ui['ui_sha256'].items():assert sha(ROOT.parents[2]/n)==h
write(OUT/'proposal-prior-checks.json',dict(scope='Reuse exact unchanged question payloads and Worker/UI sources, not a rerun',
    prior_sha256={f'question-kernel-replacement-drafts-01/{n}':sha(proposal/n) for n in ['verification.json','native.json','draft-worker-grading.json','draft-render.json']},
    worker_checks=30,proposal_presentations=18,rerun=False,known_visual_limit='Chat bubble overlaps part of final feedback in the mobile proposal screenshot.'))

headings={36:'B1: timeout, ledger và kết quả đã lưu',43:'B1: liên kết trùng bắc cầu trước khi chia tập',49:'B1: số fold khả thi phụ thuộc nhãn theo nhóm'}
required={36:['error-handling'],43:['ml-workflow-splits','baseline-metrics','leakage-overfitting'],49:['ml-workflow-splits','baseline-metrics','leakage-overfitting']}
mapping_path=ROOT/'question-draft-assessment-map-09.json';assert sha(mapping_path)==before['prior_map_sha256']
mapping=read(mapping_path);assert len(mapping['rows'])==71
mapped={(r['bank'],r['number']):r for r in proposal_native['mappings']}
for draft in drafts:
    key=(draft['bank'],draft['number']);m=mapped[key]
    mapping['rows'].append(dict(bank=key[0],number=key[1],old_id=m['old_id'],proposed_new_id=m['proposed_new_id'],
        domain='foundations',difficulty=draft['question']['difficulty'],stage='B1',required_lessons=required[key[1]],
        required_readings=draft['prerequisite_targets'],required_sections=[headings[key[1]]],earliest_checkpoint=draft['proposed_earliest_checkpoint'],
        optional=False,draft_file=draft_name,question_applied=False,runtime_checkpoint_filter_enforced=False))
assert len(mapping['rows'])==len({r['proposed_new_id'] for r in mapping['rows']})==len({r['old_id'] for r in mapping['rows']})==74
assert sum(r['optional'] for r in mapping['rows'])==3
path=yaml.safe_load((ROOT/'path.yaml').read_text(encoding='utf-8'))
positions={lesson['id']:i for i,lesson in enumerate(l for c in path['chapters'] for l in c['lessons'])};assert len(positions)==71
for row in mapping['rows']:
    assert row['earliest_checkpoint'] in positions
    assert all(positions[lesson]<positions[row['earliest_checkpoint']] for lesson in row['required_lessons'])
    assert all((ROOT/n).is_file() for n in row['required_readings'])
    for heading in row.get('required_sections',[]):assert any('\n## '+heading+'\n' in (ROOT/n).read_text(encoding='utf-8') for n in row['required_readings'])
mapping.update(scope='Proposed map for all 74 current unapplied drafts; not all 350 live questions',previous_map=mapping_path.name,
    previous_map_sha256=sha(mapping_path),all_current_proposals_mapped=True,selected_prerequisite_topics_taught=before['selected_targets'])
mapping['source_sha256']={n:sha(ROOT/n) for n in mapping['source_sha256']};mapping['source_sha256'][draft_name]=sha(ROOT/draft_name)
new_map=ROOT/'question-draft-assessment-map-10.json';assert not new_map.exists();write(new_map,mapping);write(OUT/'assessment-map.json',mapping)
scope_path=E/'question-projected-scope-review-01/review.json';assert sha(scope_path)==before['prior_scope_review_sha256']
scope=read(scope_path);targets=scope['cumulative_new_targets'];assert len(targets)==38
for target in targets:
    key=(target['bank'],target['number'])
    if key in mapped:
        target.update(full_draft_written=True,draft_file=draft_name,proposed_new_id=mapped[key]['proposed_new_id'],
            prerequisite_teaching_complete=True,prerequisite_evidence='practice/runtime-evidence/'+PHASE+'/native.json')
    else:target.update(full_draft_written=False,prerequisite_teaching_complete=False)
assert sum(t['full_draft_written'] for t in targets)==3
catalog=ROOT/'question-kernel-draft-progress-01.json';assert not catalog.exists()
write(catalog,dict(scope='38 additional kernel targets: 3 drafted and taught, 35 unwritten; original 71 proposals unchanged',
    previous_scope_review_sha256=sha(scope_path),targets=targets,total_current_drafts=74,new_drafts_written=3,new_drafts_taught=3,
    unwritten_targets=35,full_track_review_complete=False,fully_duplicate_free=False,applied=False))
report=ROOT/'kernel-foundations-prerequisite-review-01.md';assert report.is_file()
receipt=dict(passed=True,kind='kernel-foundation-prerequisite-teaching',before_snapshot_sha256=sha(OUT/'before.json'),
    parent_chain_sha256=before['parent_receipt_sha256'],source_changes=changes,source_sha256=source,
    card_ID_changes=0,question_ID_changes=0,article_ID_changes=0,pending_draft_bindings=before['pending_draft_sha256'],
    additional_helper_sha256={n:sha(ROOT/'practice'/n) for n in ['prepare_kernel_foundations_prerequisites_01.py',Path(__file__).name,'render_kernel_foundations_sections_01.py','check_question_draft_ids_v3.mjs']},
    evidence_sha256={p.relative_to(OUT).as_posix():sha(p) for p in OUT.rglob('*') if p.is_file()},
    report_sha256=sha(report),catalog_sha256=sha(catalog),assessment_map_sha256=sha(new_map),
    added_python_blocks=3,preserved_existing_python_blocks=4,boundary_cases=47,draft_fixture_transfers=3,article_presentations=12,
    supplemental_viewports=3,assessment_map_rows=74,unwritten_targets=35,proposal_checks_reused=True,
    runtime_checkpoint_filter_enforced=False,full_track_review_complete=False,fully_duplicate_free=False,seeded=False,deployed=False)
write(OUT/'transition.json',receipt)
index['phases'].append(dict(receipt=PHASE+'/transition.json',receipt_sha256=sha(OUT/'transition.json'),native_helper='check_kernel_foundations_prerequisites_01.py',
    render_helper='render_library_revision_v4.py',python_blocks=3,article_presentations=12))
write(E/'teaching-review-chain.json',index)
print(json.dumps(dict(passed=True,teaching_phase=17,articles=2,added_blocks=3,preserved_blocks=4,boundary_cases=47,mapped_proposals=74,unwritten_targets=35)))
