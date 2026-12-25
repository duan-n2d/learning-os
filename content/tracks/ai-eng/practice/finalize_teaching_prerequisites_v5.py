"""Append a selected-topic transition and count cumulative batch teaching coverage."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import yaml
from apply_card_stage_review import inventories

ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('config');args=parser.parse_args()
    assert Path(args.config).name==args.config and args.config.endswith('.json')
    config_path=ROOT/'practice'/args.config;config=read(config_path)
    phase=config['phase'];assert re.fullmatch(r'[a-z0-9-]+',phase)
    OUT=E/phase;batch=config['batch'];assert re.fullmatch(r'[0-9]{2}',batch)
    assert not (OUT/'transition.json').exists(),'Keep prior transition before rerunning'
    before=read(OUT/'before.json');native=read(OUT/'native.json');render=read(OUT/'render.json')
    assert native['passed'] and len(native['python_blocks'])==config['python_blocks']
    assert native['helper_sha256']==sha(ROOT/'practice'/config['native_helper'])
    assert len(native['boundary_cases'])==config['boundary_cases']
    assert len(native['draft_fixture_transfers'])==len(config['details'])
    assert native['all_batch_topics_taught_cumulatively']==config['all_batch_topics_taught_cumulatively']
    assert native['preserved_existing_python_blocks']==config['preserved_existing_python_blocks']
    assert render['passed'] and len(render['cases'])==6*len(before['before_copies']) and not render['page_errors']
    assert read(OUT/'commands.json')==dict(validate=0,content_check=0)
    assert read(OUT/'node-ids.json')==dict(passed=True,current_questions_compared=350,proposed_ids_verified=29,current_ids_changed=0,applied=False)
    ids=read(OUT/'node-ids-all.json');assert ids['passed'] and ids['total_proposed_IDs_verified']==config['total_proposals'] and ids['live_ID_changes']==0
    if config.get('process_cleanup') is not None:
        assert read(OUT/'process-cleanup.json')==config['process_cleanup']
    else:
        assert native['background_course_services_started'] is False
    index=read(E/'teaching-review-chain.json');assert len(index['phases'])==config['prior_phase_count']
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
    extra_helpers=[]
    for name,field in config.get('fixture_helper_bindings',{}).items():
        assert Path(name).name==name and native[field]==sha(ROOT/'practice'/name)
        extra_helpers.append(name)
    if config.get('supplemental_render_helper'):
        helper=config['supplemental_render_helper'];assert Path(helper).name==helper
        supplemental=read(OUT/'section-render.json')
        assert supplemental['passed'] and not supplemental['page_errors']
        assert supplemental['helper_sha256']==sha(ROOT/'practice'/helper)
        assert supplemental['source_sha256']==native['source_sha256']
        assert supplemental['api_GETs_only'] and supplemental['real_database_writes']==supplemental['real_ai_requests']==0
        assert len(supplemental['cases'])==config['supplemental_render_cases']
        for row in supplemental['cases']:
            assert row['article_DOM_instances']==row['heading_DOM_instances']==1
            assert sha(OUT/row['screenshot'])==row['sha256']
        for name,digest in supplemental['ui_sha256'].items():assert sha(ROOT.parents[2]/name)==digest
        extra_helpers.append(helper)
    cards,questions=inventories();original=read(E/'b1-card-review/before.json')
    assert cards==original['card_inventory'] and questions==original['question_ids'] and len(cards)==324 and len(questions)==350
    proposal=E/('question-cross-bank-drafts-'+batch)
    assert sha(proposal/'review.json')==before['prior_proposal_review_sha256']
    grading=read(proposal/'draft-worker-grading.json');ui=read(proposal/'draft-render.json')
    full_batch=read(ROOT/('question-cross-bank-drafts-'+batch+'.json'))['drafts']
    assert grading['passed'] and ui['passed'] and grading['checks']==10*len(full_batch) and len(ui['cases'])==6*len(full_batch)
    draft_name='question-cross-bank-drafts-'+batch+'.json'
    assert grading['draft_sha256']==ui['draft_sha256']==sha(ROOT/draft_name)
    assert grading['worker_sha256']==sha(ROOT.parents[2]/'worker/exam.ts')
    for name,digest in ui['ui_sha256'].items():assert sha(ROOT.parents[2]/name)==digest
    write(OUT/'proposal-prior-checks.json',dict(scope='Reuse exact unchanged proposal/Worker/UI inputs; not a rerun',
        prior_sha256={f'question-cross-bank-drafts-{batch}/{name}':sha(proposal/name) for name in ['review.json','draft-worker-grading.json','draft-render.json']},
        worker_checks=grading['checks'],proposal_presentations=len(ui['cases']),rerun=False,full_Worker_HTTP_auth_D1_tested=False))

    old_map=ROOT/('question-draft-assessment-map-'+config['previous_map']+'.json');mapping=read(old_map)
    mapping['previous_map']=old_map.name;mapping['previous_map_sha256']=sha(old_map)
    details={(row['bank'],row['number']):row for row in config['details']}
    assert len(details)==len(config['details'])
    drafts=[d for d in full_batch if (d['bank'],d['number']) in details]
    assert len(drafts)==len(details)
    assert {tuple(key) for key in native['selected_targets']}==set(details)
    assert {tuple(key) for key in before['selected_targets']}==set(details)
    proposal_native=read(proposal/'native.json');mapped={(row['bank'],row['number']):row for row in proposal_native['mappings']}
    for d in drafts:
        key=(d['bank'],d['number']);q=d['question']
        bank=yaml.safe_load((ROOT/f"questions/{d['bank']}.yaml").read_text(encoding='utf-8-sig'))
        row=dict(old_id=mapped[key]['old_id'],proposed_new_id=mapped[key]['proposed_new_id'],domain=bank['domain'],difficulty=q['difficulty'],
                 **details[key],optional=False,draft_file=draft_name,question_applied=False,runtime_checkpoint_filter_enforced=False)
        assert row['earliest_checkpoint']==d['proposed_earliest_checkpoint']
        mapping['rows'].append(row)
    assert len(mapping['rows'])==len({row['proposed_new_id'] for row in mapping['rows']})==config['mapped_proposals']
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
    total=config['total_proposals'];mapped_total=config['mapped_proposals']
    mapping['scope']=f'Proposed map for {mapped_total} of {total} unapplied drafts; not all 350 live questions'
    mapping['source_sha256']={name:sha(ROOT/name) for name in mapping['source_sha256']}
    mapping['source_sha256'][draft_name]=sha(ROOT/draft_name)
    mapping['selected_prerequisite_topics_taught']=[list(key) for key in details]
    mapping['all_current_proposals_mapped']=mapped_total==total
    new_map=ROOT/('question-draft-assessment-map-'+config['new_map']+'.json');assert not new_map.exists();write(new_map,mapping)
    lines=[f'# Đề xuất map{mapped_total}/{total} nháp sau prerequisite — chưa áp dụng','',
           'Giữ mapping trước và thêm các hàng đã có chủ đề chuẩn bị; kiểm lesson trước checkpoint, reading/section và source hash hiện hành. Ba hàng graph vẫn tùy chọn. Chưa ánh xạ toàn350 câu hoặc triển khai lọc chapter vào app.','',
           '| Câu | Bậc | Lesson cần học | Mốc sớm nhất | Tùy chọn |','|---|---|---|---|---|']
    for row in mapping['rows']:lines.append(f"| {row['bank']} #{row['number']} | {row['stage']} | {', '.join(row['required_lessons'])} | {row['earliest_checkpoint']} | {'có' if row['optional'] else 'không'} |")
    lines+=['',f'Nguồn chi tiết: [JSON hiện hành]({new_map.name}), [review bài giảng]({config["report"]}). Các bản map/receipt trước giữ nguyên.','']
    new_map.with_suffix('.md').write_text('\n'.join(lines),encoding='utf-8');write(OUT/'assessment-map.json',mapping)
    old_catalog=ROOT/('question-cross-bank-draft-progress-'+config['previous_catalog']+'.json');catalog=read(old_catalog)
    assert native['prior_catalog_sha256']==sha(old_catalog)
    catalog['previous_catalog']=old_catalog.name;catalog['previous_catalog_sha256']=sha(old_catalog)
    for row in catalog['targets']:
        if (row['bank'],row['number']) in details:
            assert row['full_draft_written'] and not row['prerequisite_teaching_complete']
            row.update(prerequisite_teaching_complete=True,prerequisite_evidence='practice/runtime-evidence/'+phase+'/native.json')
    taught=sum(row.get('prerequisite_teaching_complete',False) for row in catalog['targets'])
    assert taught==config['taught_additional_targets']
    assert sum(not row['full_draft_written'] for row in catalog['targets'])==config['remaining_targets']
    written=sum(row['full_draft_written'] for row in catalog['targets'])
    assert written-taught==config['remaining_untaught_drafts']
    batch_keys={(d['bank'],d['number']) for d in full_batch}
    batch_catalog=[row for row in catalog['targets'] if (row['bank'],row['number']) in batch_keys]
    assert len(batch_catalog)==len(full_batch)
    all_batch_topics_taught=all(row.get('prerequisite_teaching_complete',False) for row in batch_catalog)
    assert all_batch_topics_taught==config['all_batch_topics_taught_cumulatively']
    catalog.update(scope=f'{written} of 42 additional targets drafted; {taught} prerequisite topics taught; {config["remaining_targets"]} remain unwritten; no live changes',
                   additional_draft_prerequisites_taught=taught,additional_drafts_missing_prerequisites=written-taught)
    new_catalog=ROOT/('question-cross-bank-draft-progress-'+config['new_catalog']+'.json');assert not new_catalog.exists();write(new_catalog,catalog)
    report=ROOT/config['report']
    receipt=dict(passed=True,kind=config['kind'],before_snapshot_sha256=sha(OUT/'before.json'),
        parent_chain_sha256=before['parent_receipt_sha256'],source_changes=changes,source_sha256=source,
        card_ID_changes=0,question_ID_changes=0,article_ID_changes=0,pending_draft_bindings=before['pending_draft_sha256'],
        additional_helper_sha256={name:sha(ROOT/'practice'/name) for name in [config['prepare_helper'],Path(__file__).name,'check_cross_bank_draft_ids_v2.mjs',args.config]+extra_helpers},
        evidence_sha256={p.relative_to(OUT).as_posix():sha(p) for p in OUT.rglob('*') if p.is_file()},
        added_python_blocks=config['python_blocks'],preserved_existing_python_blocks=config['preserved_existing_python_blocks'],draft_fixture_transfers=len(details),
        boundary_cases=config['boundary_cases'],article_presentations=len(render['cases']),proposal_checks_reused=True,assessment_map_rows=mapped_total,
        total_proposals=total,selected_prerequisite_topics_taught=[list(key) for key in details],all_batch_topics_taught=all_batch_topics_taught,
        report_sha256=sha(report),catalog_sha256=sha(new_catalog),
        runtime_checkpoint_filter_enforced=False,full_track_review_complete=False,fully_duplicate_free=False,checkpoint_question_replacements_applied=False,seeded=False,deployed=False)
    write(OUT/'transition.json',receipt)
    index['phases'].append(dict(receipt=phase+'/transition.json',receipt_sha256=sha(OUT/'transition.json'),native_helper=config['native_helper'],render_helper='render_library_revision_v4.py',python_blocks=config['python_blocks'],article_presentations=len(render['cases'])))
    write(E/'teaching-review-chain.json',index)
    validation=read(ROOT/'lecture-review-validation.json')
    validation[config['validation_key']]={k:receipt[k] for k in ['passed','kind','added_python_blocks','preserved_existing_python_blocks','draft_fixture_transfers','boundary_cases','article_presentations','assessment_map_rows','selected_prerequisite_topics_taught','all_batch_topics_taught','runtime_checkpoint_filter_enforced','full_track_review_complete','fully_duplicate_free','seeded','deployed']}
    validation[config['validation_key']].update(report=report.name,evidence='practice/runtime-evidence/'+phase+'/transition.json',committed=False)
    validation['current_additional_proposal_catalog']=dict(catalog=new_catalog.name,additional_full_drafts=written,prerequisites_taught=taught,remaining_targets_without_full_draft=config['remaining_targets'],total_proposals=total,applied=False)
    validation['current_proposal_assessment_map']=dict(map=new_map.name,rows=mapped_total,unmapped_current_proposals=total-mapped_total,optional_rows=3,all_350_live_questions_mapped=False,runtime_checkpoint_filter_enforced=False,applied=False)
    write(ROOT/'lecture-review-validation.json',validation)
    print(json.dumps(dict(passed=True,articles=len(changes),executed_blocks=config['python_blocks'],transfers=len(details),boundary_cases=config['boundary_cases'],presentations=len(render['cases']),map_rows=mapped_total,total_proposals=total,additional_topics_taught=taught,remaining_targets=config['remaining_targets'])))


if __name__=='__main__':main()
