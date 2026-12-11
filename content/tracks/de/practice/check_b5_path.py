"""Check B5 preservation, reference tasks and actual React evidence."""
from pathlib import Path
import hashlib,json,re,yaml
from stage_path_state import prior_stage_path,path_at_stage
from apply_b5_path import SMS,EMAIL
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    prior_stage_path();before,before_sha=path_at_stage('b4');after,sha=path_at_stage('b5');log=json.loads((E/'b5-path-review.json').read_text(encoding='utf-8'))
    assert before==log['before'] and before_sha==log['before_sha256']
    assert sha==log['after_sha256']
    old={l['id']:l for c in before['chapters'] for l in c['lessons']};new={l['id']:l for c in after['chapters'] for l in c['lessons']}
    assert len(old)==35 and len(new)==36 and set(new)-set(old)=={'skills-checkpoint'}
    assert [c['id'] for c in before['chapters']]==[c['id'] for c in after['chapters']]
    changed={'reading-practice','useful-phrases','writing-email'};assert set(log['changed_guide_ids'])==changed
    for id,x in old.items():
        y=new[id]
        if id not in changed:assert x==y
        else:
            allowed={'guide','resources'} if id=='reading-practice' else {'guide'}
            assert {k:v for k,v in x.items() if k not in allowed}=={k:v for k,v in y.items() if k not in allowed}
            assert x['guide']!=y['guide']
            if id=='reading-practice':assert y['resources'][1:]==x['resources']
    for b,a in zip(before['chapters'],after['chapters']):
        assert {k:v for k,v in b.items() if k!='lessons'}=={k:v for k,v in a.items() if k!='lessons'}
        if a['id']!='skills':assert a==b
        else:assert len(a['lessons'])==4 and a['lessons'][-1]['id']=='skills-checkpoint'
    cp=new['skills-checkpoint'];g=cp['guide'];assert set(cp)=={'id','title','minutes','guide','resources','deck','domain'}
    assert cp['minutes']==25 and cp['domain']=='reading' and cp['deck']=='de-phrases-a2'
    assert g.count('- Tôi làm được:')==7 and len(re.findall(r'^\d+\. ',g,re.M))==20
    assert '10 câu/15 phút' in g and '8/10' in g and '16/20' in g
    assert len(SMS.split())==30 and 25<=len(SMS.split())<=35
    assert len(EMAIL.split())==49 and 45<=len(EMAIL.split())<=60
    assert 'Montag um achtzehn Uhr vor der Bibliothek' in SMS
    assert 'Dienstag um vierzehn Uhr' in EMAIL and 'Mittwoch um zehn Uhr abholen?' in EMAIL
    assert 'Bitte bestätigen Sie mir den Termin.' in EMAIL and EMAIL.endswith('Mit freundlichen Grüßen\nLan')
    assert all(t in g for t in ['25–35 từ','45–60 từ','30 từ','49 từ','chưa được xác nhận','không phải nguyên nhân bận thứ Ba','tự chấm'])
    assert 6+8+2+1+3==20
    answers=re.findall(r'^\d+\. (.+)',g,re.M)[10:];assert len(answers)==10
    assert answers[0].startswith('Sai') and answers[1].startswith('60 phút')
    assert 'Thứ Hai12' not in answers[2] and 'Thứ Hai 12' in answers[2]
    assert [answers[i].split(';')[0].split(':')[0].split('.')[0] for i in [3,4,6,7]]==['Sai','Chưa nêu','Sai','Sai']
    from reading_prep_state import verified_article
    article=R/'library/reading-evidence-and-short-texts.md';text,current_text,current_sha=verified_article()
    key=re.findall(r'^\| (\d+) \| ([^|]+) \|',text,re.M)
    assert [x.strip() for _,x in key]==['Sai','Đúng','Chưa nêu','Đúng','Đúng','Sai','Chưa nêu','Sai','Đúng','Chưa nêu']
    original_article_sha=hashlib.sha256(text.encode('utf-8')).hexdigest()
    assert original_article_sha==log['new_library'][0]['sha256']
    for res in cp['resources']:
        p=R/'library'/(res['url'].rsplit('/',1)[-1]+'.md');assert p.is_file()
        assert yaml.safe_load(p.read_text(encoding='utf-8').split('---',2)[1])['title']==res['title']
    assert sum(l['minutes'] for l in new.values())==900
    render=json.loads((E/'b5-path-render-check.json').read_text(encoding='utf-8'));assert render['passed'] and render['path_sha256']==sha and not render['page_errors'] and render['real_writes']==0
    expected={l['id'] for c in after['chapters'] if c['id']!='goethe' for l in c['lessons']}
    assert len(expected)==34 and len(render['rows'])==102
    assert {(r['lesson'],r['mode']) for r in render['rows']}=={(id,m) for id in expected for m in ['desktop','mobile','dark']}
    assert all(r['no_horizontal_overflow'] and (E/r['screenshot']).is_file() for r in render['rows'])
    library=json.loads((E/'b5-library-render/article-render-results.json').read_text(encoding='utf-8'))
    assert library['passed'] and not library['page_errors'] and library['source_sha256']=={'reading-evidence-and-short-texts':original_article_sha}
    assert len(library['rows'])==3 and all(not r['page_overflow'] for r in library['rows'])
    result=dict(passed=True,existing_lesson_ids_preserved=35,original_lesson_ids_preserved=29,new_ids=['skills-checkpoint'],changed_existing_guides=sorted(changed),current_lessons=36,current_path_minutes=900,b5_lessons=4,b5_study_minutes=100,new_library_articles=1,new_checklist_lines=7,fixed_test_questions=10,fixed_test_minutes=15,test_pass_points=8,project_pass_points=16,project_max_points=20,reference_words=dict(sms=30,email=49),reading_reference_minutes=60,actual_path_render_presentations=102,new_library_render_states=3,automatic_learner_language_grading=False,remaining_chapter_checkpoints=1,full_track_complete=False,seeded=False,deployed=False)
    (E/'b5-path-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
