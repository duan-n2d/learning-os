"""Read-only audit of A2 stage forms,project fixtures,prerequisites and current evidence."""
from pathlib import Path
from collections import Counter
from datetime import date,datetime
import hashlib,json,re,yaml
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
def sid(domain,q):return 's_'+hashlib.sha1(('fr\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
def main():
    bank={}
    for p in (ROOT/'questions').glob('*.yaml'):
        for q in yaml.safe_load(p.read_text(encoding='utf-8-sig'))['questions']:
            key=sid(p.stem,q);assert key not in bank,key;bank[key]=dict(q,domain=p.stem)
    a1=json.loads((E/'a1/assessment-plan.json').read_text(encoding='utf-8'))
    a1ids={k for f in a1['forms'].values() for k in f['ids']}
    plan=json.loads((E/'a2/assessment-plan.json').read_text(encoding='utf-8'));used=set();forms={}
    for name,f in plan['forms'].items():
        ids=f['ids'];assert len(ids)==len(set(ids))==f['questions']
        assert not used.intersection(ids) and not a1ids.intersection(ids),name
        assert all(bank[k]['type']!='essay' for k in ids)
        levels=Counter(bank[k]['difficulty'] for k in ids);assert [levels[i] for i in [1,2,3]]==f['difficulty']
        if name.endswith('GATE'):
            assert f['questions']==30 and f['minutes']==45 and f['pass_correct']==21
            assert Counter(bank[k]['domain'] for k in ids)=={'grammar':10,'vocabulary':10,'comprehension':10}
        else:assert f['questions']==12 and f['minutes']==15 and f['pass_correct']==9
        used.update(ids);forms[name]={'questions':len(ids),'difficulty':f['difficulty']}
    assert len(used)==78
    total=Counter(bank[k]['difficulty'] for k in used);assert [total[i] for i in [1,2,3]]==[16,47,15]
    new=set(plan['new_question_keys'].values());assert len(new)==28 and new<=used
    assert len(used-new)==50
    excluded={k for values in plan['excluded_existing_examples'].values() for k in values}
    quizzes={k for k,q in bank.items() if q['type']!='essay'}
    snapshot=set(plan['quiz_bank_ids_after_a2'])
    assert len(snapshot)==150 and snapshot<=quizzes
    assert snapshot-a1ids-used==excluded and len(excluded)==6
    essays=plan['writing_project_question_ids'];assert len(essays)==2 and all(bank[k]['type']=='essay' for k in essays)
    chapters=yaml.safe_load((ROOT/'path.yaml').read_text(encoding='utf-8-sig'))['chapters'];a2=[c for c in chapters if c['id'] in {'a2-grammar','grammar-a2','skills','exam-strategy'}]
    assert len(a2)==4
    lessons=[l for c in a2 for l in c['lessons']];assert len(lessons)==26
    minutes=sum(l.get('minutes',25) for l in lessons);assert minutes==650
    points=[]
    for c in chapters:
        l=c['lessons'][-1];assert l['id']==c['id']+'-checkpoint'
        n=l['guide'].count('Tôi làm được:');assert 5<=n<=8 and l.get('deck') and l.get('domain')
        points.append({'id':l['id'],'checklist_lines':n})
    assert a2[-1]['lessons'][-2]['id']=='a2-project'
    order={l['id']:i for i,l in enumerate(lessons)}
    assert order['g-pronouns']<order['a2-relatives-preparation']<order['g-future-imperative']
    assert order['a2-imparfait-preparation']<order['writing-email']
    assert order['a2-futur-simple-preparation']<order['g-future-imperative']
    fixture=json.loads((E/'a2/project-fixture.json').read_text(encoding='utf-8'))
    assert fixture['fictional'] and not fixture['sent_external_messages']
    assert date.fromisoformat(fixture['event_date']).weekday()==5
    assert date.fromisoformat(fixture['message_date']).weekday()==0
    assert date.fromisoformat(fixture['nora_proposal']['date']).weekday()==1
    assert date.fromisoformat(fixture['lea_alternative']['date']).weekday()==3
    def duration(a,b):return int((datetime.strptime(b,'%H:%M')-datetime.strptime(a,'%H:%M')).total_seconds()/60)
    late=duration(fixture['event_start'],fixture['linh_arrival']);writing=duration(fixture['writing_start'],fixture['writing_end'])
    assert late==10 and writing==45
    for k in ['nora_proposal','lea_alternative']:
        item=fixture[k];assert duration(item['start'],item['end'])==90 and item['room_confirmed'] is False
    assert fixture['want_second_session']<=fixture['survey_responses']<=fixture['present']<=fixture['registered']
    lab=(ROOT/'library/a2-atelier-log-et-changement-lab.md').read_text(encoding='utf-8')
    correction=(ROOT/'library'/(fixture['models_article']+'.md')).read_text(encoding='utf-8')
    assert '/library/fr/'+fixture['models_article'] in lab
    assert all(400<=len(article.split())<=900 for article in [lab,correction])
    counts=[]
    for model,n in zip(fixture['models'],fixture['model_word_groups']):
        assert '> '+model in correction
        count=len([w for w in model.split() if any(c.isalnum() for c in w)])
        assert count==n and 60<=count<=80;counts.append(count)
    assert '≥6/8' in lab and 'không nhóm nào 0' in correction
    def project_pass(scores):return len(scores)==4 and all(0<=x<=2 for x in scores) and sum(scores)>=6 and min(scores)>0
    cases=[([2,2,2,2],True),([2,2,2,0],False),([2,1,1,1],False),([2,2,1,1],True)]
    assert all(project_pass(scores)==expected for scores,expected in cases)
    # These are fictional author checks,not a claim that a learner was assessed.
    links=0
    for p in [ROOT/'path.yaml',*(ROOT/'library').glob('*.md')]:
        for track,slug in re.findall(r'/library/([a-z0-9-]+)/([a-z0-9-]+)',p.read_text(encoding='utf-8-sig')):
            assert (ROOT.parent/track/'library'/(slug+'.md')).is_file(),(p.name,slug);links+=1
    render=json.loads((E/'current-render-check.json').read_text(encoding='utf-8'));assert render['passed'] and render['library']>=26
    audit=json.loads((E/'approved-question-id-check.json').read_text(encoding='utf-8'));assert audit['passed']
    assert audit['ids']['questions']['after']>=158 and all(not v['unapproved_removed'] for v in audit['ids'].values())
    result={'track':'fr','stage':'A2','forms':forms,'quiz_ids':78,'new_quiz_ids':28,'reused_bank_ids':50,'a1_a2_shared_form_ids':0,'stage_difficulty':[16,47,15],'essay_ids':essays,'checkpoints':points,'A2_path_lessons':26,'A2_learning_minutes':650,'all_path_lessons':sum(len(c['lessons']) for c in chapters),'project_checks':{'model_word_groups':counts,'late_minutes':late,'writing_minutes':writing,'proposal_duration_minutes':90,'room_confirmed':False,'rubric_boundary_cases':4},'library_links_checked':links,'passed':True,'limits':['Written forms and fictional author project examples checked;not a learner DELF result or listening/speaking assessment.','Browser content fixtures intercept progress writes;no seed,AI grading,external messages or database writes.','Difficulty is an author estimate,not psychometrically calibrated;other stages are checked separately.']}
    (E/'a2/structure-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
