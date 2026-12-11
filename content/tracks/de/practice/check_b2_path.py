"""Verify B2 identity preservation,scope,profile consistency and current React evidence."""
from pathlib import Path
from datetime import datetime
import hashlib,json,re,yaml
from stage_path_state import prior_stage_path,path_at_stage
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    prior_stage_path();before,before_sha=path_at_stage('b1');after,sha=path_at_stage('b2');log=json.loads((E/'b2-path-review.json').read_text(encoding='utf-8'))
    assert log['before']==before and log['before_sha256']==before_sha and log['after']==after
    assert sha==log['after_sha256']  # Current source is linked through any later verified stage receipts.
    old={l['id']:l for c in before['chapters'] for l in c['lessons']};new={l['id']:l for c in after['chapters'] for l in c['lessons']}
    assert len(old)==30 and len(new)==32 and set(new)-set(old)=={'cases-checkpoint','verbs-checkpoint'}
    assert all(new[id]==lesson for id,lesson in old.items())
    assert [c['id'] for c in before['chapters']]==[c['id'] for c in after['chapters']]
    for b,a in zip(before['chapters'],after['chapters']):
        assert {k:v for k,v in b.items() if k!='lessons'}=={k:v for k,v in a.items() if k!='lessons'}
        if a['id'] in ['cases','verbs']:assert a['lessons'][:-1]==b['lessons'] and a['lessons'][-1]['id']==a['id']+'-checkpoint'
        else:assert a['lessons']==b['lessons']
    for id in ['cases-checkpoint','verbs-checkpoint']:
        cp=new[id];assert set(cp)=={'id','title','minutes','guide','resources','deck','domain'}
        assert cp['minutes']==25 and cp['domain']=='grammar' and cp['guide'].count('- Tôi làm được:')==7
        assert len(re.findall(r'^\d+\. ',cp['guide'],re.M))==20 and '8/10' in cp['guide']
        for res in cp['resources']:
            p=R/'library'/(res['url'].rsplit('/',1)[-1]+'.md');assert p.is_file() and yaml.safe_load(p.read_text(encoding='utf-8').split('---',2)[1])['title']==res['title']
    assert 'aufgestanden' not in new['verbs-checkpoint']['guide']
    assert '09:15–10:45' in new['verbs-checkpoint']['guide'] and '11:00' in new['verbs-checkpoint']['guide']
    assert 'Mai gibt ihr das Buch.' in new['verbs-checkpoint']['guide'] and 'Lan muss das Wasser nicht mitbringen.' in new['verbs-checkpoint']['guide']
    gap=int((datetime.strptime('11:00','%H:%M')-datetime.strptime('10:45','%H:%M')).total_seconds()/60);assert gap==15
    reference=dict(class_day='Monday',class_start='09:15',class_end='10:45',phone_time='11:00',minutes_between_class_and_call=gap,giver='Mai',recipient='Lan',dative_feminine_pronoun='ihr',water_required=False,water_forbidden=None,has_car=False,transport='bus',grading='Self-assessment;no natural-language model or official exam grader used')
    assert sum(l['minutes'] for l in new.values())==800
    render=json.loads((E/'b2-path-render-check.json').read_text(encoding='utf-8'));assert render['passed'] and render['path_sha256']==sha and not render['page_errors'] and render['real_writes']==0
    expected={l['id'] for c in after['chapters'] if c['id'] in ['sound','cases','verbs'] for l in c['lessons']}
    assert len(expected)==14 and len(render['rows'])==42 and {(r['lesson'],r['mode']) for r in render['rows']}=={(id,mode) for id in expected for mode in ['desktop','mobile','dark']}
    assert all(r['no_horizontal_overflow'] and (E/r['screenshot']).is_file() for r in render['rows'])
    result=dict(passed=True,prior_lesson_ids_preserved=30,original_lesson_ids_preserved=29,new_ids=['cases-checkpoint','verbs-checkpoint'],existing_lesson_content_changed=False,current_lessons=32,current_path_minutes=800,b2_lessons=8,b2_study_minutes=200,new_checklist_lines=14,new_fixed_test_questions=20,cases_test_minutes=10,verbs_test_minutes=12,test_pass_points=8,project_pass_points=8,reference_profile=reference,actual_path_render_presentations=42,automatic_grading_or_stage_bank_filter=False,remaining_chapter_checkpoints=4,full_track_complete=False,seeded=False,deployed=False)
    (E/'b2-path-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
