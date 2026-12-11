"""Check the case batch's source continuity,complete splits,prerequisite order and practice data."""
from pathlib import Path
import hashlib,json,yaml
from stage_path_state import prior_stage_path
from check_final_path_history import verify_later_path
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    source=json.loads((E/'initial-source-snapshot.json').read_text(encoding='utf-8'))['files']
    library=json.loads((E/'cases-library-review.json').read_text(encoding='utf-8'));assert len(library['rows'])==4
    outputs=[]
    for row in library['rows']:
        assert row['before']==source['library/'+row['slug']+'.md'];text=row['before']
        for edit in row['edits']:assert text.count(edit['old'])==1;text=text.replace(edit['old'],edit['new'])
        assert text.rstrip()+'\n\n'+row['practice']+'\n'==row['reviewed']
        assert row['reviewed'].split('---',2)[2]==row['head']+row['tail_text']
        for i,out in enumerate(row['outputs']):
            p=R/'library'/(out['slug']+'.md');current=p.read_text(encoding='utf-8');assert current==out['text']
            assert hashlib.sha256(p.read_bytes()).hexdigest()==out['sha256']
            assert 400<=len(current.split())==out['words']<=900
            assert (row['head'].rstrip() if i==0 else row['tail_text'].rstrip()) in current
            assert yaml.safe_load(current.split('---',2)[1])['level']==yaml.safe_load(row['before'].split('---',2)[1])['level']
            partner=row['continuation'] if i==0 else row['slug'];assert '/library/de/'+partner in current
            outputs.append(out['slug'])
    assert len(outputs)==len(set(outputs))==8
    lessonlog=json.loads((E/'cases-learn-review.json').read_text(encoding='utf-8'));assert len(lessonlog['rows'])==3
    steps=checks=0
    oldscalar={r['slug']:r for r in json.loads((E/'goal-scalar-fixes.json').read_text(encoding='utf-8'))['rows']}
    for row in lessonlog['rows']:
        p=R/'learn'/(row['slug']+'.yaml');a=yaml.safe_load(p.read_text(encoding='utf-8'));b=row['before']
        assert a==row['after'] and b==yaml.safe_load(row['before_text'])
        assert hashlib.sha256(p.read_bytes()).hexdigest()==row['after_sha256']
        if row['slug'] in oldscalar:
            older=oldscalar[row['slug']];assert row['before_text']==older['after_text'] and row['before_sha256']==older['sha256']
        else:assert row['before_text']==source['learn/'+row['slug']+'.yaml']
        for k in ['id','chapter','order','level','minutes']:assert b[k]==a[k]
        for k in ['nodes','edges']:assert b['diagram'][k]==a['diagram'][k]
        assert len(b['steps'])==len(a['steps']) and len(b['check'])==len(a['check'])==3
        for x,y in zip(b['check'],a['check']):assert x['q']==y['q'] and x['answer']==y['answer']
        assert row['changed_steps']==[i for i,(x,y) in enumerate(zip(b['steps'],a['steps'])) if x!=y]
        assert row['changed_checks']==[i for i,(x,y) in enumerate(zip(b['check'],a['check'])) if x!=y]
        assert a['steps'][-1]['body'].endswith(row['practice']+'\n');steps+=len(a['steps']);checks+=len(a['check'])
    assert steps==23 and checks==9
    rows={r['slug']:r for r in lessonlog['rows']}
    neg=rows['negation-nicht-kein']['after'];assert 'nicht' not in neg['check'][0]['options']
    assert 'Ja, ich bin müde.' not in neg['check'][1]['options'] and 'Er ist nicht Lehrer.' not in neg['check'][2]['options']
    assert 'Ich bin nicht Student, sondern Lehrer.' in neg['steps'][2]['body']
    assert all(x in rows['dativ-praepositionen']['after']['steps'][5]['body'] for x in ['Das Auto gefällt ihm','Ich gebe ihm das Buch','Akkusativ'])
    # Independent,small reference tables identify the distinctions the examples must preserve.
    pronouns={'ich':('mich','mir'),'du':('dich','dir'),'er':('ihn','ihm'),'wir':('uns','uns'),'ihr':('euch','euch')}
    assert len({acc for acc,dat in pronouns.values()})==5
    assert all(nom!=acc for nom,(acc,dat) in pronouns.items())
    pronarticle=next(r for r in library['rows'] if r['slug']=='personal-pronouns')['reviewed']
    for nom,(acc,dat) in pronouns.items():assert f'| {nom}' in pronarticle and acc in pronarticle and dat in pronarticle
    for phrase in ['mit den Kindern','mit den Frauen','mit den Autos']:
        assert phrase in rows['dativ-praepositionen']['after']['steps'][1]['body'] or phrase in rows['dativ-praepositionen']['after']['steps'][4]['body']
    prereq=json.loads((E/'cases-path-prerequisites.json').read_text(encoding='utf-8'));p=R/'path.yaml';path,_=prior_stage_path()
    verbs_file=E/'verbs-library-review.json'
    if verbs_file.exists():
        verbs=json.loads(verbs_file.read_text(encoding='utf-8'))
        assert yaml.safe_load(verbs['path_before'])==prereq['after']
        checked_path,extra_guides=verify_later_path(yaml.safe_load(verbs['path_after']));assert path==checked_path
    else:assert hashlib.sha256(p.read_bytes()).hexdigest()==prereq['after_sha256'] and path==prereq['after']
    assert prereq['before']==yaml.safe_load(library['path_after'])
    old={l['id']:l for c in prereq['before']['chapters'] for l in c['lessons']};new={l['id']:l for c in path['chapters'] for l in c['lessons']}
    assert old.keys()==new.keys() and len(new)==29
    assert [c['id'] for c in path['chapters']]==[c['id'] for c in prereq['before']['chapters']]
    order=[l['id'] for c in path['chapters'] for l in c['lessons']]
    assert order.index('present-sein-haben')<order.index('verb-position')<order.index('cases-overview')<order.index('negation')
    for id,x in old.items():
        y=new[id];assert {k:v for k,v in x.items() if k not in ['guide','resources']}=={k:v for k,v in y.items() if k not in ['guide','resources']}
        assert all(resource in y.get('resources',[]) for resource in x.get('resources',[]))
        assert (x['guide']!=y['guide'])==(id in set(prereq['changed_guides'])|extra_guides)
        urls={r['url'] for r in y.get('resources',[])}
        for url in urls:
            if url.startswith('/library/de/'):assert (R/'library'/(url.rsplit('/',1)[-1]+'.md')).exists()
        for row in library['rows']:
            if '/library/de/'+row['slug'] in urls:assert '/library/de/'+row['continuation'] in urls
    assert sum(l['minutes'] for l in new.values())==sum(l['minutes'] for l in old.values())==725
    quiz=json.loads((E/'cases-quiz-check.json').read_text(encoding='utf-8'));assert quiz['passed'] and len(quiz['quiz_runs'])==12 and quiz['answer_selections']==36
    for slug,sha in quiz['source_sha256'].items():assert hashlib.sha256((R/'learn'/(slug+'.yaml')).read_bytes()).hexdigest()==sha
    assert all(run['real_writes']==0 and run['saved_fixture_score']==(100 if run['score']==3 else 0) for run in quiz['quiz_runs'])
    result={'passed':True,'reviewed_original_library':4,'current_library_batch':8,'words':{o['slug']:o['words'] for row in library['rows'] for o in row['outputs']},'reviewed_learn':3,'steps':23,'check_stems_and_answers_preserved':9,'changed_checks':sum(len(r['changed_checks']) for r in lessonlog['rows']),'diagram_ids_and_geometry_unchanged':True,'all_reviewed_text_preserved_across_splits':True,'path_lessons_preserved':29,'path_minutes_preserved':725,'moved_foundation_lessons':2,'guides_scoped':5,'actual_quiz_runs':12,'answer_selections':36,'questions_bank_changed':False,'seeded':False,'deployed':False,'limits':['Source and fixture checks do not grade learner free text or certify all grammatical variants.','Additional review is recorded in verbs-review-check.json;this case-batch check is not a full-track review.']}
    (E/'cases-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
