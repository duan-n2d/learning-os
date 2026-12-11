"""Render both new Focus guides and two article-section viewports, using fixtures."""
from pathlib import Path
import hashlib,json,time,yaml
from playwright.sync_api import sync_playwright

R=Path(__file__).resolve().parents[1];O=R/'practice/runtime-evidence/kernel-sql-boundaries-review-01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return ' '.join(s.split())
def main():
    assert not (O/'path-render.json').exists()
    path=yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'));ids=['sql-plan-range','sql-tenant-aggregate']
    selected=[l for c in path['chapters'] for l in c['lessons'] if l['id'] in ids];assert len(selected)==2
    raw=(R/'library/sql-plans-and-tenant-boundaries.md').read_text(encoding='utf-8');_,meta,body=raw.split('---',2)
    article=dict(yaml.safe_load(meta),body=body.strip(),id='ai-eng/sql-plans-and-tenant-boundaries',track_id='ai-eng',track_name='AI Engineering',source='seed',read=False,concepts=[],prev=None,next=None)
    errors=[];requests=[];rows=[];sections=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for lesson in selected:
                now=int(time.time()*1000)
                item=dict(id='ai-eng--'+lesson['id'],chapter_id='ai-eng--sql-apps',track_id='ai-eng',position=0,title=lesson['title'],minutes=25,guide=lesson['guide'],resources=lesson['resources'],deck_id=lesson.get('deck'),domain=lesson.get('domain'),status='new',mastered_at=None,notes=0,learn_id=None)
                session=dict(id='evidence-guide',track_id='ai-eng',lesson_id=item['id'],planned_min=25,extra_min=0,started_at=now,ended_at=None,ended_early=False,server_now=now,lesson=item,track_name='AI Engineering',chapter_title='Text-to-SQL',note=None)
                for width,height,theme in [(1440,1000,'light'),(390,844,'light'),(1440,1000,'dark')]:
                    context=browser.new_context(viewport=dict(width=width,height=height),color_scheme=theme,reduced_motion='reduce');context.add_init_script("localStorage.setItem('token','guide-fixture-only')")
                    def api(route):
                        req=route.request;p=req.url.split('/api',1)[1].split('?',1)[0];assert req.method=='GET';requests.append(p)
                        if p=='/focus/evidence-guide':payload=session
                        elif p=='/settings':payload=dict(theme=theme)
                        else:assert p in ['/tracks','/decks'];payload=[]
                        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
                    context.route('**/api/**',api);page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                    page.goto('http://127.0.0.1:4182/focus/evidence-guide',wait_until='domcontentloaded');page.get_by_role('heading',name=lesson['title'],exact=True).wait_for();page.evaluate('()=>document.fonts.ready')
                    assert norm(lesson['guide']) in norm(page.locator('body').inner_text())
                    assert page.locator('a[href="/library/ai-eng/sql-plans-and-tenant-boundaries"]').count()==1
                    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                    name=lesson['id']+'-'+str(width)+'-'+theme+'.png';page.screenshot(path=str(O/name),full_page=True)
                    rows.append(dict(id=lesson['id'],width=width,height=height,theme=theme,screenshot=name,sha256=sha(O/name),guide_and_resource_matched=True));context.close()
            context=browser.new_context(viewport=dict(width=390,height=844),reduced_motion='reduce');context.add_init_script("localStorage.setItem('token','section-fixture-only')")
            def article_api(route):
                req=route.request;p=req.url.split('/api',1)[1].split('?',1)[0];assert req.method=='GET';requests.append(p)
                if p=='/library/ai-eng/sql-plans-and-tenant-boundaries':payload=article
                elif p=='/settings':payload=dict(theme='light')
                else:assert p in ['/tracks','/decks'];payload=[]
                route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
            context.route('**/api/**',article_api);page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto('http://127.0.0.1:4182/library/ai-eng/sql-plans-and-tenant-boundaries',wait_until='domcontentloaded');page.locator('article.article').wait_for();page.evaluate('()=>document.fonts.ready')
            headings=[s[3:] for s in body.splitlines() if s.startswith('## ')][:2]
            for i,heading in enumerate(headings,1):
                target=page.get_by_role('heading',name=heading,exact=True);assert target.count()==1;target.evaluate("el=>el.scrollIntoView({block:'start',behavior:'instant'})")
                name='section-'+str(i)+'-mobile.png';page.screenshot(path=str(O/name));sections.append(dict(heading=heading,screenshot=name,sha256=sha(O/name)))
            context.close()
        finally:browser.close()
    assert len(rows)==6 and len(sections)==2 and not errors
    result=dict(passed=True,cases=rows,sections=sections,page_errors=errors,GETs_only=True,requests=requests,path_sha256=sha(R/'path.yaml'),article_sha256=sha(R/'library/sql-plans-and-tenant-boundaries.md'),helper_sha256=sha(Path(__file__)),UI_sha256={n:sha(R.parents[2]/n) for n in ['src/screens/Focus.tsx','src/screens/Library.tsx','src/lib/markdown.ts','src/components/bits.tsx','src/components/Page.tsx','src/styles/screens.css','src/styles/tokens.css','src/styles/base.css']},real_database_writes=0,real_AI_calls=0,limits='Fixture rendering; no timer persistence/note write/Worker HTTP/D1 or complete accessibility/hit-target audit.')
    (O/'path-render.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(passed=True,Focus_presentations=6,section_viewports=2,real_database_writes=0)))
if __name__=='__main__':main()
