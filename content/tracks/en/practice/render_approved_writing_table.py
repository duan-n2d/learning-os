"""Exercise the actual essay UI with the recorded Worker probe; no real AI/D1."""
from pathlib import Path
import hashlib,json,time
from playwright.sync_api import sync_playwright

R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/2026-12-05-approved-writing-table'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return ' '.join(s.split())
def main():
    assert not (O/'render.json').exists()
    proof=json.loads((O/'worker.json').read_text(encoding='utf-8'));assert proof['passed']
    assert sha(R/'questions/writing.yaml')==proof['question_file_sha256']
    q=proof['question'];qid=proof['id'];now=int(time.time()*1000)
    exam=dict(id='approved-writing-table',track_id='en',track_name='IELTS 7.0+',lang='en-US',mode='short',title='Approved writing fixture',time_limit_s=None,pass_pct=70,started_at=now,submitted_at=None,deadline=None,server_now=now,questions=[dict(id=qid,domain='writing',type='essay',difficulty=2,stem=q['stem'],options=None)],answers=[],score=None,max_score=None,result=None,domain_names=dict(writing='Writing'))
    rows=[];errors=[];requests=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for width,height in [(390,844),(844,390),(1440,1000)]:
                for theme in ['light','dark']:
                    context=browser.new_context(viewport=dict(width=width,height=height),color_scheme=theme,reduced_motion='reduce')
                    context.add_init_script("localStorage.setItem('token','writing-fixture-only')")
                    def api(route):
                        req=route.request;path=req.url.split('/api',1)[1].split('?',1)[0];requests.append(dict(method=req.method,path=path))
                        if req.method=='POST':
                            assert path=='/exams/approved-writing-table/check/'+qid and req.post_data_json['response']==proof['response']
                            payload=dict(correct=True,score=proof['result']['score'],feedback=proof['result']['feedback'],answer=q['answer'],explanation=q['explanation'])
                        else:
                            assert req.method=='GET'
                            if path=='/settings':payload=dict(theme=theme)
                            elif path=='/exams/approved-writing-table':payload=exam
                            else:assert path in ['/tracks','/decks'];payload=[]
                        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
                    context.route('**/api/**',api);page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                    page.goto('http://127.0.0.1:4182/exam/approved-writing-table',wait_until='domcontentloaded')
                    page.locator('.q-stem').wait_for();assert norm(page.locator('.q-stem').inner_text())==norm(q['stem'])
                    assert page.locator('.opts input').count()==0
                    page.locator('textarea.essay__box').fill(proof['response'])
                    assert str(proof['response_words']) in page.locator('label.essay').inner_text()
                    page.get_by_role('button',name='Kiểm tra',exact=True).click()
                    status=page.locator('[role="status"]');status.wait_for()
                    assert norm(q['explanation']) in norm(status.inner_text())
                    assert 'Fixture rubric delegation' in status.inner_text()
                    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                    page.evaluate('()=>document.fonts.ready')
                    image='writing-'+str(width)+'-'+theme+'.png';page.screenshot(path=str(O/image),full_page=True)
                    rows.append(dict(width=width,height=height,theme=theme,essay_input_and_feedback_matched=True,screenshot=image,sha256=sha(O/image)))
                    context.close()
        finally:browser.close()
    assert len(rows)==6 and not errors and sum(r['method']=='POST' for r in requests)==6
    result=dict(passed=True,cases=rows,page_errors=errors,requests=requests,source_sha256=proof['question_file_sha256'],worker_evidence_sha256=sha(O/'worker.json'),helper_sha256=sha(Path(__file__)),UI_sha256={n:sha(R.parents[2]/n) for n in ['src/screens/Exam.tsx','src/lib/markdown.ts']},real_AI_calls=0,real_database_writes=0,limits='Browser viewport emulation and intercepted API only; no real AI score, HTTP Worker/D1, physical-device, accessibility or all-control hit-target assessment.')
    (O/'render.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,presentations=6,essay_textarea=True,real_AI_calls=0)))
if __name__=='__main__':main()
