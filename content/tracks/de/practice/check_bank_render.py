"""Render every current bank question with real React inputs and worker-derived fixture results."""
from pathlib import Path
import argparse,hashlib,json,time,yaml
from playwright.sync_api import sync_playwright
from bank_batches import applied_batches,latest_batch
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def norm(text):return ' '.join(text.split())
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--only-batch',help='Render only a registered batch;does not claim full-bank rendering')
    args=parser.parse_args()
    probe=json.loads((E/'bank-worker-grading-check.json').read_text(encoding='utf-8'));assert probe['passed'];questions=[];original={};byprobe={r['id']:r for r in probe['rows']};theme={'value':'light'};now=int(time.time()*1000)
    for domain,sha in probe['source_sha256'].items():
        p=R/'questions'/(domain+'.yaml');assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
        for q in yaml.safe_load(p.read_text(encoding='utf-8'))['questions']:
            sid='s_'+hashlib.sha1(('de\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
            questions.append({'id':sid,'domain':domain,'type':q['type'],'stem':q['stem'],'options':q.get('options'),'difficulty':q['difficulty']});original[sid]=q
    total_bank_questions=len(questions)
    if args.only_batch:
        specs=[b for b in applied_batches() if b['slug']==args.only_batch]
        assert len(specs)==1,'Unknown applied batch'
        selected=set(specs[0]['log']['new_ids'])
        questions=[q for q in questions if q['id'] in selected]
        assert {q['id'] for q in questions}==selected
    exam={'id':'de-bank-fixture','track_id':'de','track_name':'Tiếng Đức','lang':'de-DE','mode':'short','title':'Kiểm giao diện ngân hàng de — fixture','time_limit_s':None,'pass_pct':70,'started_at':now,'submitted_at':None,'deadline':None,'server_now':now,'questions':questions,'answers':[],'score':None,'max_score':None,'result':None,'domain_names':{'grammar':'Grammatik','vocabulary':'Wortschatz','reading':'Lesen','writing':'Schreiben'}}
    calls=[];errors=[];rows=[]
    def route_api(route):
        req=route.request;path=req.url.split('/api',1)[1].split('?',1)[0];body=req.post_data_json if req.method!='GET' else None;calls.append({'method':req.method,'path':path,'body':body})
        if req.method!='GET':
            assert req.method=='POST' and path.startswith('/exams/de-bank-fixture/check/');sid=path.rsplit('/',1)[-1];p=byprobe[sid];q=original[sid];response=body['response']
            if q['type']=='multi':assert sorted(response)==sorted(p['good_response'])
            else:assert response==p['good_response']
            g=p['good_result'];payload={'correct':bool(g['correct']),'score':g['score'],'feedback':g['feedback'],'answer':q['answer'],'explanation':q['explanation']}
        elif path=='/settings':payload={'theme':theme['value']}
        elif path=='/exams/de-bank-fixture':payload=exam
        else:payload=[]
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
    changed={(r['domain'],r['index']+1) for r in json.loads((E/'bank-stable-field-review.json').read_text(encoding='utf-8'))['rows'] if 'options' in r['changed_fields'] or r['domain']=='writing'}
    changed|={(r['domain'],r['row']) for r in applied_batches()[-1]['log']['rows']}
    out=E/((args.only_batch+'-bank-target-render') if args.only_batch else latest_batch()+'-bank-render');out.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for mode,w,h,color in [('desktop',1440,1000,'light'),('mobile',390,844,'light'),('dark',1440,1000,'dark')]:
                theme['value']=color;c=browser.new_context(viewport={'width':w,'height':h},reduced_motion='reduce',color_scheme=color);c.add_init_script("localStorage.setItem('token','render-test-only')");c.route('**/api/**',route_api);page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:4182/exam/de-bank-fixture',wait_until='domcontentloaded')
                for index,q in enumerate(questions):
                    p=byprobe[q['id']];page.wait_for_function('(text)=>{const e=document.querySelector(".q-stem");return e&&e.innerText.replace(/\\s+/g," ").trim()===text}',arg=norm(q['stem']))
                    check=page.get_by_role('button',name='Kiểm tra',exact=True);assert check.is_disabled()
                    if q['type']=='single':page.locator('.opts input').nth(p['good_response']).check()
                    elif q['type']=='multi':
                        for n in p['good_response']:page.locator('.opts input').nth(n).check()
                    elif q['type']=='text':page.locator('input.textarea--tim').fill(p['good_response'])
                    else:page.locator('textarea.essay__box').fill(p['good_response'])
                    assert check.is_enabled();check.click();status=page.locator('[role="status"]');status.wait_for()
                    assert norm(original[q['id']]['explanation']) in norm(status.inner_text())
                    if q['type']=='essay':assert 'Fixture kiểm tra luồng rubric' in status.inner_text()
                    overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth+2');assert not overflow,(mode,p['domain'],p['row'])
                    shot=None
                    if (p['domain'],p['row']) in changed:
                        folder=out/mode;folder.mkdir(exist_ok=True);shot=str((folder/(p['domain']+'-'+str(p['row'])+'.png')).relative_to(E));page.screenshot(path=str(E/shot),full_page=True)
                    rows.append({'domain':p['domain'],'row':p['row'],'id':q['id'],'mode':mode,'input_type':q['type'],'stem_and_explanation_match_source':True,'page_overflow':overflow,'screenshot':shot,'essay_result_is_stub':q['type']=='essay'})
                    if index<len(questions)-1:page.get_by_role('button',name='Câu tiếp theo',exact=True).click()
                    if (index+1)%25==0:print(mode+':'+str(index+1)+' questions checked',flush=True)
                c.close();print(mode+':'+str(len(questions))+' bank questions rendered/answered with intercepted checks',flush=True)
            assert not errors and len(rows)==len(questions)*3 and len([c for c in calls if c['method']=='POST'])==len(questions)*3
        finally:browser.close()
    result={'passed':True,'questions':125,'presentations':375,'rows':rows,'page_errors':errors,'api_calls':calls,'source_sha256':probe['source_sha256'],'real_writes':0,'external_ai_calls':0,'seeded':False,'deployed':False,'scope':'Actual React short-test inputs and feedback;HTTP checks supplied from separate actual-worker-core probe;essay grader is a stub','limits':['This is not live Worker/D1/provider integration or an evaluation of AI writing grades.','Ten pending stem fixes mean current bank still has known semantic/context issues.']}
    result.update(questions=len(questions),presentations=len(rows),total_bank_questions=total_bank_questions,only_batch=args.only_batch)
    if args.only_batch:result['scope']='Actual React inputs/feedback for only the selected batch;not a full-bank run;HTTP checks supplied from actual-worker-core probe;essay grader is a stub'
    report=args.only_batch+'-bank-target-render-check.json' if args.only_batch else 'bank-render-check.json'
    (E/report).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'passed':True,'questions':len(questions),'presentations':len(rows),'real_writes':0,'only_batch':args.only_batch}))
if __name__=='__main__':main()
