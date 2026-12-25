"""Render the two current articles in the actual Library screen using API fixtures."""
from pathlib import Path
import hashlib
import json
import re
import yaml
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/b1-prerequisite-review'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    target = OUT / 'render.json'
    assert not target.exists(), 'Preserve previous render receipt'
    cases, errors, calls = [], [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        try:
            for slug in ['python-data-contracts', 'http-api-failures']:
                text = (ROOT / f'library/{slug}.md').read_text(encoding='utf-8')
                _, front, body = text.split('---', 2)
                meta = yaml.safe_load(front)
                article = dict(meta, body=body.strip(), id='ai-eng/' + slug,
                               track_id='ai-eng', track_name='AI Engineering', source='seed',
                               read=False, concepts=[], prev=None, next=None)
                blocks = re.findall(r'^```python\n(.*?)^```', body, re.M | re.S)
                for width, height in [(390,844),(844,390),(1440,1000)]:
                    for theme in ['light','dark']:
                        context = browser.new_context(viewport=dict(width=width,height=height), color_scheme=theme, reduced_motion='reduce')
                        context.add_init_script("localStorage.setItem('token','article-fixture-only')")

                        def api(route):
                            req = route.request
                            path = req.url.split('/api',1)[1].split('?',1)[0]
                            assert req.method == 'GET', (req.method,path)
                            calls.append(path)
                            if path == '/library/ai-eng/' + slug:
                                payload = article
                            elif path == '/settings':
                                payload = dict(theme=theme)
                            else:
                                assert path in ['/tracks','/decks']
                                payload = []
                            route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))

                        context.route('**/api/**',api)
                        page = context.new_page()
                        page.on('pageerror',lambda error: errors.append(str(error)))
                        page.goto('http://127.0.0.1:4182/library/ai-eng/'+slug,wait_until='domcontentloaded')
                        page.locator('article.article pre code').first.wait_for()
                        page.evaluate('()=>document.fonts.ready')
                        rendered = page.locator('article.article pre code').all_text_contents()
                        assert [b.rstrip() for b in rendered] == [b.rstrip() for b in blocks]
                        expected = re.findall(r'^## (.+)$',body,re.M)
                        assert page.locator('article.article h2').all_text_contents() == expected
                        page.locator('article.article h2').last.scroll_into_view_if_needed()
                        assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                        assert page.locator('article.article a[href^="https://"]').count() >= (1 if slug.startswith('python') else 2)
                        image_name = None
                        if width == 390 and theme == 'light':
                            page.evaluate('window.scrollTo(0,0)')
                            image_name = slug+'-mobile.png'
                            page.screenshot(path=str(OUT/image_name),full_page=True)
                        cases.append(dict(slug=slug,width=width,height=height,theme=theme,python_blocks=len(rendered),headings=len(expected),screenshot=image_name))
                        context.close()
        finally:
            browser.close()
    assert len(cases) == 12 and not errors
    result = dict(passed=True,cases=cases,page_errors=errors,all_api_requests_intercepted=True,
                  intercepted_api_gets=len(calls),real_database_writes=0,real_ai_requests=0,
                  source_sha256={f'library/{n}.md':sha(ROOT/f'library/{n}.md') for n in ['python-data-contracts','http-api-failures']},
                  helper_sha256=sha(Path(__file__)),
                  ui_sha256={p:sha(ROOT.parents[2]/p) for p in ['src/screens/Library.tsx','src/lib/markdown.ts']},
                  screenshots_sha256={p.name:sha(p) for p in OUT.glob('*-mobile.png')},
                  limits='Two revised articles only; desktop Chromium viewport emulation, no physical-device or assistive-technology assessment.')
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,article_presentations=12,page_errors=0)))


if __name__ == '__main__':
    main()
