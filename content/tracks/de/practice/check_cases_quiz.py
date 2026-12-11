"""Exercise actual Learn quiz scoring and feedback with read fixtures and intercepted writes."""
from pathlib import Path
import argparse,hashlib,json
from playwright.sync_api import sync_playwright
from check_render import lessons
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--lessons',default='akkusativ,dativ-praepositionen,negation-nicht-kein');parser.add_argument('--out',type=Path,default=E/'cases-quiz-render');parser.add_argument('--report',default='cases-quiz-check.json');args=parser.parse_args()
    wanted=set(args.lessons.split(','));data=lessons(None);byid={l['id']:l for l in data};selected=[l for l in data if l['slug'] in wanted];assert {l['slug'] for l in selected}==wanted
    calls=[];errors=[];results=[];theme={'value':'light'}
    def route_api(route):
        req=route.request;path=req.url.split('/api',1)[1].split('?',1)[0];body=req.post_data_json if req.method!='GET' else None
        calls.append({'method':req.method,'path':path,'body':body})
        if req.method!='GET':
            assert req.method=='PUT' and path.startswith('/learn/de/') and path.endswith('/progress'),path;payload={'ok':True}
        elif path=='/settings':payload={'theme':theme['value']}
        elif path=='/learn':payload=data
        elif path.startswith('/learn/'):payload=byid[path.removeprefix('/learn/')]
        else:payload=[]
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
    out=args.out;out.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for mode,w,h in [('desktop',1440,1000),('mobile',390,844)]:
                for lesson in selected:
                    for correct in [True,False]:
                        context=browser.new_context(viewport={'width':w,'height':h},reduced_motion='reduce');context.add_init_script("localStorage.setItem('token','render-test-only')");context.route('**/api/**',route_api)
                        page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                        page.goto('http://127.0.0.1:4182/learn/'+lesson['id'],wait_until='domcontentloaded');page.locator('.stepbar button').last.wait_for();page.locator('.stepbar button').last.click();page.get_by_role('button',name='Kiểm tra nhanh',exact=True).click()
                        qs=page.locator('.miniq');assert qs.count()==3;finish=page.get_by_role('button',name='Hoàn thành bài',exact=True);assert finish.is_disabled()
                        picks=[]
                        for i,q in enumerate(lesson['check']):
                            index=q['answer'] if correct else (q['answer']+1)%len(q['options']);block=qs.nth(i);buttons=block.locator('button.quiz-opt')
                            assert buttons.count()==len(q['options']) and q['q'] in block.inner_text()
                            assert buttons.nth(index).inner_text()==q['options'][index];buttons.nth(index).click()
                            assert block.locator('.quiz-opt--ok').inner_text()==q['options'][q['answer']]
                            assert block.locator('.quiz-opt--bad').count()==(0 if correct else 1)
                            assert q['why'] in block.inner_text();picks.append(index)
                        assert finish.is_enabled();score=3 if correct else 0;assert page.locator('.stepcard__top .tagchip').inner_text()==f'{score}/3'
                        assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                        folder=out/mode;folder.mkdir(exist_ok=True);page.locator('.stepcard').screenshot(path=str(folder/(lesson['slug']+('-correct' if correct else '-wrong')+'.png')))
                        start=len(calls);finish.click();page.get_by_role('button',name='Đã lưu ✓',exact=True).wait_for()
                        writes=[c for c in calls[start:] if c['method']=='PUT' and c['body'].get('done')]
                        assert len(writes)==1 and writes[0]['body']['quiz_score']==(100 if correct else 0)
                        results.append({'lesson':lesson['slug'],'mode':mode,'picked':picks,'score':score,'out_of':3,'saved_fixture_score':writes[0]['body']['quiz_score'],'real_writes':0})
                        context.close()
                print(mode+': '+str(len(selected)*2)+' quiz runs passed',flush=True)
            assert not errors and len(results)==len(selected)*4
        finally:browser.close()
    result={'passed':True,'source_sha256':{l['slug']:hashlib.sha256((R/'learn'/(l['slug']+'.yaml')).read_bytes()).hexdigest() for l in selected},'quiz_runs':results,'answer_selections':len(results)*3,'page_errors':errors,'api_calls':calls,'scope':'Actual React choice feedback,finish gate and computed score;all writes fulfilled in browser fixture,not sent toD1','seeded':False,'deployed':False,'limits':['No grammar or proficiency scoring of learner free text;linguistic review and reference tasks are separate.']}
    (E/args.report).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'passed':True,'quiz_runs':len(results),'answer_selections':len(results)*3,'real_writes':0}))
if __name__=='__main__':main()
