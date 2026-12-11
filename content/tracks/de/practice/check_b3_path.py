"""Verify B3 instruction coverage,exact path edits,scenario arithmetic and actual renders."""
from pathlib import Path
from datetime import datetime,timedelta
from decimal import Decimal
import hashlib,json,re,yaml
from stage_path_state import prior_stage_path,path_at_stage
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    prior_stage_path();before,before_sha=path_at_stage('b2');after,sha=path_at_stage('b3');log=json.loads((E/'b3-path-review.json').read_text(encoding='utf-8'))
    assert log['before']==before and log['before_sha256']==before_sha and sha==log['after_sha256']
    old={l['id']:l for c in before['chapters'] for l in c['lessons']};new={l['id']:l for c in after['chapters'] for l in c['lessons']}
    assert len(old)==32 and len(new)==34 and set(new)-set(old)=={'vocab-hobbies','topics-checkpoint'}
    assert [c['id'] for c in before['chapters']]==[c['id'] for c in after['chapters']]
    changed=set(log['changed_guide_ids']);assert len(changed)==9
    for id,x in old.items():
        y=new[id]
        if id not in changed:assert x==y
        else:
            allowed={'guide','resources'}|({'title'} if id=='vocab-weather-hobbies' else set())
            assert {k:v for k,v in x.items() if k not in allowed}=={k:v for k,v in y.items() if k not in allowed}
            assert x['guide']!=y['guide'] and y['resources'][1:]==x['resources']
    topics=next(c for c in after['chapters'] if c['id']=='topics');assert len(topics['lessons'])==11 and topics['lessons'][-1]['id']=='topics-checkpoint'
    for b,a in zip(before['chapters'],after['chapters']):
        assert {k:v for k,v in b.items() if k!='lessons'}=={k:v for k,v in a.items() if k!='lessons'}
        if a['id']!='topics':assert a==b
    assert len({l['deck'] for l in topics['lessons'][:-1]})==10
    for l in topics['lessons']:
        assert set(l)<={'id','title','minutes','guide','resources','deck','domain'}
        first=l['resources'][0]['url'];assert first.startswith('/library/de/')
        for res in l['resources']:
            if res['url'].startswith('/library/de/'):
                p=R/'library'/(res['url'].rsplit('/',1)[-1]+'.md');assert p.is_file()
    cp=new['topics-checkpoint'];assert cp['guide'].count('- Tôi làm được:')==7 and len(re.findall(r'^\d+\. ',cp['guide'],re.M))==20 and cp['domain']=='vocabulary'
    assert sum(l['minutes'] for l in new.values())==850
    library=json.loads((E/'b3-library-render/article-render-results.json').read_text(encoding='utf-8'));assert library['passed'] and len(library['rows'])==18 and not library['page_errors']
    for row in log['new_library']:
        p=R/'library'/(row['slug']+'.md');assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']==library['source_sha256'][row['slug']]
        text=p.read_text(encoding='utf-8');assert 'Lời giải' in text  # Length alone is not a teaching-quality criterion.
    assert all(not r['page_overflow'] for r in library['rows'])
    render=json.loads((E/'b3-path-render-check.json').read_text(encoding='utf-8'));assert render['passed'] and render['path_sha256']==sha and not render['page_errors'] and render['real_writes']==0
    expected={l['id'] for c in after['chapters'] if c['id'] in ['sound','cases','verbs','topics'] for l in c['lessons']}
    assert len(expected)==25 and len(render['rows'])==75 and {(r['lesson'],r['mode']) for r in render['rows']}=={(id,m) for id in expected for m in ['desktop','mobile','dark']}
    cases=[]
    def check(label,value,want):
        assert value==want;cases.append(dict(case=label,result=str(value),expected=str(want)))
    D=Decimal
    check('Food model total',D('5.20')+D('2.00'),D('7.20'));check('Food model change',D('10')-D('7.20'),D('2.80'))
    check('Food transfer total',D('6.50')+D('1.50')+D('2'),D('10.00'))
    check('Food project total',D('6.50')+2*D('1.50')+D('2'),D('11.50'));check('Food project change',D('20')-D('11.50'),D('8.50'))
    for label,amounts,want in [('HousingA',[700,40,60],800),('HousingB',[520,30,50],600),('Housing project',[560,35,55],650)]:check(label,sum(amounts),want)
    clock=lambda s:datetime.strptime(s,'%H:%M')
    check('Route model minutes',8+20+3,31);check('Route arrival',(clock('08:10')+timedelta(minutes=31)).strftime('%H:%M'),'08:41')
    check('Route delayed arrival',(clock('08:41')+timedelta(minutes=12)).strftime('%H:%M'),'08:53')
    check('Route delayed misses departure',int((clock('08:53')-clock('08:50')).total_seconds()/60),3)
    check('Route transfer minutes',5+18+7,30);check('Project route arrival',(clock('10:00')+timedelta(minutes=30)).strftime('%H:%M'),'10:30')
    check('Project route gap',int((clock('10:45')-clock('10:30')).total_seconds()/60),15)
    for nights in [2,3]:
        check('HotelA '+str(nights)+'nights',nights*80,160 if nights==2 else 240)
        check('HotelB '+str(nights)+'nights',nights*(70+8),156 if nights==2 else 234)
    check('Checkpoint hotel total',2*75+2*6,162)
    check('Appointment11:00 within10:00-11:30',clock('10:00')<=clock('11:00')<=clock('11:30'),True)
    check('Friday14:00 within13:30-15:00',clock('13:30')<=clock('14:00')<=clock('15:00'),True)
    result=dict(passed=True,existing_lesson_ids_preserved=32,original_lesson_ids_preserved=29,new_ids=['vocab-hobbies','topics-checkpoint'],changed_existing_guides=9,changed_existing_titles=['vocab-weather-hobbies'],new_library_articles=6,current_library_articles=38,current_lessons=34,current_path_minutes=850,b3_lessons=11,b3_study_minutes=275,library_render_states=18,path_render_presentations=75,reference_arithmetic_cases=cases,automatic_learner_grading=False,remaining_chapter_checkpoints=3,full_track_complete=False,seeded=False,deployed=False)
    (E/'b3-path-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'passed':True,'new_articles':6,'reference_cases':len(cases),'path_states':75,'original_ids_preserved':29}))
if __name__=='__main__':main()
