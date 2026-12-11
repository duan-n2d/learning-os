"""Verify full source continuity,splits,stableIDs and concrete verb-practice distinctions."""
from pathlib import Path
import hashlib,json,yaml
from check_final_path_history import verify_later_path
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    snapshot=json.loads((E/'initial-source-snapshot.json').read_text(encoding='utf-8'))['files']
    lib=json.loads((E/'verbs-library-review.json').read_text(encoding='utf-8'));assert len(lib['rows'])==4
    outputs=[]
    for row in lib['rows']:
        assert row['before']==snapshot['library/'+row['slug']+'.md'];text=row['before']
        for edit in row['edits']:assert text.count(edit['old'])==1;text=text.replace(edit['old'],edit['new'])
        assert text.rstrip()+'\n\n'+row['practice']+'\n'==row['reviewed']
        assert row['reviewed'].split('---',2)[2]==row['head']+row['tail_text']
        for i,o in enumerate(row['outputs']):
            p=R/'library'/(o['slug']+'.md');actual=p.read_text(encoding='utf-8');assert actual==o['text']
            assert hashlib.sha256(p.read_bytes()).hexdigest()==o['sha256'] and 400<=len(actual.split())==o['words']<=900
            assert (row['head'].rstrip() if i==0 else row['tail_text'].rstrip()) in actual
            assert yaml.safe_load(actual.split('---',2)[1])['level']==yaml.safe_load(row['before'].split('---',2)[1])['level']
            assert '/library/de/'+(row['continuation'] if i==0 else row['slug']) in actual
            outputs.append(o['slug'])
    assert len(outputs)==len(set(outputs))==8
    source=json.loads((E/'verbs-learn-review.json').read_text(encoding='utf-8'));assert len(source['rows'])==4
    geometry=json.loads((E/'diagram-geometry-fixes.json').read_text(encoding='utf-8'));oldperf=next(r for r in geometry['rows'] if r['slug']=='perfekt')
    steps=checks=0;labels=[]
    for row in source['rows']:
        slug=row['slug'];p=R/'learn'/(slug+'.yaml');a=yaml.safe_load(p.read_text(encoding='utf-8'));b=row['before']
        assert a==row['after'] and b==yaml.safe_load(row['before_text']) and hashlib.sha256(p.read_bytes()).hexdigest()==row['after_sha256']
        if slug=='perfekt':assert b==oldperf['after'] and row['before_sha256']==oldperf['after_sha256']
        else:assert row['before_text']==snapshot['learn/'+slug+'.yaml']
        for key in ['id','chapter','order','level','minutes']:assert a[key]==b[key]
        assert len(a['steps'])==len(b['steps'])==8 and len(a['check'])==len(b['check'])==3
        assert a['diagram']['edges']==b['diagram']['edges']
        for x,y in zip(b['diagram']['nodes'],a['diagram']['nodes']):
            assert {k:v for k,v in x.items() if k!='label'}=={k:v for k,v in y.items() if k!='label'}
            if x['label']!=y['label']:labels.append((slug,x['id']))
        for x,y in zip(b['check'],a['check']):assert x['q']==y['q'] and x['answer']==y['answer']
        assert row['changed_steps']==[i for i,(x,y) in enumerate(zip(b['steps'],a['steps'])) if x!=y]
        assert row['changed_checks']==[i for i,(x,y) in enumerate(zip(b['check'],a['check'])) if x!=y]
        assert a['steps'][-1]['body'].endswith(row['practice']+'\n');steps+=len(a['steps']);checks+=len(a['check'])
    assert (steps,checks)==(32,12)
    assert set(labels)=={('trennbare-verben','perf'),('perfekt','irreg'),('perfekt','sein'),('praeteritum-sein-haben','jetzt'),('praeteritum-sein-haben','perf')}
    byslug={r['slug']:r for r in source['rows']}
    assert 'Ich rufe morgen dich an.' not in byslug['trennbare-verben']['after']['check'][0]['options']
    assert 'war' not in byslug['perfekt']['after']['check'][0]['options']
    assert 'mußte' not in byslug['praeteritum-sein-haben']['after']['check'][1]['options']
    # Reference-model consistency: forms are held apart by context rather than an invented universal rule.
    assert 'ich möchte' in byslug['modalverben']['after']['steps'][2]['body']
    assert 'Ich habe den Bus gefahren.' in byslug['perfekt']['after']['steps'][3]['body']
    for slug in ['trennbare-verben','perfekt']:
        assert any('ausprobieren' in s['body'] and 'ausprobiert' in s['body'] for s in byslug[slug]['after']['steps'])
    assert 'Gestern bin ich müde gewesen.' in byslug['praeteritum-sein-haben']['after']['steps'][0]['body']
    path=yaml.safe_load(lib['path_after']);beforepath=yaml.safe_load(lib['path_before']);verify_later_path(path)
    assert beforepath==json.loads((E/'cases-path-prerequisites.json').read_text(encoding='utf-8'))['after']
    assert [c['id'] for c in beforepath['chapters']]==[c['id'] for c in path['chapters']]
    count=0
    for b,a in zip(beforepath['chapters'],path['chapters']):
        assert {k:v for k,v in b.items() if k!='lessons'}=={k:v for k,v in a.items() if k!='lessons'}
        assert len(a['lessons'])==len(b['lessons'])
        for x,y in zip(b['lessons'],a['lessons']):
            assert {k:v for k,v in x.items() if k!='resources'}=={k:v for k,v in y.items() if k!='resources'}
            assert all(r in y.get('resources',[]) for r in x.get('resources',[]));urls={r['url'] for r in y.get('resources',[])}
            for row in lib['rows']:
                if '/library/de/'+row['slug'] in urls:assert '/library/de/'+row['continuation'] in urls
            count+=1
    assert count==29
    quiz=json.loads((E/'verbs-quiz-check.json').read_text(encoding='utf-8'));assert quiz['passed'] and len(quiz['quiz_runs'])==16 and quiz['answer_selections']==48
    assert set(quiz['source_sha256'])==set(byslug)
    for slug,sha in quiz['source_sha256'].items():assert hashlib.sha256((R/'learn'/(slug+'.yaml')).read_bytes()).hexdigest()==sha
    assert all(run['real_writes']==0 and run['saved_fixture_score']==(100 if run['score']==3 else 0) for run in quiz['quiz_runs'])
    result={'passed':True,'reviewed_original_library':4,'current_library_batch':8,'words':{o['slug']:o['words'] for row in lib['rows'] for o in row['outputs']},'reviewed_learn':4,'steps':32,'check_stems_and_answers_preserved':12,'changed_checks':sum(len(r['changed_checks']) for r in source['rows']),'diagram_ids_edges_and_positions_preserved':True,'clarified_node_labels':5,'all_reviewed_text_preserved_across_splits':True,'path_lessons_preserved':29,'actual_quiz_runs':16,'answer_selections':48,'question_bank_changed':False,'seeded':False,'deployed':False,'limits':['Manual linguistic/source review plus exact preservation and reference-model checks;not an automatic natural-language grammar grader.','Additional review is recorded in final-review-check.json;this verb-batch report is not a full-track review.']}
    (E/'verbs-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
