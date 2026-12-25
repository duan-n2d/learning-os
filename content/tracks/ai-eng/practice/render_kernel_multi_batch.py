"""Render a proposed question batch against captured real-Worker grading probes."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import time

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = None
DRAFT = None


def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def norm(value):return re.sub(r'\s+',' ',value).strip()


def main():
    global OUT,DRAFT
    parser=argparse.ArgumentParser();parser.add_argument('batch');parser.add_argument('phase');args=parser.parse_args()
    assert re.fullmatch(r'[0-9]{2}',args.batch) and re.fullmatch(r'[a-z0-9-]+',args.phase)
    OUT=ROOT/'practice/runtime-evidence'/args.phase
    DRAFT=f'question-kernel-replacement-drafts-{args.batch}.json'
    assert (OUT/'before.json').is_file()
    assert not (OUT/'draft-render.json').exists()
    grading=read(OUT/'draft-worker-grading.json');assert grading['passed']
    assert grading['draft_sha256']==sha(ROOT/DRAFT)
    assert grading['worker_sha256']==sha(ROOT.parents[2]/'worker/exam.ts')
    drafts=read(ROOT/DRAFT)['drafts']
    assert grading['checks']==23*len(drafts)
    questions=[];originals={}
    for index,draft in enumerate(drafts):
        q=draft['question'];qid='proposal-'+str(index)
        questions.append(dict(id=qid,domain='proposal',type=q['type'],difficulty=q['difficulty'],stem=q['stem'],options=q['options']))
        originals[qid]=q
    now=int(time.time()*1000);exam_id='kernel-proposals-only'
    exam=dict(id=exam_id,track_id='ai-eng',track_name='AI Engineering',lang='vi',mode='short',title='Unapplied proposal fixture',
              time_limit_s=None,pass_pct=70,started_at=now,submitted_at=None,deadline=None,server_now=now,questions=questions,
              answers=[],score=None,max_score=None,result=None,domain_names=dict(proposal='Proposal'))
    calls,errors,rows=[],[],[];theme=dict(value='light')

    def api(route):
        req=route.request;path=req.url.split('/api',1)[1].split('?',1)[0]
        calls.append(dict(method=req.method,path=path))
        if req.method=='POST':
            assert path.startswith('/exams/'+exam_id+'/check/')
            qid=path.rsplit('/',1)[-1];q=originals[qid]
            assert req.post_data_json['response']==q['answer']
            index=int(qid.split('-')[-1]);probe=grading['rows'][index]
            result=next(x['result'] for x in probe['results'] if type(x['response']) is list and x['response']==q['answer'])
            payload=dict(correct=bool(result['correct']),score=result['score'],feedback=result['feedback'],answer=q['answer'],explanation=q['explanation'])
        else:
            assert req.method=='GET'
            if path=='/settings':payload=dict(theme=theme['value'])
            elif path=='/exams/'+exam_id:payload=exam
            else:
                assert path in ['/tracks','/decks'],path
                payload=[]
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))

    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for width,height in [(390,844),(844,390),(1440,1000)]:
                for color in ['light','dark']:
                    theme['value']=color
                    context=browser.new_context(viewport=dict(width=width,height=height),color_scheme=color,reduced_motion='reduce')
                    context.add_init_script("localStorage.setItem('token','proposal-fixture-only')")
                    context.route('**/api/**',api)
                    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                    page.goto('http://127.0.0.1:4182/exam/'+exam_id,wait_until='domcontentloaded')
                    for index,q in enumerate(questions):
                        page.wait_for_function('(text)=>{const e=document.querySelector(".q-stem");return e&&e.innerText.replace(/\\s+/g," ").trim()===text}',arg=norm(q['stem']))
                        assert page.locator('.opts input').count()==4
                        assert [norm(s) for s in page.locator('.opts label > span:last-child').all_text_contents()]==[norm(s) for s in q['options']]
                        answer=originals[q['id']]['answer']
                        assert q['type']=='multi'
                        for choice in answer:page.locator('.opts input').nth(choice).check()
                        page.get_by_role('button',name='Kiểm tra',exact=True).click()
                        status=page.locator('[role="status"]');status.wait_for()
                        assert norm(originals[q['id']]['explanation']) in norm(status.inner_text())
                        assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                        if width==390 and color=='light':page.screenshot(path=str(OUT/('draft-'+str(index+1)+'-mobile.png')),full_page=True)
                        rows.append(dict(bank=drafts[index]['bank'],number=drafts[index]['number'],width=width,height=height,theme=color,stem_options_and_explanation_matched=True))
                        if index<len(questions)-1:page.get_by_role('button',name='Câu tiếp theo',exact=True).click()
                    context.close()
        finally:browser.close()
    assert len(rows)==6*len(drafts) and not errors and sum(x['method']=='POST' for x in calls)==len(rows)
    result=dict(passed=True,cases=rows,page_errors=errors,all_api_requests_intercepted=True,intercepted_check_posts=len(rows),
                real_database_writes=0,real_ai_requests=0,draft_sha256=sha(ROOT/DRAFT),
                worker_grading_sha256=sha(OUT/'draft-worker-grading.json'),helper_sha256=sha(Path(__file__)),
                ui_sha256={n:sha(ROOT.parents[2]/n) for n in ['src/screens/Exam.tsx','src/lib/markdown.ts']},
                screenshots_sha256={p.name:sha(p) for p in OUT.glob('draft-*-mobile.png')},
                limits='Desktop viewport emulation; fixture HTTP; no real Worker route/auth/D1 or physical-device/AT assessment.',applied=False,seeded=False,deployed=False)
    (OUT/'draft-render.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,proposal_presentations=len(rows),real_database_writes=0)))


if __name__=='__main__':main()
