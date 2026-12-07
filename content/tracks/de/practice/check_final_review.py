"""Verify complete source continuity,unchanged identities,practice references and actual quiz runs."""
from pathlib import Path
import hashlib,json,yaml,re
from check_final_path_history import verify_later_path
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
SPLIT_SUCCESSORS={'clause-meaning-and-practice':'subordinate-clause-wer-wem-practice'}
def verify_split_preservation(expected,actual,successors,slug):
    actual_body=actual.split('---',2)[2]
    successor_text='\n'.join((R/'library'/(name+'.md')).read_text(encoding='utf-8').split('---',2)[2] for name in successors)
    norm=lambda text:' '.join(text.split())
    actual_body=norm(actual_body);successor_text=norm(successor_text)
    for block in re.split(r'\n\s*\n',expected.split('---',2)[2].strip()):
        block=block.strip()
        if block and not block.startswith('# '):
            assert norm(block) in actual_body or norm(block) in successor_text,(slug,block[:90])
def main():
    snapshot=read('initial-source-snapshot.json')['files'];library=read('final-library-review.json');assert len(library['rows'])==3
    outputs=[]
    for row in library['rows']:
        assert row['before']==snapshot['library/'+row['slug']+'.md'];text=row['before']
        for e in row['edits']:assert text.count(e['old'])==1;text=text.replace(e['old'],e['new'])
        assert text.rstrip()+'\n\n'+row['practice']+'\n'==row['reviewed']
        assert row['reviewed'].split('---',2)[2]==row['head']+row['tail_text']
        for i,o in enumerate(row['outputs']):
            p=R/'library'/(o['slug']+'.md');actual=p.read_text(encoding='utf-8')
            if actual!=o['text']:
                expected=row['reviewed'] if o['slug']==row['slug'] else o['text']
                successors=[row['continuation']] if o['slug']==row['slug'] else []
                if o['slug'] in SPLIT_SUCCESSORS:successors.append(SPLIT_SUCCESSORS[o['slug']])
                verify_split_preservation(expected,actual,successors,o['slug'])
            else:assert hashlib.sha256(p.read_bytes()).hexdigest()==o['sha256']
            assert 400<=len(actual.split())<=900
            assert yaml.safe_load(actual.split('---',2)[1])['level']==yaml.safe_load(row['before'].split('---',2)[1])['level']
            assert '/library/de/'+(row['continuation'] if i==0 else row['slug']) in actual;outputs.append(o['slug'])
    assert len(outputs)==len(set(outputs))==6
    nested=(R/'library/subordinate-clause-wer-wem-practice.md').read_text(encoding='utf-8')
    assert 400<=len(nested.split())<=900 and '/library/de/clause-meaning-and-practice' in nested
    path,p_guides=verify_later_path(yaml.safe_load(read('verbs-library-review.json')['path_after']));assert len(p_guides)==4
    new=read('final-path-prerequisites.json')['new_article'];p=R/'library'/(new['slug']+'.md');assert p.read_text(encoding='utf-8')==new['text'] and hashlib.sha256(p.read_bytes()).hexdigest()==new['sha256'] and 400<=new['words']<=900
    source=read('final-learn-review.json');rows={r['slug']:r for r in source['rows']};assert len(rows)==3
    geometry={r['slug']:r for r in read('diagram-geometry-fixes.json')['rows']};scalar={r['slug']:r for r in read('goal-scalar-fixes.json')['rows']};writing=read('writing-layout-followup.json')
    steps=checks=0;label_changes=[]
    for slug,row in rows.items():
        p=R/'learn'/(slug+'.yaml');a=yaml.safe_load(p.read_text(encoding='utf-8'));b=row['before'];assert a==row['after'] and b==yaml.safe_load(row['before_text'])
        assert hashlib.sha256(p.read_bytes()).hexdigest()==row['after_sha256']
        if slug=='nebensaetze':assert row['before_text']==scalar[slug]['after_text'] and row['before_sha256']==scalar[slug]['sha256']
        elif slug=='adjektivendungen':assert b==geometry[slug]['after'] and row['before_sha256']==geometry[slug]['after_sha256']
        else:assert row['before_text']==writing['after_text'] and row['before_sha256']==writing['sha256']
        for k in ['id','chapter','order','level','minutes']:assert a[k]==b[k]
        assert a['diagram']['edges']==b['diagram']['edges']
        for x,y in zip(b['diagram']['nodes'],a['diagram']['nodes']):
            assert {k:v for k,v in x.items() if k!='label'}=={k:v for k,v in y.items() if k!='label'}
            if x['label']!=y['label']:label_changes.append((slug,x['id']))
        assert len(a['steps'])==len(b['steps']) and len(a['check'])==len(b['check'])==3
        for x,y in zip(b['check'],a['check']):assert x['q']==y['q'] and x['answer']==y['answer']
        assert row['changed_steps']==[i for i,(x,y) in enumerate(zip(b['steps'],a['steps'])) if x!=y]
        assert row['changed_checks']==[i for i,(x,y) in enumerate(zip(b['check'],a['check'])) if x!=y]
        assert a['steps'][-1]['body'].endswith(row['practice']+'\n');steps+=len(a['steps']);checks+=3
    assert (steps,checks)==(23,9) and label_changes==[('adjektivendungen','pradi')]
    # Substitute into the actual preserved stem;the original answer had produced two ich tokens.
    q=rows['nebensaetze']['after']['check'][1];filled=q['q'].replace('___',q['options'][q['answer']]).strip('"')
    assert filled=='Weil ich müde bin, gehe ich früh ins Bett.'
    assert 'größer' not in rows['adjektivendungen']['after']['check'][2]['options']
    assert 'Lieber Herr Schmidt,' not in rows['schreiben-a2-vorlagen']['after']['check'][0]['options']
    quiz=read('final-quiz-check.json');assert quiz['passed'] and len(quiz['quiz_runs'])==12 and quiz['answer_selections']==36
    assert set(quiz['source_sha256'])==set(rows)
    for slug,sha in quiz['source_sha256'].items():assert hashlib.sha256((R/'learn'/(slug+'.yaml')).read_bytes()).hexdigest()==sha
    assert all(r['real_writes']==0 and r['saved_fixture_score']==(100 if r['score']==3 else 0) for r in quiz['quiz_runs'])
    # Arithmetic reference tasks,not official scoring or automated assessment of learner text.
    reference=[{'written':48,'oral':12,'pass':False},{'written':46,'oral':16,'pass':True},{'written':44,'oral':20,'pass':False}]
    for r in reference:assert (r['written']>=45 and r['oral']>=15 and r['written']+r['oral']>=60)==r['pass']
    assert 5*45==225 and 5*10==50 and 5*(15+10+10)==175 and 56*45/60==42 and 56*60/60==56
    result={'passed':True,'reviewed_original_library':3,'split_library_pieces':7,'new_writing_article':1,'current_library_batch':8,'words':{**{o['slug']:len((R/'library'/(o['slug']+'.md')).read_text(encoding='utf-8').split()) for r in library['rows'] for o in r['outputs']},new['slug']:new['words'],'subordinate-clause-wer-wem-practice':len(nested.split())},'reviewed_learn':3,'steps':23,'check_stems_and_answer_indices_preserved':9,'changed_checks':sum(len(r['changed_checks']) for r in source['rows']),'corrected_filled_quiz_sentence':filled,'diagram_ids_edges_and_positions_preserved':True,'clarified_node_labels':1,'all_reviewed_text_preserved_across_splits':True,'path_lessons_preserved':29,'path_minutes_preserved':725,'guides_clarified':4,'actual_quiz_runs':12,'answer_selections':36,'goethe_A2_reference_cases':reference,'question_bank_changed':False,'seeded':False,'deployed':False,'limits':['Source review and reference checks do not grade free German writing or establish learner proficiency.','All14 existing learn and15 original library have a semantic review record;decks,question semantics and full path/month/stage gates remain incomplete.']}
    (E/'final-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
