"""Render the six foundation path lessons in the actual React route;GET fixtures only."""
from pathlib import Path
import argparse,hashlib,json,yaml
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--chapters',default='sound');parser.add_argument('--out',default='b1-path-render');parser.add_argument('--report',default='b1-path-render-check.json');args=parser.parse_args()
    source=R/'path.yaml';raw=yaml.safe_load(source.read_text(encoding='utf-8'));track=yaml.safe_load((R/'track.yaml').read_text(encoding='utf-8'));chapters=[]
    selected=[l for c in raw['chapters'] if c['id'] in args.chapters.split(',') for l in c['lessons']];total=sum(len(c['lessons']) for c in raw['chapters'])
    for ci,ch in enumerate(raw['chapters']):
        lessons=[dict(**{k:v for k,v in l.items() if k not in ['id','deck','domain']},id='de--'+l['id'],chapter_id='de--'+ch['id'],track_id='de',position=i+1,learn_id=None,deck_id=l.get('deck'),domain=l.get('domain'),status='todo',mastered_at=None,notes=0) for i,l in enumerate(ch['lessons'])]
        chapters.append(dict(id='de--'+ch['id'],position=ci+1,title=ch['title'],lessons=lessons))
    path=dict(track=track,chapters=chapters,current_lesson_id=None);decks=[]
    for p in (R/'decks').glob('*.yaml'):
        d=yaml.safe_load(p.read_text(encoding='utf-8'));decks.append(dict(id=d['id'],name=d['name'],description=d['description'],cards=len(d['cards']),new_cards=len(d['cards']),due=0))
    detail=dict(track=track,decks=decks,domains=[],exams=[],concepts=[]);settings={};calls=[];errors=[];rows=[];out=E/args.out;out.mkdir(exist_ok=True)
    def route(route):
        req=route.request;assert req.method=='GET','Unexpected mutation '+req.method
        target=req.url.split('/api',1)[1].split('?',1)[0];calls.append(target)
        payload=path if target=='/tracks/de/path' else detail if target=='/tracks/de' else settings if target=='/settings' else []
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for mode,width,height,theme in [('desktop',1440,1000,'light'),('mobile',390,844,'light'),('dark',1440,1000,'dark')]:
                settings.update(theme=theme,session_minutes=25)
                context=browser.new_context(viewport=dict(width=width,height=height),reduced_motion='reduce',color_scheme=theme);context.add_init_script("localStorage.setItem('token','render-test-only')");context.route('**/api/**',route)
                page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:4182/tracks/de',wait_until='domcontentloaded')
                page.locator('.toc-chapter').first.wait_for();assert page.locator('.toc-lesson').count()==total
                assert page.locator('.toc-chapter__title').all_text_contents()==[c['title'] for c in raw['chapters']]
                for lesson in selected:
                    button=page.locator('.toc-line').filter(has_text=lesson['title']);assert button.count()==1;button.click();body=button.locator('..').locator('.toc-detail');body.wait_for()
                    overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                    if overflow:
                        page.screenshot(path=str(out/(mode+'-overflow.png')),full_page=True)
                        bad=page.evaluate('()=>[...document.querySelectorAll("body *")].filter(e=>e.scrollWidth>e.clientWidth+2).map(e=>({tag:e.tagName,cls:e.className,text:e.textContent.slice(0,160),right:e.getBoundingClientRect().right,scroll:e.scrollWidth,client:e.clientWidth})).slice(-12)')
                        raise AssertionError(json.dumps(dict(mode=mode,lesson=lesson['id'],elements=bad),ensure_ascii=False))
                    if lesson['id']=='numbers-time':assert body.locator('a[href="/library/de/numbers-time-and-schedules"]').count()==1
                    if lesson['id'].endswith('-checkpoint'):
                        text=body.inner_text();assert '8/10' in text
                        if lesson['id']!='cases-checkpoint':
                            expected_minutes=15 if lesson['id'] in ['a2-grammar-checkpoint','skills-checkpoint'] else 12
                            assert 'Mini-project' in text and str(expected_minutes)+' phút' in text
                        assert body.locator('a[href="/review?deck='+lesson['deck']+'"]').count()==1
                        lists=body.locator('ol');assert lists.count()==(1 if lesson['id']=='sound-checkpoint' else 2)
                        assert all(item.locator('li').count()==10 for item in lists.all())
                    screenshot=out/(mode+'-'+lesson['id']+'.png');body.screenshot(path=str(screenshot))
                    rows.append(dict(lesson=lesson['id'],mode=mode,no_horizontal_overflow=True,screenshot=str(screenshot.relative_to(E))))
                context.close();print(mode+':'+str(len(selected))+' selected lessons rendered',flush=True)
        finally:browser.close()
    assert not errors and len(rows)==len(selected)*3
    result=dict(passed=True,path_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),rows=rows,page_errors=errors,api_calls=calls,real_writes=0,seeded=False,deployed=False,scope='Actual path React/Markdown/CSS;current YAML supplied as GET fixtures;no backend persistence,automatic grading or random bank scope tested')
    (E/args.report).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Passed'+str(len(rows))+' path presentations;no writes.')
if __name__=='__main__':main()
