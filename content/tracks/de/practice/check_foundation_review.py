"""Verify frozen-source preservation, splits,practice data and known pending collisions."""
from pathlib import Path
import hashlib,json,re,yaml
from stage_path_state import prior_stage_path
from check_final_path_history import verify_later_path
from question_review_state import verified_bank
from bank_batches import current_question_count,added_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    snapshot=json.loads((E/'initial-source-snapshot.json').read_text(encoding='utf-8'))['files']
    library=json.loads((E/'foundation-library-review.json').read_text(encoding='utf-8'));assert len(library['rows'])==4
    oldpolish=json.loads((E/'foundation-library-before-polish.json').read_text(encoding='utf-8'))
    oldby={r['slug']:r for r in oldpolish['rows']};outputs=[]
    for row in library['rows']:
        assert row['before']==snapshot['library/'+row['slug']+'.md']
        reviewed=row['before']
        for e in row['edits']:assert reviewed.count(e['old'])==1;reviewed=reviewed.replace(e['old'],e['new'])
        # Initial reviewed text adds the complete original practice paragraph.
        assert oldby[row['slug']]['reviewed'].startswith(reviewed.rstrip())
        reviewed=oldby[row['slug']]['reviewed']
        for edit in row['followup_edits']:
            if 'old' in edit:assert reviewed.count(edit['old'])==1;reviewed=reviewed.replace(edit['old'],edit['new'])
            else:
                reviewed,n=re.subn(edit['pattern'],lambda m:edit['replacement'],reviewed);assert n==edit['count']
        assert reviewed==row['reviewed']
        assert reviewed.split('---',2)[2]==row['head']+row['tail_text']
        for i,o in enumerate(row['outputs']):
            p=R/'library'/(o['slug']+'.md');text=p.read_text(encoding='utf-8');assert text==o['text']
            assert hashlib.sha256(p.read_bytes()).hexdigest()==o['sha256']
            assert 400<=len(text.split())==o['words']<=900
            assert (row['head'].rstrip() if i==0 else row['tail_text'].rstrip()) in text
            meta=yaml.safe_load(text.split('---',2)[1]);assert meta['level']==yaml.safe_load(row['before'].split('---',2)[1])['level']
            outputs.append(o['slug'])
    assert len(outputs)==len(set(outputs))==8
    path,_=prior_stage_path();beforepath=yaml.safe_load(library['path_before'])
    assert len(path['chapters'])==len(beforepath['chapters'])
    followup_file=E/'cases-path-prerequisites.json';followup=json.loads(followup_file.read_text(encoding='utf-8')) if followup_file.exists() else None
    allowed_guides=set(followup['changed_guides']) if followup else set()
    if followup:
        later_library=json.loads((E/'cases-library-review.json').read_text(encoding='utf-8'))
        assert yaml.safe_load(library['path_after'])==yaml.safe_load(later_library['path_before'])
        assert yaml.safe_load(later_library['path_after'])==followup['before']
        verbs_file=E/'verbs-library-review.json'
        if verbs_file.exists():
            verbs=json.loads(verbs_file.read_text(encoding='utf-8'))
            assert yaml.safe_load(verbs['path_before'])==followup['after']
            checked_path,extra_guides=verify_later_path(yaml.safe_load(verbs['path_after']));assert path==checked_path;allowed_guides|=extra_guides
        else:assert path==followup['after']
    assert [c['id'] for c in beforepath['chapters']]==[c['id'] for c in path['chapters']]
    oldlessons={l['id']:l for c in beforepath['chapters'] for l in c['lessons']};newlessons={l['id']:l for c in path['chapters'] for l in c['lessons']}
    assert oldlessons.keys()==newlessons.keys()
    for id,x in oldlessons.items():
        y=newlessons[id];excluded={'resources'}|({'guide'} if id in allowed_guides else set())
        assert {k:v for k,v in x.items() if k not in excluded}=={k:v for k,v in y.items() if k not in excluded}
        assert all(r in y.get('resources',[]) for r in x.get('resources',[]))
        urls={r['url'] for r in y.get('resources',[])}
        for row in library['rows']:
            if '/library/de/'+row['slug'] in urls:assert '/library/de/'+row['continuation'] in urls
    learn=json.loads((E/'foundation-learn-review.json').read_text(encoding='utf-8'));assert len(learn['rows'])==4
    checks=steps=0
    for row in learn['rows']:
        p=R/'learn'/(row['slug']+'.yaml');a=yaml.safe_load(p.read_text(encoding='utf-8'));b=row['before']
        assert row['before_text']==snapshot['learn/'+row['slug']+'.yaml'] and a==row['after']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==row['after_sha256']
        assert all(a[k]==b[k] for k in ['id','chapter','order','level','minutes'])
        for kind in ['nodes','edges']:assert [x['id'] for x in a['diagram'][kind]]==[x['id'] for x in b['diagram'][kind]]
        assert len(a['steps'])==len(b['steps'])==8 and a['steps'][-1]['body'].endswith(row['practice']+'\n')
        for x,y in zip(b['check'],a['check']):assert x['q']==y['q'] and x['answer']==y['answer']
        assert row['changed_steps']==[i for i,(x,y) in enumerate(zip(b['steps'],a['steps'])) if x!=y]
        checks+=len(a['check']);steps+=len(a['steps'])
    assert (steps,checks)==(32,12)
    scalars=json.loads((E/'goal-scalar-fixes.json').read_text(encoding='utf-8'));assert sum(len(row['changes']) for row in scalars['rows'])==6
    later_file=E/'cases-learn-review.json';later={row['slug']:row for row in json.loads(later_file.read_text(encoding='utf-8'))['rows']} if later_file.exists() else {}
    later.update({row['slug']:row for row in json.loads((E/'final-learn-review.json').read_text(encoding='utf-8'))['rows']})
    for row in scalars['rows']:
        p=R/'learn'/(row['slug']+'.yaml');a=yaml.safe_load(p.read_text(encoding='utf-8'));b=yaml.safe_load(row['before_text'])
        typed=yaml.safe_load(row['after_text'])
        assert {k:v for k,v in typed.items() if k!='learn'}=={k:v for k,v in b.items() if k!='learn'}
        if row['slug'] in later:
            newer=later[row['slug']];assert newer['before']==typed and newer['before_sha256']==row['sha256']
            assert a==newer['after'] and hashlib.sha256(p.read_bytes()).hexdigest()==newer['after_sha256']
        else:
            assert p.read_text(encoding='utf-8')==row['after_text'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
    for p in (R/'learn').glob('*.yaml'):assert all(isinstance(s,str) for s in yaml.safe_load(p.read_text(encoding='utf-8'))['learn'])
    # Keep the historical source;permit exactly the two approved row changes.
    approved_file=E/'approved-question-migrations.json'
    approved=json.loads(approved_file.read_text(encoding='utf-8')) if approved_file.exists() else None
    if approved:
        assert approved['status']=='approved-applied-no-seed' and len(approved['migrations'])==2
        assert approved['approval']['user_answer']=='Cho phép thay cả hai, ghi old→new; không seed'
    questions=0;unchanged=0;questionids=set();current_expected,stable_review=verified_bank()
    for name,text in snapshot.items():
        if name.startswith('questions/'):
            current=(R/name).read_text(encoding='utf-8');expected=yaml.safe_load(text)
            if approved:
                for row in approved['migrations']:
                    if row['file']==name:
                        assert expected['questions'][row['index']]==row['old'];expected['questions'][row['index']]=row['proposed']
            actual=yaml.safe_load(current);assert actual==current_expected[name];questions+=len(actual['questions'])
            for old,new in zip(yaml.safe_load(text)['questions'],actual['questions']):
                unchanged+=old==new
            for q in actual['questions']:questionids.add(hashlib.sha1(('de\0'+actual['domain']+'\0'+q['stem'].strip()).encode()).hexdigest())
    assert questions==current_question_count() and len(questionids)==current_question_count()
    pending=json.loads((E/'pending-question-replacements.json').read_text(encoding='utf-8'));assert pending['status']=='pending-explicit-approval-not-applied'
    if not approved:
        for row in pending['migrations']:assert yaml.safe_load((R/row['file']).read_text(encoding='utf-8'))['questions'][row['index']]==row['old']
    # Exercise data: same facts after changing subjects and sentence positions.
    assert all(s in learn['rows'][2]['practice'] for s in ['30 Jahre alt','Er ist Lehrer','Er hat Durst'])
    result={'passed':True,'scope':'First4 A1 lectures and4 original library articles;all14 goal-field types;question rows permit only approved changes','reviewed_original_library':4,'current_library_batch':8,'words':{o['slug']:o['words'] for row in library['rows'] for o in row['outputs']},'reviewed_learn':4,'steps':32,'embedded_check_stems_and_answers_preserved':12,'changed_checks':sum(len(row['changed_checks']) for row in learn['rows']),'goal_type_fixes':6,'question_row_count':125,'question_rows_unchanged':unchanged,'question_ids_unique':len(questionids)==125,'approved_changed_rows':2 if approved else 0,'pending_collision_resolution':not bool(approved),'seeded':False,'limits':['Automated preservation and reference-model checks do not assess naturalness,pronunciation or learner competence.','Additional semantic review is recorded in cases-review-check.json;this first-batch report is not a full-track review.','Resolving one collision and duplicate-meaning pair does not complete semantic review of all125 questions.']}
    result.update(question_row_count=current_question_count(),question_ids_unique=True,original_question_rows=125,added_question_rows=added_question_count())
    (E/'foundation-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
