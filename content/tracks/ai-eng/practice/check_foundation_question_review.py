"""Check unchanged identities and source-matched feedback after B1 option permutation."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import hashlib
import json
import re
import subprocess
import time
import yaml
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parents[2]
OUT=ROOT/'practice/runtime-evidence/foundation-question-review'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sid(domain,q):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
def norm(s):return re.sub(r'\s+',' ',s).strip()


def main():
    before=read(OUT/'before.json');review=read(OUT/'review.json');grading=read(OUT/'worker-grading.json')
    path=ROOT/'questions/foundations.yaml';doc=yaml.safe_load(path.read_text(encoding='utf-8'))
    assert sha(path)==review['source_after_sha256']==grading['source_sha256']
    assert grading['passed'] and grading['checks']==350 and len(review['rows'])==50
    assert grading['worker_sha256']==sha(REPO/'worker/exam.ts')
    for old,new in zip(before['before']['questions'],doc['questions']):
        assert sid(doc['domain'],old)==sid(doc['domain'],new)
        assert {k:v for k,v in old.items() if k not in ['options','answer','explanation']}=={k:v for k,v in new.items() if k not in ['options','answer','explanation']}
        assert Counter(old['options'])==Counter(new['options'])
        assert old['options'][old['answer']]==new['options'][new['answer']]
    for p,h in before['protected_sources'].items():assert sha(ROOT/p)==h,p
    # Compare every current bank ID with this batch's saved before-state, not just 50 edited rows.
    all_ids=[]
    for p in sorted((ROOT/'questions').glob('*.yaml')):
        d=yaml.safe_load(p.read_text(encoding='utf-8'));all_ids += [sid(d['domain'],q) for q in d['questions']]
    assert len(all_ids)==len(set(all_ids))==350
    assert review['cycle_guess_score_before']==50 and review['cycle_guess_score_after']==7
    questions=[dict(id=sid(doc['domain'],q),domain=doc['domain'],type=q['type'],difficulty=q['difficulty'],stem=q['stem'],options=q['options']) for q in doc['questions']]
    originals={sid(doc['domain'],q):q for q in doc['questions']};probes={r['id']:r for r in grading['rows']}
    now=int(time.time()*1000)
    exam=dict(id='ai-foundation-review',track_id='ai-eng',track_name='AI Engineering',lang='vi',mode='short',title='Kiểm ngân hàng nền tảng — fixture',time_limit_s=None,pass_pct=70,started_at=now,submitted_at=None,deadline=None,server_now=now,questions=questions,answers=[],score=None,max_score=None,result=None,domain_names={'foundations':'Nền tảng'})
    calls=[];errors=[];rows=[];theme={'value':'light'}
    def route_api(route):
        req=route.request;p=req.url.split('/api',1)[1].split('?',1)[0]
        calls.append(dict(method=req.method,path=p))
        if req.method!='GET':
            assert req.method=='POST' and p.startswith('/exams/ai-foundation-review/check/')
            qid=p.rsplit('/',1)[-1];q=originals[qid];response=req.post_data_json['response']
            assert response==q['answer']
            g=next(x['result'] for x in probes[qid]['results'] if type(x['response']) is int and x['response']==response)
            payload=dict(correct=bool(g['correct']),score=g['score'],feedback=g['feedback'],answer=q['answer'],explanation=q['explanation'])
        elif p=='/settings':payload=dict(theme=theme['value'])
        elif p=='/exams/ai-foundation-review':payload=exam
        else:payload=[]
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for mode,w,h,color in [('desktop',1440,1000,'light'),('mobile',390,844,'light'),('dark',1440,1000,'dark')]:
                theme['value']=color;c=browser.new_context(viewport=dict(width=w,height=h),color_scheme=color,reduced_motion='reduce')
                c.add_init_script("localStorage.setItem('token','render-test-only')");c.route('**/api/**',route_api)
                page=c.new_page();page.on('pageerror',lambda error:errors.append(str(error)))
                page.goto('http://127.0.0.1:4182/exam/ai-foundation-review',wait_until='domcontentloaded')
                for i,q in enumerate(questions):
                    page.wait_for_function('(text)=>{const e=document.querySelector(".q-stem");return e&&e.innerText.replace(/\\s+/g," ").trim()===text}',arg=norm(q['stem']))
                    button=page.get_by_role('button',name='Kiểm tra',exact=True);assert button.is_disabled()
                    inputs=page.locator('.opts input');assert inputs.count()==4
                    inputs.nth(originals[q['id']]['answer']).check();button.click()
                    status=page.locator('[role="status"]');status.wait_for()
                    assert norm(originals[q['id']]['explanation']) in norm(status.inner_text())
                    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                    if i+1 in [1,19,35,48]:page.screenshot(path=str(OUT/(mode+'-q'+str(i+1)+'.png')),full_page=True)
                    rows.append(dict(number=i+1,id=q['id'],mode=mode,source_text_matched=True,page_overflow=False))
                    if i<49:page.get_by_role('button',name='Câu tiếp theo',exact=True).click()
                c.close();print(mode+': 50 questions passed',flush=True)
        finally:browser.close()
    assert len(rows)==150 and not errors and sum(c['method']=='POST' for c in calls)==150
    commands=[]
    for name in ['validate','content:check']:
        result=subprocess.run(['npm.cmd','run',name],cwd=REPO,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace',check=False)
        log=OUT/(name.replace(':','-')+'.log');log.write_text(result.stdout,encoding='utf-8')
        commands.append(dict(command='npm run '+name,exit_code=result.returncode,log=str(log.relative_to(ROOT)).replace('\\','/'),sha256=sha(log)))
        assert result.returncode==0,result.stdout[-2500:]
    assert sha(path)==review['source_after_sha256']
    assert all(sha(ROOT/p)==h for p,h in before['protected_sources'].items())
    result=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),reviewed_questions=50,
        total_question_ids_compared=350,id_changes=0,protected_sources_unchanged=len(before['protected_sources']),
        browser_presentations=150,rows=rows,page_errors=errors,api_calls=calls,api_fixture_only=True,
        real_database_writes=0,worker_grading_checks=350,source_sha256=sha(path),
        review_sha256=sha(OUT/'review.json'),worker_grading_sha256=sha(OUT/'worker-grading.json'),
        helper_sha256=sha(Path(__file__)),ui_sha256=sha(REPO/'src/screens/Exam.tsx'),commands=commands,
        pending_original_card_cases_not_applied=23,full_track_review_complete=False,seeded=False,deployed=False)
    (OUT/'check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,reviewed_questions=50,worker_checks=350,browser_presentations=150,ids_changed=0)))


if __name__=='__main__':main()
