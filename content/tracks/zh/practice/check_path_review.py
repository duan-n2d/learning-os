"""Check preserved path structure, current resource targets and real Focus rendering."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import hashlib,json,re,time,yaml
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    record=json.loads((E/'path-full-review.json').read_text(encoding='utf-8'))
    p=R/'path.yaml';doc=yaml.safe_load(p.read_text(encoding='utf-8'))
    assert doc==record['after'] and hashlib.sha256(p.read_bytes()).hexdigest()==record['after_sha256']
    old=record['before'];lessons=[]
    assert len(old['chapters'])==len(doc['chapters'])==9
    for a,b in zip(old['chapters'],doc['chapters']):
        assert {k:v for k,v in a.items() if k!='lessons'}=={k:v for k,v in b.items() if k!='lessons'}
        assert len(a['lessons'])==len(b['lessons'])
        for x,y in zip(a['lessons'],b['lessons']):
            assert {k:v for k,v in x.items() if k not in ['guide','title','resources']}=={k:v for k,v in y.items() if k not in ['guide','title','resources']}
            if x['id']!='chars-radicals-deck':assert x['title']==y['title']
            assert x['guide']!=y['guide']
            assert all(k in y['guide'] for k in ['**Chuẩn bị:**','**Trong phiên:**','**Mẫu tham chiếu:**','**Đầu ra và tự kiểm:**','**Nếu kẹt:**'])
            assert re.search('[\u4e00-\u9fff]',y['guide'])
            for resource in x.get('resources',[]):assert resource in y.get('resources',[])
            lessons.append((b,y))
    assert len(lessons)==33 and len({l['guide'] for _,l in lessons})==33
    decks={yaml.safe_load(p.read_text(encoding='utf-8'))['id']:yaml.safe_load(p.read_text(encoding='utf-8')) for p in (R/'decks').glob('*.yaml')}
    assert len(decks['zh-radicals']['cards'])==36
    resources={r['url'] for _,l in lessons for r in l.get('resources',[])}
    internal=[]
    for url in sorted(u for u in resources if u.startswith('/')):
        assert url.startswith('/library/zh/')
        article=R/'library'/(url.rsplit('/',1)[-1]+'.md');assert article.exists(),url;internal.append(url)
    # HTTP success is availability only, never proof that the teaching content was read.
    def probe(url):
        try:
            with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0 learning-os resource audit'}),timeout=12) as res:
                body=res.read(2_000_000)
                return {'url':url,'status':res.status,'final_url':res.url,'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest(),'availability_only':True}
        except Exception as ex:return {'url':url,'error':str(ex),'availability_only':True}
    with ThreadPoolExecutor(max_workers=6) as pool:external=list(pool.map(probe,sorted(u for u in resources if not u.startswith('/'))))
    (E/'path-resource-http.json').write_text(json.dumps({'checked_date':'2026-12-03','rows':external,'limits':'GET reachability only; blocked/timeouts do not prove a broken page or validate grammar.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'lessons':33,'internal_resources':len(internal),'external_success':sum(r.get('status')==200 for r in external),'external_unconfirmed':sum(r.get('status')!=200 for r in external)}),flush=True)
    out=E/'path-render';out.mkdir(exist_ok=True);rows=[];errors=[];calls=[];fixture={};theme={'value':'light'}
    def route_api(route):
        req=route.request;path=req.url.split('/api',1)[1].split('?',1)[0];calls.append({'method':req.method,'path':path})
        if path=='/settings':payload={'theme':theme['value']}
        elif path.startswith('/focus/'):payload=fixture['session']
        else:payload=[]
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for mode,w,h,color in [('desktop',1440,1000,'light'),('mobile',390,844,'light'),('dark',1440,1000,'dark')]:
                theme['value']=color;context=browser.new_context(viewport={'width':w,'height':h},color_scheme=color,reduced_motion='reduce')
                context.add_init_script("localStorage.setItem('token','render-test-only')");context.route('**/api/**',route_api)
                page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                for chapter,l in lessons:
                    now=int(time.time()*1000);lesson={**l,'id':'zh/'+l['id'],'chapter_id':'zh/'+chapter['id'],'track_id':'zh','position':0,'learn_id':None,'deck_id':l.get('deck'),'status':'new','mastered_at':None,'notes':0,'resources':l.get('resources',[])}
                    fixture['session']={'id':'path-review','track_id':'zh','lesson_id':lesson['id'],'planned_min':25,'extra_min':0,'started_at':now,'ended_at':None,'ended_early':False,'server_now':now,'lesson':lesson,'track_name':'Tiếng Trung','chapter_title':chapter['title'],'note':None}
                    page.goto('http://127.0.0.1:4182/focus/path-review',wait_until='domcontentloaded')
                    page.get_by_text('Đầu ra và tự kiểm:',exact=True).wait_for()
                    page.evaluate('document.fonts.ready')
                    text=page.locator('.focus-body').inner_text()
                    # Both first and last paragraphs must survive actual Markdown rendering.
                    for marker in ['Chuẩn bị:','Mẫu tham chiếu:','Đầu ra và tự kiểm:','Nếu kẹt:']:assert marker in text
                    assert l['title'] in text and not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                    for r in l.get('resources',[]):assert page.locator('.focus-body a').filter(has_text=r['title']).count()>=1
                    rows.append({'id':l['id'],'mode':mode,'page_overflow':False,'rendered_chars':len(text),'resources':len(l.get('resources',[]))})
                    if l['id'] in ['short-writing','chars-radicals-deck','gram-ba','vocab-adjectives','exam-format-plan']:
                        folder=out/mode;folder.mkdir(exist_ok=True);page.screenshot(path=str(folder/(l['id']+'.png')),full_page=True)
                context.close();print('Focus '+mode+': 33 guides passed',flush=True)
            assert not errors and len(rows)==99 and all(c['method']=='GET' for c in calls)
        finally:browser.close()
    result={'passed':True,'reviewed_guides':33,'chapters_preserved':9,'focus_minutes_preserved':825,'path_sha256':record['after_sha256'],'internal_resources_resolved':len(internal),'external_success':sum(r.get('status')==200 for r in external),'external_unconfirmed':sum(r.get('status')!=200 for r in external),'browser_states':rows,'page_errors':errors,'api_calls':calls,'HSK_framework_pending':False,'path_level_mapping_pending':True,'pending_stem_changes_not_applied':4,'seeded':False,'deployed':False,'limits':['Manual linguistic review plus automated structure and render checks; not learner proficiency assessment.','The HSK 3.0 framework is selected, but the six-stage scope, level mapping, learning-hour targets, and mock allocation still need approval before applying the blueprint.','External HTTP checks confirm reachability only.']}
    (E/'path-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ['browser_states','api_calls']},ensure_ascii=False))
if __name__=='__main__':main()
