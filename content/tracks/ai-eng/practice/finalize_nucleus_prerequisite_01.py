"""Append teaching phase 19; keep historical receipts and all prior drafts intact."""
from pathlib import Path
import hashlib,json,yaml
from apply_card_stage_review import inventories

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';PHASE='kernel-nucleus-prerequisite-review-01';O=E/PHASE
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    assert not (O/'transition.json').exists()
    before=read(O/'before.json');native=read(O/'native.json');render=read(O/'render.json');grade=read(O/'draft-worker-grading.json');ui=read(O/'draft-render.json');sections=read(O/'section-render.json')
    assert read(O/'commands.json')==dict(validate=0,content_check=0)
    assert native['passed'] and native['probability_table_threshold_cases']==2860 and native['invalid_input_cases']==6
    for p in [render,ui,sections]:assert p['passed'] and not p['page_errors']
    assert len(render['cases'])==len(ui['cases'])==6 and len(sections['cases'])==2 and grade['checks']==10
    assert grade['draft_sha256']==ui['draft_sha256']==sha(R/'question-kernel-replacement-drafts-02.json')
    assert grade['worker_sha256']==sha(R.parents[2]/'worker/exam.ts')
    for p in [render,ui]:
        for n,h in p['ui_sha256'].items():assert sha(R.parents[2]/n)==h
        for n,h in p['screenshots_sha256'].items():assert sha(O/n)==h
    for row in sections['cases']:assert sha(O/row['screenshot'])==row['sha256']
    source={n:sha(R/n) for n in before['source_sha256']};changes={n:dict(before=h,after=source[n]) for n,h in before['source_sha256'].items() if source[n]!=h}
    assert set(changes)=={'library/attention-and-context.md'}
    assert native['source_sha256']==render['source_sha256']=={n:source[n] for n in changes}
    assert sections['source_sha256']==source['library/attention-and-context.md']
    assert all(sha(R/n)==h for n,h in before['pending_draft_sha256'].items())
    cards,questions=inventories();baseline=read(E/'b1-card-review/before.json')
    assert cards==baseline['card_inventory'] and questions==baseline['question_ids'] and len(cards)==324 and len(questions)==350
    index=read(E/'teaching-review-chain.json');assert sha(E/'teaching-review-chain.json')==before['chain_sha256'] and len(index['phases'])==18
    assert index['phases'][-1]['receipt']==before['parent_receipt'] and sha(E/before['parent_receipt'])==before['parent_receipt_sha256']
    proof=read(E/'question-kernel-replacement-drafts-02/native.json');mapping=proof['mappings'][0]
    oldmap=R/'question-draft-assessment-map-11.json';newmap=R/'question-draft-assessment-map-12.json';assert not newmap.exists()
    m=read(oldmap);assert len(m['rows'])==74
    m['rows'].append(dict(**mapping,domain='llm-basics',difficulty=2,stage='B2',required_lessons=['llm-how-it-works'],required_readings=['library/attention-and-context.md'],required_sections=['B2: đọc top-p bằng một bảng xác suất'],earliest_checkpoint='llm-foundations-checkpoint',optional=False,draft_file='question-kernel-replacement-drafts-02.json',question_applied=False,runtime_checkpoint_filter_enforced=False))
    m.update(scope='Proposed map for 75 unapplied drafts; not all 350 live questions',previous_map=oldmap.name,previous_map_sha256=sha(oldmap),source_sha256={n:sha(R/n) for n in m['source_sha256']})
    path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'));positions={l['id']:i for i,l in enumerate(l for c in path['chapters'] for l in c['lessons'])}
    assert all(all(positions[l]<positions[row['earliest_checkpoint']] for l in row['required_lessons']) for row in m['rows'])
    assert sum(row['optional'] for row in m['rows'])==3;write(newmap,m)
    lines=['# Map 75 proposals (unapplied)','','| Question | Stage | Required lessons | Earliest checkpoint | Optional |','|---|---|---|---|---|']
    lines += [f"| {r['bank']} #{r['number']} | {r['stage']} | {', '.join(r['required_lessons'])} | {r['earliest_checkpoint']} | {r['optional']} |" for r in m['rows']]
    newmap.with_suffix('.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    oldcat=R/'question-kernel-draft-progress-02.json';newcat=R/'question-kernel-draft-progress-03.json';assert not newcat.exists();c=read(oldcat)
    target=next(t for t in c['targets'] if (t['bank'],t['number'])==('llm-basics',14))
    target.update(full_draft_written=True,proposed_new_id=mapping['proposed_new_id'],draft_file='question-kernel-replacement-drafts-02.json',prerequisite_teaching_complete=True,prerequisite_evidence='practice/runtime-evidence/'+PHASE+'/native.json',approval_received=False,applied=False)
    c.update(scope='38 kernel targets: 4 drafted and taught, 34 unwritten; original 71 proposals unchanged',total_current_drafts=75,new_drafts_written=4,new_drafts_taught=4,unwritten_targets=34,previous_catalog=oldcat.name,previous_catalog_sha256=sha(oldcat));write(newcat,c)
    receipt=dict(passed=True,kind='kernel-nucleus-prerequisite-teaching',before_snapshot_sha256=sha(O/'before.json'),parent_chain_sha256=before['parent_receipt_sha256'],source_changes=changes,source_sha256=source,card_ID_changes=0,question_ID_changes=0,article_ID_changes=0,pending_draft_bindings=before['pending_draft_sha256'],additional_helper_sha256={n:sha(R/'practice'/n) for n in ['check_nucleus_prerequisite_01.py','check_question_draft_ids_v4.mjs',Path(__file__).name]},evidence_sha256={p.relative_to(O).as_posix():sha(p) for p in O.rglob('*') if p.is_file()},report_sha256=sha(R/'kernel-nucleus-prerequisite-review-01.md'),assessment_map_sha256=sha(newmap),assessment_map_markdown_sha256=sha(newmap.with_suffix('.md')),catalog_sha256=sha(newcat),added_python_blocks=1,preserved_existing_python_blocks=1,article_presentations=6,supplemental_viewports=2,assessment_map_rows=75,unwritten_targets=34,full_track_review_complete=False,fully_duplicate_free=False,seeded=False,deployed=False)
    write(O/'transition.json',receipt);index['phases'].append(dict(receipt=PHASE+'/transition.json',receipt_sha256=sha(O/'transition.json'),native_helper='check_nucleus_prerequisite_01.py',render_helper='render_library_revision_v4.py',python_blocks=1,article_presentations=6));write(E/'teaching-review-chain.json',index)
    print(json.dumps(dict(passed=True,teaching_phase=19,mapped_proposals=75,unwritten_targets=34,source_changes=1,ID_changes=0)))
if __name__=='__main__':main()
