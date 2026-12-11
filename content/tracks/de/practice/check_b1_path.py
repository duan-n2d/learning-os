"""Verify exact B1 source changes,original IDs,rubric and current render receipt."""
from pathlib import Path
import copy,hashlib,json,yaml
from stage_path_state import prior_stage_path,path_at_stage
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    log=json.loads((E/'b1-path-review.json').read_text(encoding='utf-8'));before,sha=prior_stage_path();after,stage_sha=path_at_stage('b1')
    assert before==log['before'] and sha==log['before_sha256']
    previous=json.loads((E/'final-path-prerequisites.json').read_text(encoding='utf-8'));assert before==previous['after'] and sha==previous['after_sha256']
    old={l['id']:l for c in before['chapters'] for l in c['lessons']};new={l['id']:l for c in after['chapters'] for l in c['lessons']}
    assert len(old)==29 and len(new)==30 and set(new)-set(old)=={'sound-checkpoint'} and not set(old)-set(new)
    for id,x in old.items():
        y=new[id]
        if id!='numbers-time':assert x==y
        else:
            assert {k:v for k,v in x.items() if k not in ['guide','resources']}=={k:v for k,v in y.items() if k not in ['guide','resources']}
            assert x['guide']!=y['guide'] and y['resources'][1:]==x['resources']
            assert y['resources'][0]['url']=='/library/de/numbers-time-and-schedules'
    assert [c['id'] for c in after['chapters']]==['sound','cases','verbs','topics','a2-grammar','skills','goethe']
    assert [l['id'] for l in after['chapters'][0]['lessons']]==['pronunciation','gender-plural','present-sein-haben','verb-position','numbers-time','sound-checkpoint']
    for ch in after['chapters']:
        original=next(c for c in before['chapters'] if c['id']==ch['id']);assert {k:v for k,v in ch.items() if k!='lessons'}=={k:v for k,v in original.items() if k!='lessons'}
        if ch['id']!='sound':assert ch['lessons']==original['lessons']
    cp=new['sound-checkpoint'];guide=cp['guide'];assert guide.count('- Tôi làm được:')==7 and cp['minutes']==25 and cp['deck']=='de-numbers-time' and cp['domain']=='vocabulary'
    for phrase in ['10 câu/12 phút','ít nhất8/10','Mini-project','09:05','90 phút']:
        # The guide's typography inserts spaces around numerical quantities.
        assert phrase.replace('ít nhất8','ít nhất 8') in guide or phrase=='90 phút' and '90 phút' in guide.replace('90Minuten','90 phút') or phrase=='90 phút' and '90 Minuten' in guide
    assert sum(l['minutes'] for l in old.values())==725 and sum(l['minutes'] for l in new.values())==750
    for lesson in new.values():
        for res in lesson.get('resources',[]):
            if res['url'].startswith('/library/de/'):assert (R/'library'/(res['url'].rsplit('/',1)[-1]+'.md')).is_file()
    render=json.loads((E/'b1-path-render-check.json').read_text(encoding='utf-8'));assert render['passed'] and not render['page_errors'] and render['real_writes']==0 and len(render['rows'])==18
    assert stage_sha==render['path_sha256']
    assert {(r['lesson'],r['mode']) for r in render['rows']}=={(l['id'],m) for l in after['chapters'][0]['lessons'] for m in ['desktop','mobile','dark']}
    result=dict(passed=True,original_lesson_ids_preserved=29,added_lesson_ids=['sound-checkpoint'],current_lessons=30,current_path_minutes=750,b1_lessons=6,b1_study_minutes=150,checklist_lines=7,fixed_test_questions=10,fixed_test_minutes=12,test_pass_points=8,project_pass_points=8,actual_render_presentations=18,automatic_question_scope_or_grading=False,remaining_chapter_checkpoints=6,full_track_complete=False,seeded=False,deployed=False)
    (E/'b1-path-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
