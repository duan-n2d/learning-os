"""Check a reviewed bank's preserved identities and actual React inputs/feedback."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess
import time
from datetime import datetime, timezone
import yaml
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parents[2]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sid(domain,q):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
def norm(s):return re.sub(r'\s+',' ',s).strip()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('bank');parser.add_argument('batch');args=parser.parse_args()
    assert all(re.fullmatch('[a-z0-9-]+',x) for x in [args.bank,args.batch])
    out=ROOT/'practice/runtime-evidence'/args.batch
    before=read(out/'before.json');review=read(out/'review.json');grading=read(out/'worker-grading.json')
    path=ROOT/'questions'/(args.bank+'.yaml');doc=yaml.safe_load(path.read_text(encoding='utf-8'))
    assert sha(path)==review['source_sha256']==grading['source_sha256'] and grading['passed']
    assert grading['worker_sha256']==sha(REPO/'worker/exam.ts')
    for a,b in zip(before['before']['questions'],doc['questions']):
        assert sid(doc['domain'],a)==sid(doc['domain'],b)
        assert {k:v for k,v in a.items() if k not in ['options','answer','explanation']}=={k:v for k,v in b.items() if k not in ['options','answer','explanation']}
        if a['type']=='essay':assert a['answer']==b['answer']
    assert len(before['before']['questions'])==len(doc['questions'])==len(review['rows'])
    for p,h in before['protected_sources'].items():assert sha(ROOT/p)==h,p
    all_ids=[]
    for p in (ROOT/'questions').glob('*.yaml'):
        d=yaml.safe_load(p.read_text(encoding='utf-8'));all_ids += [sid(d['domain'],q) for q in d['questions']]
    assert len(all_ids)==len(set(all_ids))==350
    native=read(out/'native-references.json') if (out/'native-references.json').exists() else None
    if native:assert native['passed'] and native['source_sha256']==sha(path)
    questions=[dict(id=sid(doc['domain'],q),domain=doc['domain'],type=q['type'],difficulty=q['difficulty'],stem=q['stem'],options=q.get('options')) for q in doc['questions']]
    originals={sid(doc['domain'],q):q for q in doc['questions']};probes={r['id']:r for r in grading['rows']}
    now=int(time.time()*1000);exam_id='ai-question-review'
    exam=dict(id=exam_id,track_id='ai-eng',track_name='AI Engineering',lang='vi',mode='short',title='Kiểm ngân hàng '+args.bank+' — fixture',time_limit_s=None,pass_pct=70,started_at=now,submitted_at=None,deadline=None,server_now=now,questions=questions,answers=[],score=None,max_score=None,result=None,domain_names={doc['domain']:doc['domain']})
    calls=[];errors=[];rows=[];theme={'value':'light'}
    def route_api(route):
        req=route.request;p=req.url.split('/api',1)[1].split('?',1)[0];calls.append(dict(method=req.method,path=p))
        if req.method!='GET':
            assert req.method=='POST' and p.startswith('/exams/'+exam_id+'/check/')
            qid=p.rsplit('/',1)[-1];q=originals[qid];response=req.post_data_json['response'];probe=probes[qid]
            assert response==probe['correct_response']
            g=next(x['result'] for x in probe['results'] if x['response']==response)
            payload=dict(correct=bool(g['correct']),score=g['score'],feedback=g['feedback'],answer=q['answer'],explanation=q['explanation'])
        elif p=='/settings':payload=dict(theme=theme['value'])
        elif p=='/exams/'+exam_id:payload=exam
        else:payload=[]
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for mode,w,h,color in [('desktop',1440,1000,'light'),('mobile',390,844,'light'),('dark',1440,1000,'dark')]:
                theme['value']=color;c=browser.new_context(viewport=dict(width=w,height=h),color_scheme=color,reduced_motion='reduce')
                c.add_init_script("localStorage.setItem('token','render-test-only')");c.route('**/api/**',route_api)
                page=c.new_page();page.on('pageerror',lambda error:errors.append(str(error)))
                page.goto('http://127.0.0.1:4182/exam/'+exam_id,wait_until='domcontentloaded')
                for i,q in enumerate(questions):
                    page.wait_for_function('(text)=>{const e=document.querySelector(".q-stem");return e&&e.innerText.replace(/\\s+/g," ").trim()===text}',arg=norm(q['stem']))
                    button=page.get_by_role('button',name='Kiểm tra',exact=True);assert button.is_disabled()
                    response=probes[q['id']]['correct_response']
                    if q['type']=='single':page.locator('.opts input').nth(response).check()
                    elif q['type']=='multi':
                        for n in response:page.locator('.opts input').nth(n).check()
                    elif q['type']=='text':page.locator('input.textarea--tim').fill(response)
                    elif q['type']=='essay':page.locator('textarea.essay__box').fill(response)
                    else:raise AssertionError('Supply explicit essay fixtures first')
                    button.click();status=page.locator('[role="status"]');status.wait_for()
                    assert norm(originals[q['id']]['explanation']) in norm(status.inner_text())
                    if q['type']=='essay':assert 'Fixture kiểm delegation rubric' in status.inner_text()
                    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                    if i+1 in [1,2,8,22,38]:page.screenshot(path=str(out/(mode+'-q'+str(i+1)+'.png')),full_page=True)
                    rows.append(dict(number=i+1,id=q['id'],mode=mode,type=q['type'],source_text_matched=True,page_overflow=False,essay_result_is_stub=q['type']=='essay'))
                    if i<len(questions)-1:page.get_by_role('button',name='Câu tiếp theo',exact=True).click()
                c.close();print(mode+': '+str(len(questions))+' questions passed',flush=True)
        finally:browser.close()
    assert len(rows)==len(questions)*3 and not errors and sum(c['method']=='POST' for c in calls)==len(rows)
    commands=[]
    for name in ['validate','content:check']:
        result=subprocess.run(['npm.cmd','run',name],cwd=REPO,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace',check=False)
        log=out/(name.replace(':','-')+'.log');log.write_text(result.stdout,encoding='utf-8')
        commands.append(dict(command='npm run '+name,exit_code=result.returncode,log=str(log.relative_to(ROOT)).replace('\\','/'),sha256=sha(log)))
        assert result.returncode==0,result.stdout[-2500:]
    assert sha(path)==review['source_sha256']
    assert all(sha(ROOT/p)==h for p,h in before['protected_sources'].items())
    result=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),bank=args.bank,
        reviewed_questions=len(questions),total_question_ids_compared=350,id_changes=0,
        protected_sources_unchanged=len(before['protected_sources']),browser_presentations=len(rows),
        rows=rows,page_errors=errors,api_calls=calls,api_fixture_only=True,real_database_writes=0,
        worker_grading_checks=grading['checks'],source_sha256=sha(path),review_sha256=sha(out/'review.json'),
        worker_grading_sha256=sha(out/'worker-grading.json'),native_references_sha256=sha(out/'native-references.json') if native else None,
        helper_sha256=sha(Path(__file__)),ui_sha256=sha(REPO/'src/screens/Exam.tsx'),commands=commands,
        full_track_review_complete=False,seeded=False,deployed=False)
    (out/'check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,reviewed_questions=len(questions),worker_checks=grading['checks'],browser_presentations=len(rows),ids_changed=0)))


if __name__=='__main__':main()
