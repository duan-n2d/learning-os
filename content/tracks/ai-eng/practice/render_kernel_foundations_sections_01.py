"""Supplement article captures with three normal-height module-start viewports."""
from pathlib import Path
import hashlib
import json
import yaml
from playwright.sync_api import sync_playwright
from check_kernel_foundations_prerequisites_01 import SECTIONS
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/kernel-foundations-prerequisite-review-01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (OUT/'section-render.json').exists()
rows=[];requests=[];errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
    try:
        for slug in dict.fromkeys(s for s,h in SECTIONS):
            raw=(ROOT/f'library/{slug}.md').read_text(encoding='utf-8');_,metadata,body=raw.split('---',2)
            article=dict(yaml.safe_load(metadata),id='ai-eng/'+slug,track_id='ai-eng',track_name='AI Engineering',body=body.strip(),source='seed',read=False,concepts=[],prev=None,next=None)
            context=browser.new_context(viewport=dict(width=390,height=844),color_scheme='light',reduced_motion='reduce')
            context.add_init_script("localStorage.setItem('token','library-fixture-only')")
            def api(route):
                req=route.request;path=req.url.split('/api',1)[1].split('?',1)[0];assert req.method=='GET';requests.append(path)
                if path=='/library/ai-eng/'+slug:payload=article
                elif path=='/settings':payload=dict(theme='light')
                else:assert path in ['/tracks','/decks'];payload=[]
                route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
            context.route('**/api/**',api);page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto('http://127.0.0.1:4182/library/ai-eng/'+slug,wait_until='domcontentloaded');page.locator('article.article').wait_for()
            page.evaluate('()=>document.fonts.ready')
            assert page.locator('article.article').count()==1
            for index,(s,heading) in enumerate(SECTIONS,1):
                if s!=slug:continue
                target=page.locator('article.article h2').filter(has_text=heading);assert target.count()==1
                target.evaluate("el=>el.scrollIntoView({block:'start',behavior:'instant'})")
                assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                filename='section-'+str(index)+'-viewport.png';page.screenshot(path=str(OUT/filename),full_page=False)
                rows.append(dict(slug=slug,heading=heading,screenshot=filename,sha256=sha(OUT/filename),viewport=[390,844],article_DOM_instances=1,heading_DOM_instances=1))
            context.close()
    finally:browser.close()
assert len(rows)==3 and not errors
result=dict(passed=True,cases=rows,page_errors=errors,api_GETs_only=True,real_database_writes=0,real_ai_requests=0,
            source_sha256={f'library/{s}.md':sha(ROOT/f'library/{s}.md') for s,h in SECTIONS},helper_sha256=sha(Path(__file__)),
            ui_sha256={p:sha(ROOT.parents[2]/p) for p in ['src/screens/Library.tsx','src/lib/markdown.ts']},
            limitation='Viewport captures of section starts only; not an all-line visual or hit-target audit.')
(OUT/'section-render.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(passed=True,section_viewport_captures=len(rows))))
