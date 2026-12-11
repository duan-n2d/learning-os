"""Render code and prose-only articles; earlier renderer versions stay frozen."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import yaml
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('phase')
    parser.add_argument('slugs',nargs='+')
    args = parser.parse_args()
    assert re.fullmatch(r'[a-z0-9-]+',args.phase)
    out = ROOT/'practice/runtime-evidence'/args.phase
    assert (out/'before.json').is_file() and not (out/'render.json').exists()
    rows, errors, requests = [], [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for slug in args.slugs:
                assert re.fullmatch(r'[a-z0-9-]+',slug)
                text = (ROOT/f'library/{slug}.md').read_text(encoding='utf-8')
                _,meta,body = text.split('---',2)
                meta = yaml.safe_load(meta)
                article = dict(meta,body=body.strip(),id='ai-eng/'+slug,track_id='ai-eng',track_name='AI Engineering',source='seed',read=False,concepts=[],prev=None,next=None)
                blocks = re.findall(r'^```[^\n]*\n(.*?)^```',body,re.M|re.S)
                python_blocks = re.findall(r'^```python\n(.*?)^```',body,re.M|re.S)
                headings = re.findall(r'^## (.+)$',body,re.M)
                assert len(headings) == len(set(headings)), 'Duplicate section heading'
                for width,height in [(390,844),(844,390),(1440,1000)]:
                    for theme in ['light','dark']:
                        context = browser.new_context(viewport=dict(width=width,height=height),color_scheme=theme,reduced_motion='reduce')
                        context.add_init_script("localStorage.setItem('token','library-fixture-only')")

                        def api(route):
                            req = route.request
                            path = req.url.split('/api',1)[1].split('?',1)[0]
                            assert req.method == 'GET'
                            requests.append(path)
                            if path == '/library/ai-eng/'+slug:
                                payload = article
                            elif path == '/settings':
                                payload = dict(theme=theme)
                            else:
                                assert path in ['/tracks','/decks'], path
                                payload = []
                            route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))

                        context.route('**/api/**',api)
                        page = context.new_page()
                        page.on('pageerror',lambda error:errors.append(str(error)))
                        page.goto('http://127.0.0.1:4182/library/ai-eng/'+slug,wait_until='domcontentloaded')
                        page.locator('article.article').wait_for()
                        if blocks:
                            page.locator('article.article pre code').first.wait_for()
                        page.evaluate('()=>document.fonts.ready')
                        assert [x.rstrip() for x in page.locator('article.article pre code').all_text_contents()] == [x.rstrip() for x in blocks]
                        assert page.locator('article.article h2').all_text_contents() == headings
                        page.locator('article.article h2').last.scroll_into_view_if_needed()
                        assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                        scroll = page.locator('article.article pre').evaluate_all('''els=>els.map(el=>{
                            const max=el.scrollWidth-el.clientWidth;el.scrollLeft=max;
                            const reached=max<=1||el.scrollLeft>=max-1;el.scrollLeft=0;return {max,reached};
                        })''')
                        assert all(row['reached'] for row in scroll)
                        table_scroll = page.locator('article.article table').evaluate_all('''els=>els.map(el=>{
                            const max=el.scrollWidth-el.clientWidth;el.scrollLeft=max;
                            const reached=max<=1||el.scrollLeft>=max-1;el.scrollLeft=0;return {max,reached};
                        })''')
                        assert all(row['reached'] for row in table_scroll)
                        assert page.locator('article.article a[href^="https://"]').count() > 0
                        if width == 390 and theme == 'light':
                            page.evaluate('window.scrollTo(0,0)')
                            page.screenshot(path=str(out/(slug+'-mobile.png')),full_page=True)
                        rows.append(dict(slug=slug,width=width,height=height,theme=theme,python_blocks=len(python_blocks),code_blocks=len(blocks),headings=len(headings),code_horizontal_scroll=scroll,table_horizontal_scroll=table_scroll))
                        context.close()
        finally:
            browser.close()
    assert len(rows) == 6*len(args.slugs) and not errors
    result = dict(passed=True,cases=rows,page_errors=errors,all_api_requests_intercepted=True,
                  intercepted_api_gets=len(requests),real_database_writes=0,real_ai_requests=0,
                  source_sha256={f'library/{slug}.md':sha(ROOT/f'library/{slug}.md') for slug in args.slugs},
                  helper_sha256=sha(Path(__file__)),
                  ui_sha256={p:sha(ROOT.parents[2]/p) for p in ['src/screens/Library.tsx','src/lib/markdown.ts']},
                  screenshots_sha256={p.name:sha(p) for p in out.glob('*-mobile.png')},
                  limits='Library text/code only, desktop viewport emulation; no real mobile keyboard, AT or all-control hit-test.')
    (out/'render.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,presentations=len(rows),page_errors=0)))


if __name__ == '__main__':
    main()
