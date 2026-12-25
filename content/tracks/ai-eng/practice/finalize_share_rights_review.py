"""Append phase 25 after independent code, browser, Worker and identity checks."""
from pathlib import Path
import hashlib,json,re,yaml
from apply_card_stage_review import inventories
from check_teaching_review_chain_v7 import verify,verify_share_rights
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';PHASE='kernel-share-rights-review-02';O=E/PHASE
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    assert not (O/'transition.json').exists()
    before=read(O/'before.json');native=read(O/'native.json');render=read(O/'render.json')
    assert read(O/'commands.json')==dict(validate=0,content_check=0)
    assert native['passed'] and render['passed'] and len(render['cases'])==6 and not render['page_errors']
    assert native['helper_sha256']==sha(R/'practice/check_share_rights_module_v2.py')
    for n,h in render['screenshots_sha256'].items():assert sha(O/n)==h
    for n,h in render['ui_sha256'].items():assert sha(R.parents[2]/n)==h
    first=E/before['superseded_candidate']['folder']
    assert sha(first/'native.json')==before['superseded_candidate']['native_sha256']
    assert sha(O/'article-first-candidate.md')==before['superseded_candidate']['article_sha256']
    assert re.findall(rb'^```python\r?\n(.*?)^```',(O/'article-first-candidate.md').read_bytes(),re.M|re.S)==re.findall(rb'^```python\r?\n(.*?)^```',(R/before['new_article']).read_bytes(),re.M|re.S)
    index=read(E/'teaching-review-chain.json');assert len(index['phases'])==24 and sha(E/'teaching-review-chain.json')==before['chain_sha256']
    assert verify(require_current=False)['current_source_sha256']==before['source_sha256']
    assert index['phases'][-1]['receipt']==before['parent_receipt'] and sha(E/before['parent_receipt'])==before['parent_receipt_sha256']
    source={n:sha(R/n) for n in before['source_sha256']}
    changes={n:dict(before=h,after=source[n]) for n,h in before['source_sha256'].items() if source[n]!=h};assert set(changes)=={'path.yaml'}
    addition={before['new_article']:sha(R/before['new_article'])};source.update(addition)
    assert len(source)==93 and all(sha(R/n)==h for n,h in before['pending_draft_sha256'].items())
    oldpath=yaml.safe_load((O/'path.yaml.before').read_text(encoding='utf-8'));path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
    assert len(path['chapters'])==len(oldpath['chapters'])
    for old,new in zip(oldpath['chapters'],path['chapters']):
        assert {k:v for k,v in old.items() if k!='lessons'}=={k:v for k,v in new.items() if k!='lessons'}
        assert [l for l in new['lessons'] if l['id'] not in before['new_lessons']]==old['lessons']
        assert new['lessons'][-1]==old['lessons'][-1]
    cards,questions=inventories();base=read(E/'b1-card-review/before.json')
    assert cards==base['card_inventory'] and questions==base['question_ids'] and len(cards)==324 and len(questions)==350
    metadata=dict(added_article_IDs=['read-versus-share-rights'],added_path_IDs=before['new_lessons'])
    verify_share_rights(O,metadata,native,render,{n:source[n] for n in changes},addition)
    assert sha(R/'question-draft-assessment-map-17.json')==before['old_assessment_map_sha256']
    assert sha(R/'question-kernel-draft-progress-08.json')==before['old_catalog_sha256']
    oldmap=R/'question-draft-assessment-map-17.json';newmap=R/'question-draft-assessment-map-18.json';assert not newmap.exists();m=read(oldmap);assert len(m['rows'])==83
    headings=re.findall(r'^## (.+)$',(R/before['new_article']).read_text(encoding='utf-8'),re.M)
    drafts=read(R/'question-kernel-replacement-drafts-08.json')['drafts']
    for mapping in native['mappings']:
        i=0;draft=next(d for d in drafts if d['number']==mapping['number'])
        m['rows'].append(dict(**mapping,domain='safety',difficulty=draft['question']['difficulty'],stage='B4',required_lessons=[before['new_lessons'][i]],required_readings=[before['new_article']],required_sections=[headings[i]],earliest_checkpoint='safety-ethics-checkpoint',optional=False,draft_file='question-kernel-replacement-drafts-08.json',question_applied=False,runtime_checkpoint_filter_enforced=False))
    bindings={n:sha(R/n) for n in m['source_sha256']};bindings.update({n:sha(R/n) for n in [before['new_article'],'question-kernel-replacement-drafts-08.json']})
    m.update(scope='Proposed map for 84 unapplied drafts; not all 350 live questions',previous_map=oldmap.name,previous_map_sha256=sha(oldmap),source_sha256=bindings)
    positions={l['id']:i for i,l in enumerate(l for c in path['chapters'] for l in c['lessons'])}
    assert all(all(positions[l]<positions[row['earliest_checkpoint']] for l in row['required_lessons']) for row in m['rows'])
    assert sum(row['optional'] for row in m['rows'])==3 and m['rows'][:83]==read(oldmap)['rows'];write(newmap,m)
    lines=['# Map 84 proposals (unapplied)','','| Question | Stage | Required lessons | Earliest checkpoint | Optional |','|---|---|---|---|---|']
    lines += [f"| {r['bank']} #{r['number']} | {r['stage']} | {', '.join(r['required_lessons'])} | {r['earliest_checkpoint']} | {r['optional']} |" for r in m['rows']]
    newmap.with_suffix('.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    oldcat=R/'question-kernel-draft-progress-08.json';newcat=R/'question-kernel-draft-progress-09.json';assert not newcat.exists();c=read(oldcat)
    for mapping in native['mappings']:
        t=next(t for t in c['targets'] if (t['bank'],t['number'])==(mapping['bank'],mapping['number']));assert not t['full_draft_written']
        t.update(full_draft_written=True,proposed_new_id=mapping['proposed_new_id'],draft_file='question-kernel-replacement-drafts-08.json',prerequisite_teaching_complete=True,prerequisite_evidence='practice/runtime-evidence/'+PHASE+'/native.json',approval_received=False,applied=False)
    c.update(scope='38 kernel targets: 13 drafted and taught, 25 unwritten; original 71 proposals unchanged',total_current_drafts=84,new_drafts_written=13,new_drafts_taught=13,unwritten_targets=25,previous_catalog=oldcat.name,previous_catalog_sha256=sha(oldcat));write(newcat,c)
    helpers=['apply_share_rights_path.py','check_share_rights_module_v2.py','render_share_rights_guide.py','check_question_draft_ids_v10.mjs','check_teaching_review_chain_v7.py','check_kernel_draft_grading.mjs','render_kernel_draft_batch.py',Path(__file__).name]
    receipt=dict(passed=True,kind='share-rights-curriculum-expansion',before_snapshot_sha256=sha(O/'before.json'),parent_chain_sha256=before['parent_receipt_sha256'],source_changes=changes,source_additions=addition,source_sha256=source,card_ID_changes=0,question_ID_changes=0,article_ID_changes=0,**metadata,pending_draft_bindings={**before['pending_draft_sha256'],'question-kernel-replacement-drafts-08.json':sha(R/'question-kernel-replacement-drafts-08.json')},additional_helper_sha256={n:sha(R/'practice'/n) for n in helpers},evidence_sha256={p.relative_to(O).as_posix():sha(p) for p in O.rglob('*') if p.is_file()},report_sha256=sha(R/'kernel-share-rights-review-02.md'),assessment_map_sha256=sha(newmap),assessment_map_markdown_sha256=sha(newmap.with_suffix('.md')),catalog_sha256=sha(newcat),added_python_blocks=1,article_presentations=6,Focus_presentations=3,supplemental_viewports=1,question_presentations=6,worker_checks=10,assessment_map_rows=84,unwritten_targets=25,full_track_review_complete=False,fully_duplicate_free=False,seeded=False,deployed=False)
    write(O/'transition.json',receipt);index['phases'].append(dict(receipt=PHASE+'/transition.json',receipt_sha256=sha(O/'transition.json'),native_helper='check_share_rights_module_v2.py',render_helper='render_library_revision_v4.py',python_blocks=1,article_presentations=6));write(E/'teaching-review-chain.json',index)
    result=verify();assert result['passed'] and result['current_source_files']==93
    print(json.dumps(dict(passed=True,teaching_phases=25,source_files=93,proposals=84,unwritten_targets=25,live_ID_changes=0)))
if __name__=='__main__':main()
