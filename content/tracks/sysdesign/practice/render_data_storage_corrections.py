"""Render every step of the current corrected System Design lesson batch with read-only API fixtures."""
from pathlib import Path
import hashlib, json, yaml
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[4];TRACK=ROOT/'content/tracks/sysdesign'
SLUGS=['sql-nosql','indexes','storage-engines','replication','sharding','consistent-hashing','cap-consistency','transactions-isolation','redundancy-failover','queues','pubsub-events','batch-stream','apis','authentication-authorization','rate-limiting','timeouts-retries','observability','cicd-deployments','design-url-shortener','design-news-feed','design-chat','design-data-pipeline']
LESSONS={slug:yaml.safe_load((TRACK/'learn'/f'{slug}.yaml').read_text(encoding='utf-8')) for slug in SLUGS}
ALL=[yaml.safe_load(p.read_text(encoding='utf-8')) for p in sorted((TRACK/'learn').glob('*.yaml'))]
OUTPUT=TRACK/'practice/runtime-evidence/2026-12-07-full-current-source-browser';OUTPUT.mkdir(parents=True,exist_ok=True)
results=[];page_errors=[];puts=0

def summary(lesson):
    return dict(id='sysdesign/'+lesson['id'],track_id='sysdesign',track_name='System Design',slug=lesson['id'],
                chapter=lesson['chapter'],position=lesson['order'],title=lesson['title'],level=lesson['level'],minutes=lesson['minutes'],
                summary=lesson['summary'],steps=len(lesson['steps']),step=0,done=False,started=False)

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
    try:
        for width in [390,1440]:
            for theme in ['light','dark']:
                context=browser.new_context(viewport=dict(width=width,height=950),color_scheme=theme,reduced_motion='reduce')
                context.add_init_script("localStorage.setItem('token','sysdesign-render-fixture-only')")
                def api(route):
                    nonlocal_placeholder=None
                    req=route.request;url=req.url.split('/api',1)[1].split('?',1)[0]
                    if url=='/settings': data=dict(theme=theme,session_minutes=25)
                    elif url=='/storage/usage': data=dict(status='unconfigured',level='unknown',stale=False,reads=None,writes=None)
                    elif url=='/learn': data=[summary(x) for x in ALL]
                    elif url.startswith('/learn/sysdesign/') and req.method=='GET':
                        slug=url.rsplit('/',1)[1];source=LESSONS.get(slug)
                        if source is None: route.fulfill(status=404,content_type='application/json',body='{"error":"missing fixture"}');return
                        data={**summary(source),'learn':source.get('learn',[]),'diagram':source.get('diagram'),
                              'stepList':[dict(title=s['title'],tag=s.get('tag'),body=s['body'],key=s.get('key'),note=s.get('note'),
                                              show=s.get('show'),flow=s.get('flow',[]),focus=s.get('focus',[])) for s in source['steps']],
                              'check':source.get('check',[]),'checked':[],'quiz_score':None,'prev':None,'next':None}
                    elif url.startswith('/learn/sysdesign/') and req.method=='PUT':
                        route.fulfill(status=200,content_type='application/json',body='{"ok":true}');return
                    elif url.startswith('/learning/content'): data=dict(concepts=[],resources=[])
                    else: data=[]
                    route.fulfill(status=200,content_type='application/json',body=json.dumps(data,ensure_ascii=False))
                context.route('**/api/**',api)
                page=context.new_page();page.on('pageerror',lambda e:page_errors.append(str(e)))
                for slug,lesson in LESSONS.items():
                    page.goto(f'http://127.0.0.1:4182/learn/sysdesign/{slug}',wait_until='networkidle')
                    for idx,step in enumerate(lesson['steps']):
                        expect(page.get_by_text(f'Bước {idx+1}/{len(lesson["steps"])}',exact=True)).to_be_visible()
                        svg=page.locator('.stage svg')
                        expect(svg).to_be_visible()
                        bounds=svg.evaluate('(e)=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,viewBox:e.getAttribute("viewBox")}}')
                        assert bounds['w']>0 and bounds['h']>0 and bounds['viewBox']
                        overflow=page.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
                        assert not overflow,(slug,idx,width,theme)
                        results.append(dict(lesson=slug,step=idx+1,viewport='mobile' if width<600 else 'desktop',theme=theme,
                                            svg_viewbox=bounds['viewBox'],horizontal_overflow=overflow))
                        if width==390 and theme=='light' and idx in [0,len(lesson['steps'])-1]:
                            page.screenshot(path=str(OUTPUT/f'{slug}-{idx+1}-mobile-light.png'),full_page=True)
                        if idx+1<len(lesson['steps']):
                            next_title=lesson['steps'][idx+1]['title']
                            next_button=page.get_by_role('button',name=f'Tiếp: {next_title}',exact=True)
                            next_button.scroll_into_view_if_needed()
                            next_button.click(timeout=5000)
                            expect(page.get_by_text(f'Bước {idx+2}/{len(lesson["steps"])}',exact=True)).to_be_visible()
                    expect(page.get_by_text('Kiểm tra nhanh',exact=True)).to_be_visible()
                context.close()
    finally:browser.close()

sources=[TRACK/'learn'/f'{slug}.yaml' for slug in SLUGS]+[ROOT/'src/screens/Learn.tsx',ROOT/'src/styles/screens.css']
report=dict(passed=not page_errors and len(results)==sum(len(x['steps']) for x in LESSONS.values())*4,
            lessons=len(SLUGS),steps=sum(len(x['steps']) for x in LESSONS.values()),states=len(results),
            source_sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
            navigation='mouse next-button click; reduced-motion emulation to avoid transition instability',
            geometry_policy='actual React/SVG rendered each step; nonzero SVG viewBox; no horizontal page overflow',
            page_errors=page_errors,api='fixture only',production_writes=0)
(OUTPUT/'render-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert report['passed'],report
print(json.dumps({k:v for k,v in report.items() if k not in ['source_sha256']}))
