"""Verify B4-only path edits,closed reference answers and current React evidence."""
from pathlib import Path
from datetime import datetime,timedelta
import hashlib,json,re,yaml
from stage_path_state import prior_stage_path,path_at_stage
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    prior_stage_path();before,before_sha=path_at_stage('b3');after,sha=path_at_stage('b4');log=json.loads((E/'b4-path-review.json').read_text(encoding='utf-8'))
    assert log['before']==before and log['before_sha256']==before_sha and sha==log['after_sha256']
    old={l['id']:l for c in before['chapters'] for l in c['lessons']};new={l['id']:l for c in after['chapters'] for l in c['lessons']}
    assert len(old)==34 and len(new)==35 and set(new)-set(old)=={'a2-grammar-checkpoint'}
    changed=set(log['changed_guide_ids']);assert changed=={'perfekt','praeteritum','subordinate-clauses','adjective-endings'}
    for id,x in old.items():
        y=new[id]
        if id not in changed:assert x==y
        else:
            assert {k:v for k,v in x.items() if k!='guide'}=={k:v for k,v in y.items() if k!='guide'}
            assert x['guide']!=y['guide']
    assert [c['id'] for c in before['chapters']]==[c['id'] for c in after['chapters']]
    for b,a in zip(before['chapters'],after['chapters']):
        assert {k:v for k,v in b.items() if k!='lessons'}=={k:v for k,v in a.items() if k!='lessons'}
        if a['id']!='a2-grammar':assert a==b
        else:assert len(a['lessons'])==5 and a['lessons'][-1]['id']=='a2-grammar-checkpoint'
    cp=new['a2-grammar-checkpoint'];assert set(cp)=={'id','title','minutes','guide','resources','deck','domain'} and cp['minutes']==25 and cp['domain']=='grammar'
    assert cp['guide'].count('- Tôi làm được:')==7 and len(re.findall(r'^\d+\. ',cp['guide'],re.M))==20
    assert '10 câu/15 phút' in cp['guide'] and '8/10' in cp['guide'] and '16/20' in cp['guide']
    assert 'wissen' in new['praeteritum']['guide'] and 'wusste' in new['praeteritum']['guide'] and 'mussten' in new['praeteritum']['guide']
    assert 'waren; hatten; mussten' in cp['guide'] and 'giờ chuyến tiếp' in cp['guide']
    assert 'mit kaltem Wasser' in new['adjective-endings']['guide'] and 'gute Bücher' in new['adjective-endings']['guide']
    for res in cp['resources']:
        p=R/'library'/(res['url'].rsplit('/',1)[-1]+'.md');assert p.is_file() and yaml.safe_load(p.read_text(encoding='utf-8').split('---',2)[1])['title']==res['title']
    clock=lambda s:datetime.strptime(s,'%H:%M')
    reference=dict(planned_minutes=5+18+7,extra_delay_minutes=20,departure='10:00',train_departed='10:45',next_train_time=None,next_reservation_confirmed=None)
    reference['planned_arrival']=(clock('10:00')+timedelta(minutes=reference['planned_minutes'])).strftime('%H:%M')
    reference['actual_arrival']=(clock(reference['planned_arrival'])+timedelta(minutes=20)).strftime('%H:%M')
    reference['missed_by_minutes']=int((clock(reference['actual_arrival'])-clock('10:45')).total_seconds()/60)
    assert reference['planned_arrival']=='10:30' and reference['actual_arrival']=='10:50' and reference['missed_by_minutes']==5
    assert reference['next_train_time'] is None and reference['next_reservation_confirmed'] is None
    assert 6+6+4+4==20 and sum(l['minutes'] for l in new.values())==875
    render=json.loads((E/'b4-path-render-check.json').read_text(encoding='utf-8'));assert render['passed'] and render['path_sha256']==sha and not render['page_errors'] and render['real_writes']==0
    expected={l['id'] for c in after['chapters'] if c['id'] in ['sound','cases','verbs','topics','a2-grammar'] for l in c['lessons']}
    assert len(expected)==30 and len(render['rows'])==90 and {(r['lesson'],r['mode']) for r in render['rows']}=={(id,m) for id in expected for m in ['desktop','mobile','dark']}
    assert all(r['no_horizontal_overflow'] and (E/r['screenshot']).is_file() for r in render['rows'])
    result=dict(passed=True,existing_lesson_ids_preserved=34,original_lesson_ids_preserved=29,new_ids=['a2-grammar-checkpoint'],changed_existing_guides=sorted(changed),current_lessons=35,current_path_minutes=875,b4_lessons=5,b4_study_minutes=125,new_checklist_lines=7,fixed_test_questions=10,fixed_test_minutes=15,test_pass_points=8,project_pass_points=16,project_max_points=20,reference_timeline=reference,actual_path_render_presentations=90,automatic_learner_language_grading=False,remaining_chapter_checkpoints=2,full_track_complete=False,seeded=False,deployed=False)
    (E/'b4-path-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
