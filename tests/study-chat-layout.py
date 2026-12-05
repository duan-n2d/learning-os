"""Exercise actual Exam/Focus UI with fixture APIs; no real learner/model writes."""
import argparse,json,time
from pathlib import Path
from playwright.sync_api import sync_playwright

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--url',required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    rows=[];errors=[];requests=[];now=int(time.time()*1000)
    explanation='Giải thích giả để kiểm vùng feedback: schema hợp lệ không tự cấp quyền. '*22
    note='Ghi chú giả giữ nguyên khi mở và đóng chat.'
    question=dict(id='q-study',domain='test',type='multi',difficulty=2,stem='Câu hỏi giả kiểm giao diện',options=['A','B','C','D'],answer=[0,3],explanation=explanation)
    exam=dict(id='study-fixture',track_id='ai-eng',track_name='AI Engineering',lang='vi',mode='short',title='Bài kiểm giao diện',time_limit_s=None,pass_pct=70,started_at=now,submitted_at=None,deadline=None,server_now=now,questions=[question],answers=[dict(question_id='q-study',response=[0,3],correct=1,score=1,feedback=None)],score=None,max_score=None,result=None,domain_names={'test':'Test'})
    lesson=dict(id='study-lesson',chapter_id='study-chapter',track_id='ai-eng',position=0,title='Phiên học giả',minutes=25,guide='Đọc và giữ ghi chú; dùng nút Hỏi AI trên thanh đầu trang. '*8,resources=[],deck_id=None,domain=None,status='new',mastered_at=None,notes=1,learn_id=None)
    focus=dict(id='study-fixture',track_id='ai-eng',lesson_id=lesson['id'],planned_min=25,extra_min=0,started_at=now,ended_at=None,ended_early=False,server_now=now,lesson=lesson,track_name='AI Engineering',chapter_title='Fixture',note=dict(id='study-note',body=note))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for route in ['exam','focus']:
                for width,height in [(320,640),(390,844),(768,1024),(844,390),(1440,1000)]:
                    for theme in ['light','dark']:
                        context=browser.new_context(viewport=dict(width=width,height=height),color_scheme=theme,reduced_motion='reduce',service_workers='block')
                        context.add_init_script("localStorage.setItem('token','study-browser-fixture-only')")
                        def api(intercept):
                            req=intercept.request;path=req.url.split('/api',1)[1].split('?',1)[0];requests.append(dict(method=req.method,path=path))
                            assert req.method=='GET', (req.method,path)
                            if path=='/settings':payload=dict(theme=theme)
                            elif path=='/exams/study-fixture':payload=exam
                            elif path=='/focus/study-fixture':payload=focus
                            else:
                                assert path in ['/tracks','/decks','/chat/threads'];payload=[]
                            intercept.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
                        context.route('**/api/**',api);page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                        page.goto(args.url.rstrip('/')+'/'+route+'/study-fixture',wait_until='domcontentloaded')
                        if route=='exam':page.locator('.opts input').first.wait_for()
                        target=page.locator('[role="status"]') if route=='exam' else page.locator('textarea')
                        target.wait_for();assert page.locator('.chat__fab').count()==0
                        if route=='focus':assert target.input_value()==note
                        else:assert page.locator('.opts input:checked').count()==2
                        launcher=page.get_by_role('button',name='Mở khung chat hỏi AI',exact=True);assert launcher.count()==1
                        launcher.press('Enter')
                        dialog=page.get_by_role('dialog',name='Hỏi AI',exact=True);dialog.wait_for()
                        dialog.get_by_role('button',name='Đóng',exact=True).click()
                        assert page.locator('.chat__fab').count()==0
                        launcher.click();dialog.wait_for();dialog.get_by_role('button',name='Đóng',exact=True).click()
                        assert page.locator('.chat__fab').count()==0
                        target.scroll_into_view_if_needed()
                        for delta in [0,100,250]:
                            page.evaluate('(d)=>scrollBy(0,d)',delta)
                            page.evaluate('()=>new Promise(r=>requestAnimationFrame(r))')
                            points=target.evaluate("""el=>{
                                const r=el.getBoundingClientRect(),lo=Math.max(95,r.top+5),hi=Math.min(innerHeight-8,r.bottom-5);
                                if(hi<=lo)return [];
                                return [.15,.5,.85].flatMap(x=>[.15,.5,.85].map(y=>{
                                    const hit=document.elementFromPoint(r.left+r.width*x,lo+(hi-lo)*y);
                                    return hit===el||el.contains(hit);
                                }));
                            }""")
                            assert all(points), (route,width,height,theme,points)
                        if route=='focus':assert target.input_value()==note
                        else:assert page.locator('.opts input:checked').count()==2
                        assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                        rows.append(dict(route=route,width=width,height=height,theme=theme,header_chat_reopens=True,no_floating_launcher=True,state_preserved=True,visible_target_hit_tests=True))
                        context.close()
        finally:browser.close()
    assert len(rows)==20 and not errors
    result=dict(passed=True,cases=rows,page_errors=errors,all_API_requests_intercepted=True,real_learner_writes=0,real_AI_calls=0,limits='Chromium viewport emulation; not physical-device or complete accessibility certification.')
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(passed=True,cases=len(rows))))
if __name__=='__main__':main()
