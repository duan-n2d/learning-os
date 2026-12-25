"""Append a prose-only teaching transition and refresh the 74-row proposal map."""
import hashlib,json
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
PHASE='ledger-reading-clarification-01';OUT=E/PHASE
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

assert not (OUT/'transition.json').exists()
before=read(OUT/'before.json');native=read(OUT/'native.json');render=read(OUT/'render.json');section=read(OUT/'section-render.json')
assert native['passed'] and native['python_blocks']==[] and native['preserved_existing_python_blocks']==3
assert native['runtime_tests_rerun'] is False and native['previous_runtime_boundary_cases']==47
assert native['previous_runtime_receipt_sha256']==sha(E/'kernel-foundations-prerequisite-review-01/native.json')
assert native['helper_sha256']==sha(ROOT/'practice/check_ledger_reading_clarification.py')
assert render['passed'] and len(render['cases'])==6 and not render['page_errors']
assert render['helper_sha256']==sha(ROOT/'practice/render_library_revision_v4.py')
assert render['all_api_requests_intercepted'] and render['real_database_writes']==render['real_ai_requests']==0
assert section['passed'] and len(section['cases'])==1 and not section['page_errors']
assert section['helper_sha256']==sha(ROOT/'practice/render_ledger_reading_clarification.py')
assert section['api_GETs_only'] and section['real_database_writes']==section['real_ai_requests']==0
for row in section['cases']:
    assert row['article_DOM_instances']==row['heading_DOM_instances']==1 and sha(OUT/row['screenshot'])==row['sha256']
for proof in [render,section]:
    for n,h in proof['ui_sha256'].items():assert sha(ROOT.parents[2]/n)==h
for n,h in render['screenshots_sha256'].items():assert sha(OUT/n)==h
assert read(OUT/'commands.json')==dict(validate=0,content_check=0)
assert read(OUT/'node-ids.json')==dict(passed=True,current_questions_compared=350,proposed_ids_verified=29,current_ids_changed=0,applied=False)
ids=read(OUT/'node-ids-all.json');assert ids['passed'] and ids['total_proposed_IDs_verified']==74 and ids['live_ID_changes']==0
index=read(E/'teaching-review-chain.json');assert len(index['phases'])==17
assert index['phases'][-1]['receipt']==before['parent_receipt'] and sha(E/before['parent_receipt'])==before['parent_receipt_sha256']
source={n:sha(ROOT/n) for n in before['source_sha256']}
changes={n:dict(before=h,after=source[n]) for n,h in before['source_sha256'].items() if source[n]!=h}
assert set(changes)==set(before['before_copies'])=={'library/http-api-failures.md'}
for n,copy in before['before_copies'].items():assert sha(OUT/copy)==changes[n]['before']
assert native['source_sha256']==render['source_sha256']==section['source_sha256']=={n:source[n] for n in changes}
for n,h in before['pending_draft_sha256'].items():assert sha(ROOT/n)==h

old_map=ROOT/'question-draft-assessment-map-10.json';assert sha(old_map)==before['previous_map_sha256']
mapping=read(old_map);assert len(mapping['rows'])==74 and sum(r['optional'] for r in mapping['rows'])==3
selected=[r for r in mapping['rows'] if (r['bank'],r['number'])==('foundations',36)];assert len(selected)==1
heading='B1: SQL tối thiểu để chạy ledger';selected[0]['required_sections'].insert(0,heading)
assert '\n## '+heading+'\n' in (ROOT/'library/http-api-failures.md').read_text(encoding='utf-8')
path=yaml.safe_load((ROOT/'path.yaml').read_text(encoding='utf-8'))
positions={l['id']:i for i,l in enumerate(l for c in path['chapters'] for l in c['lessons'])}
for row in mapping['rows']:
    assert all(positions[l]<positions[row['earliest_checkpoint']] for l in row['required_lessons'])
    for h in row.get('required_sections',[]):assert any('\n## '+h+'\n' in (ROOT/n).read_text(encoding='utf-8') for n in row['required_readings'])
mapping.update(previous_map=old_map.name,previous_map_sha256=sha(old_map),reading_clarification_evidence='practice/runtime-evidence/'+PHASE+'/native.json')
mapping['source_sha256']={n:sha(ROOT/n) for n in mapping['source_sha256']}
new_map=ROOT/'question-draft-assessment-map-11.json';assert not new_map.exists();write(new_map,mapping);write(OUT/'assessment-map.json',mapping)
lines=['# Map đề nghị cho74 nháp — chưa áp dụng','',
    'Giữ74 hàng, thêm phần đọc SQL tối thiểu trước ledger cho Foundations36. Graph vẫn có ba hàng tùy chọn. Chưa ánh xạ toàn350 câu live hoặc cưỡng chế bộ lọc chapter ở runtime.','',
    '| Câu | Bậc | Lesson cần học | Mốc sớm nhất | Tùy chọn |','|---|---|---|---|---|']
for row in mapping['rows']:lines.append(f"| {row['bank']} #{row['number']} | {row['stage']} | {', '.join(row['required_lessons'])} | {row['earliest_checkpoint']} | {'có' if row['optional'] else 'không'} |")
lines+=['', '[JSON đầy đủ](question-draft-assessment-map-11.json) · [Bổ sung phần chuẩn bị](ledger-reading-clarification-01.md).','']
new_map.with_suffix('.md').write_text('\n'.join(lines),encoding='utf-8')
old_catalog=ROOT/'question-kernel-draft-progress-01.json';assert sha(old_catalog)==before['previous_catalog_sha256']
catalog=read(old_catalog);assert catalog['new_drafts_taught']==3 and catalog['unwritten_targets']==35
catalog.update(previous_catalog=old_catalog.name,previous_catalog_sha256=sha(old_catalog),reading_clarification_evidence='practice/runtime-evidence/'+PHASE+'/native.json')
for target in catalog['targets']:
    if (target['bank'],target['number'])==('foundations',36):target['additional_prerequisite_evidence']=['practice/runtime-evidence/'+PHASE+'/native.json']
new_catalog=ROOT/'question-kernel-draft-progress-02.json';assert not new_catalog.exists();write(new_catalog,catalog)
report=ROOT/'ledger-reading-clarification-01.md'
receipt=dict(passed=True,kind='ledger-reading-prerequisite-clarification',before_snapshot_sha256=sha(OUT/'before.json'),
    parent_chain_sha256=before['parent_receipt_sha256'],source_changes=changes,source_sha256=source,
    card_ID_changes=0,question_ID_changes=0,article_ID_changes=0,pending_draft_bindings=before['pending_draft_sha256'],
    additional_helper_sha256={n:sha(ROOT/'practice'/n) for n in ['prepare_ledger_reading_clarification.py',Path(__file__).name,'render_ledger_reading_clarification.py','check_question_draft_ids_v3.mjs']},
    evidence_sha256={p.relative_to(OUT).as_posix():sha(p) for p in OUT.rglob('*') if p.is_file()},report_sha256=sha(report),
    assessment_map_sha256=sha(new_map),assessment_map_markdown_sha256=sha(new_map.with_suffix('.md')),catalog_sha256=sha(new_catalog),
    added_python_blocks=0,preserved_existing_python_blocks=3,reused_previous_runtime_checks=47,runtime_tests_rerun=False,
    article_presentations=6,supplemental_viewports=1,assessment_map_rows=74,unwritten_targets=35,
    full_track_review_complete=False,fully_duplicate_free=False,seeded=False,deployed=False)
write(OUT/'transition.json',receipt)
index['phases'].append(dict(receipt=PHASE+'/transition.json',receipt_sha256=sha(OUT/'transition.json'),native_helper='check_ledger_reading_clarification.py',render_helper='render_library_revision_v4.py',python_blocks=0,article_presentations=6))
write(E/'teaching-review-chain.json',index)
print(json.dumps(dict(passed=True,teaching_phase=18,new_code_blocks=0,mapped_proposals=74,unwritten_targets=35)))
