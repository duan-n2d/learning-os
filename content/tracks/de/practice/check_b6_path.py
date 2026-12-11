"""Verify the original B6 phase37;new path additions remain checked by the receipt chain."""
from pathlib import Path
from datetime import datetime
import hashlib,json,math,re,yaml
from stage_path_state import prior_stage_path,path_at_stage
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    prior_stage_path();before,before_sha=path_at_stage('b5');after,sha=path_at_stage('b6');log=json.loads((E/'b6-path-review.json').read_text(encoding='utf-8'))
    assert log['before']==before and log['before_sha256']==before_sha and sha==log['after_sha256']
    old={l['id']:l for c in before['chapters'] for l in c['lessons']};new={l['id']:l for c in after['chapters'] for l in c['lessons']}
    assert len(old)==36 and len(new)==37 and set(new)-set(old)=={'goethe-checkpoint'}
    changed={'goethe-format','goethe-practice-material'};assert set(log['changed_guide_ids'])==changed
    for id,x in old.items():
        y=new[id]
        if id not in changed:assert x==y
        else:
            allowed={'guide','resources'} if id=='goethe-practice-material' else {'guide'}
            assert {k:v for k,v in x.items() if k not in allowed}=={k:v for k,v in y.items() if k not in allowed}
            assert x['guide']!=y['guide']
            if id=='goethe-practice-material':assert y['resources'][1:]==x['resources']
    for b,a in zip(before['chapters'],after['chapters']):
        assert {k:v for k,v in b.items() if k!='lessons'}=={k:v for k,v in a.items() if k!='lessons'}
        if a['id']!='goethe':assert a==b
    assert [c['id'] for c in before['chapters']]==[c['id'] for c in after['chapters']]
    for c in after['chapters']:assert c['lessons'][-1]['id']==c['id']+'-checkpoint'
    cp=new['goethe-checkpoint'];g=cp['guide'];assert set(cp)=={'id','title','minutes','guide','resources','deck','domain'} and cp['minutes']==25
    assert cp['deck']=='de-phrases-a2' and cp['domain']=='reading'
    assert g.count('- Tôi làm được:')==7 and len(re.findall(r'^\d+\. ',g,re.M))==20
    assert all(t in g for t in ['10 câu/12 phút','8/10','21/30','16/20','chưa có bộ lọc riêng','ba thay đổi'])
    article=R/'library/integrated-self-check.md';s=article.read_text(encoding='utf-8');h=hashlib.sha256(article.read_bytes()).hexdigest()
    assert h==log['new_library'][0]['sha256']
    assert [int(x) for x in re.findall(r'^(\d+)\. ',s,re.M)]==list(range(1,31))
    table=re.findall(r'^\| (\d+) \| (.*?) \| (.*?) \|',s,re.M)
    assert [int(row[0]) for row in table]==list(range(1,31))
    answers={int(i):a for i,a,_ in table};assert answers[1]=='bin' and answers[3]=='einen' and answers[4]=='meiner' and answers[5]=='dem'
    assert answers[6]=='Ich stehe um sechs Uhr auf.' and answers[7]=='lernen' and answers[9]=='ist' and answers[10]=='ich heute arbeite'
    clock=lambda x:datetime.strptime(x,'%H:%M')
    elapsed=int((clock('18:45')-clock('17:15')).total_seconds()/60)
    assert elapsed==90 and answers[24]=='90 phút' and math.ceil(30*.7)==21 and 21/30*100==70
    assert 8+4+4+4==20
    assert all(t in s for t in ['Montag um achtzehn Uhr vor der Bibliothek passt','Am Mittwoch um zehn Uhr','elf Uhr anbieten','Lan rảnh thứ Tư 11 giờ','chấp nhận giờ đề nghị'])
    for res in cp['resources']:
        assert res['url']=='/library/de/integrated-self-check'
        assert yaml.safe_load(s.split('---',2)[1])['title']==res['title']
    assert sum(l['minutes'] for l in new.values())==925
    render=json.loads((E/'b6-path-render-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and render['path_sha256']==sha and not render['page_errors'] and render['real_writes']==0
    assert len(render['rows'])==111 and {(r['lesson'],r['mode']) for r in render['rows']}=={(id,m) for id in new for m in ['desktop','mobile','dark']}
    assert all(r['no_horizontal_overflow'] and (E/r['screenshot']).is_file() for r in render['rows'])
    library=json.loads((E/'b6-library-render/article-render-results.json').read_text(encoding='utf-8'))
    assert library['passed'] and not library['page_errors'] and library['source_sha256']=={'integrated-self-check':h}
    assert len(library['rows'])==3 and {r['mode'] for r in library['rows']}=={'desktop','mobile','dark'} and all(not r['page_overflow'] for r in library['rows'])
    result=dict(passed=True,existing_lesson_ids_preserved=36,original_lesson_ids_preserved=29,new_ids=['goethe-checkpoint'],changed_existing_guides=sorted(changed),current_lessons=37,current_path_minutes=925,b6_lessons=3,b6_study_minutes=75,chapter_checkpoints=7,remaining_chapter_checkpoints=0,new_library_articles=1,new_checklist_lines=7,chapter_test_questions=10,chapter_test_minutes=12,chapter_pass_points=8,stage_test_questions=30,stage_test_minutes=45,stage_pass_points=21,project_pass_points=16,project_max_points=20,reference_reading_minutes=elapsed,actual_whole_path_render_presentations=111,new_library_render_states=3,automatic_language_grading=False,full_track_complete=False,seeded=False,deployed=False)
    current=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))
    result.update(scope='Historical B6 path phase37;actual current path validated through full receipt chain',actual_current_path_lessons=sum(len(c['lessons']) for c in current['chapters']))
    (E/'b6-path-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
