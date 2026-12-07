"""Append one scoped curriculum expansion; preserve every historical receipt."""
from pathlib import Path
import hashlib,json,re,yaml
from apply_card_stage_review import inventories
from check_teaching_review_chain_v2 import verify

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
PHASE='kernel-rag-evidence-review-02';O=E/PHASE
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    assert not (O/'transition.json').exists()
    before=read(O/'before.json');native=read(O/'native.json');render=read(O/'render.json');focus=read(O/'path-render.json')
    assert read(O/'commands.json')==dict(validate=0,content_check=0)
    assert native['passed'] and native['source_metric_cases']==4686 and native['claim_worlds']==44
    assert native['metric_invalid_inputs']==5 and native['claim_counterexample_counts']==[0,5,5,1]
    assert native['helper_sha256']==sha(R/'practice/check_rag_evidence_modules_v2.py')
    assert render['passed'] and len(render['cases'])==6 and not render['page_errors']
    assert focus['passed'] and len(focus['cases'])==6 and len(focus['sections'])==2 and not focus['page_errors']
    for n,h in render['screenshots_sha256'].items():assert sha(O/n)==h
    for row in focus['cases']+focus['sections']:assert sha(O/row['screenshot'])==row['sha256']
    for item,key in [(render,'ui_sha256'),(focus,'UI_sha256')]:
        for n,h in item[key].items():assert sha(R.parents[2]/n)==h
    index=read(E/'teaching-review-chain.json');assert len(index['phases'])==19 and sha(E/'teaching-review-chain.json')==before['chain_sha256']
    historical=verify(require_current=False);assert historical['current_source_sha256']==before['source_sha256']
    assert index['phases'][-1]['receipt']==before['parent_receipt'] and sha(E/before['parent_receipt'])==before['parent_receipt_sha256']
    source={n:sha(R/n) for n in before['source_sha256']}
    changes={n:dict(before=h,after=source[n]) for n,h in before['source_sha256'].items() if source[n]!=h}
    assert set(changes)=={'path.yaml'}
    addition={before['new_article']:sha(R/before['new_article'])};source.update(addition)
    assert native['source_sha256']=={**{n:source[n] for n in changes},**addition} and render['source_sha256']==addition
    assert focus['path_sha256']==source['path.yaml'] and focus['article_sha256']==source[before['new_article']]
    actual={'track.yaml','path.yaml'}
    for kind in ['decks','questions','library','learn']:
        actual.update(p.relative_to(R).as_posix() for p in (R/kind).iterdir() if p.suffix in ['.yaml','.md'])
    assert actual==set(source) and len(actual)==89
    oldpath=yaml.safe_load((O/'path.before.yaml').read_text(encoding='utf-8'));path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
    assert len(path['chapters'])==len(oldpath['chapters'])
    for old,new in zip(oldpath['chapters'],path['chapters']):
        assert {k:v for k,v in old.items() if k!='lessons'}=={k:v for k,v in new.items() if k!='lessons'}
        assert [l for l in new['lessons'] if l['id'] not in before['new_lessons']]==old['lessons']
        assert new['lessons'][-1]==old['lessons'][-1]
    assert all(path[k]==v for k,v in oldpath.items() if k!='chapters')
    cards,questions=inventories();baseline=read(E/'b1-card-review/before.json')
    assert cards==baseline['card_inventory'] and questions==baseline['question_ids'] and len(cards)==324 and len(questions)==350
    assert all(sha(R/n)==h for n,h in before['pending_draft_sha256'].items())
    audit=read(O/'node-ids-all.json');assert audit['passed'] and audit['total_proposed_IDs_verified']==77 and audit['live_ID_changes']==0
    first=E/before['superseded_candidate']['folder'];saved=before['superseded_candidate']
    for n,k in [('native.json','native_sha256'),('render.json','render_sha256'),('draft-render.json','draft_render_sha256'),('draft-worker-grading.json','draft_grading_sha256')]:assert sha(first/n)==saved[k]
    article=R/before['new_article'];previous=(O/'article-first-draft.md').read_text(encoding='utf-8')
    assert sha(O/'article-first-draft.md')==saved['article_sha256']
    assert previous.replace('bốn mẫu số đã đặt tên','ba mẫu số đã đặt tên và điều kiện hit của một query')==article.read_text(encoding='utf-8')
    grade=read(first/'draft-worker-grading.json');ui=read(first/'draft-render.json')
    assert grade['passed'] and grade['checks']==20 and ui['passed'] and len(ui['cases'])==12 and not ui['page_errors']
    draftfile='question-kernel-replacement-drafts-03.json'
    assert grade['draft_sha256']==ui['draft_sha256']==sha(R/draftfile)
    assert grade['worker_sha256']==sha(R.parents[2]/'worker/exam.ts')
    assert ui['worker_grading_sha256']==sha(first/'draft-worker-grading.json')
    for n,h in ui['ui_sha256'].items():assert sha(R.parents[2]/n)==h
    for n,h in ui['screenshots_sha256'].items():assert sha(first/n)==h
    reuse=dict(passed=True,reused_not_rerun=True,phase=first.name,checks=20,presentations=12,draft_sha256=sha(R/draftfile),evidence_sha256={n:sha(first/n) for n in ['draft-worker-grading.json','draft-render.json',*ui['screenshots_sha256']]})
    write(O/'proposal-prior-checks.json',reuse)
    oldmap=R/'question-draft-assessment-map-12.json';newmap=R/'question-draft-assessment-map-13.json';assert not newmap.exists()
    m=read(oldmap);assert len(m['rows'])==75
    headings=re.findall(r'^## (.+)$',article.read_text(encoding='utf-8'),re.M)
    for mapping in native['mappings']:
        i=0 if mapping['number']==37 else 1
        m['rows'].append(dict(**mapping,domain='rag',difficulty=2,stage='B3',required_lessons=[before['new_lessons'][i]],required_readings=[before['new_article']],required_sections=[headings[i]],earliest_checkpoint='rag-checkpoint',optional=False,draft_file=draftfile,question_applied=False,runtime_checkpoint_filter_enforced=False))
    bindings={n:sha(R/n) for n in m['source_sha256']}
    bindings.update({n:sha(R/n) for n in [before['new_article'],'question-kernel-replacement-drafts-02.json',draftfile]})
    m.update(scope='Proposed map for 77 unapplied drafts; not all 350 live questions',previous_map=oldmap.name,previous_map_sha256=sha(oldmap),source_sha256=bindings)
    positions={l['id']:i for i,l in enumerate(l for c in path['chapters'] for l in c['lessons'])}
    assert all(all(positions[l]<positions[row['earliest_checkpoint']] for l in row['required_lessons']) for row in m['rows'])
    assert sum(row['optional'] for row in m['rows'])==3 and m['rows'][:75]==read(oldmap)['rows'];write(newmap,m)
    lines=['# Map 77 proposals (unapplied)','','| Question | Stage | Required lessons | Earliest checkpoint | Optional |','|---|---|---|---|---|']
    lines += [f"| {r['bank']} #{r['number']} | {r['stage']} | {', '.join(r['required_lessons'])} | {r['earliest_checkpoint']} | {r['optional']} |" for r in m['rows']]
    newmap.with_suffix('.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    oldcat=R/'question-kernel-draft-progress-03.json';newcat=R/'question-kernel-draft-progress-04.json';assert not newcat.exists();c=read(oldcat)
    for mapping in native['mappings']:
        target=next(t for t in c['targets'] if (t['bank'],t['number'])==(mapping['bank'],mapping['number']))
        assert not target['full_draft_written']
        target.update(full_draft_written=True,proposed_new_id=mapping['proposed_new_id'],draft_file=draftfile,prerequisite_teaching_complete=True,prerequisite_evidence='practice/runtime-evidence/'+PHASE+'/native.json',approval_received=False,applied=False)
    c.update(scope='38 kernel targets: 6 drafted and taught, 32 unwritten; original 71 proposals unchanged',total_current_drafts=77,new_drafts_written=6,new_drafts_taught=6,unwritten_targets=32,previous_catalog=oldcat.name,previous_catalog_sha256=sha(oldcat));write(newcat,c)
    helpers=['check_rag_evidence_modules_v2.py','render_rag_evidence_guides_v2.py','check_question_draft_ids_v5.mjs','check_teaching_review_chain_v2.py',Path(__file__).name]
    receipt=dict(passed=True,kind='rag-evidence-curriculum-expansion',before_snapshot_sha256=sha(O/'before.json'),parent_chain_sha256=before['parent_receipt_sha256'],source_changes=changes,source_additions=addition,source_sha256=source,card_ID_changes=0,question_ID_changes=0,article_ID_changes=0,added_article_IDs=['evidence-units-and-conditions'],added_path_IDs=before['new_lessons'],pending_draft_bindings={**before['pending_draft_sha256'],draftfile:sha(R/draftfile)},additional_helper_sha256={n:sha(R/'practice'/n) for n in helpers},evidence_sha256={p.relative_to(O).as_posix():sha(p) for p in O.rglob('*') if p.is_file()},report_sha256=sha(R/'kernel-rag-evidence-review-02.md'),assessment_map_sha256=sha(newmap),assessment_map_markdown_sha256=sha(newmap.with_suffix('.md')),catalog_sha256=sha(newcat),added_python_blocks=2,article_presentations=6,Focus_presentations=6,supplemental_viewports=2,reused_question_evidence_phase=first.name,reused_worker_checks=20,reused_question_presentations=12,assessment_map_rows=77,unwritten_targets=32,full_track_review_complete=False,fully_duplicate_free=False,seeded=False,deployed=False)
    write(O/'transition.json',receipt)
    index['phases'].append(dict(receipt=PHASE+'/transition.json',receipt_sha256=sha(O/'transition.json'),native_helper='check_rag_evidence_modules_v2.py',render_helper='render_library_revision_v4.py',python_blocks=2,article_presentations=6));write(E/'teaching-review-chain.json',index)
    result=verify();assert result['passed'] and result['current_source_files']==89
    print(json.dumps(dict(passed=True,teaching_phases=20,source_files=89,mapped_proposals=77,unwritten_targets=32,live_ID_changes=0)))
if __name__=='__main__':main()
