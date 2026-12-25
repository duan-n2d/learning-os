"""Verify the wide FPR table can expose its rightmost column on mobile."""
from pathlib import Path
import hashlib
import json
import yaml
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'practice/runtime-evidence/b4-safety-prerequisite-review'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not (OUT/'table-render.json').exists()
    path = ROOT/'library/pii-rights-bias.md'
    _,meta,body = path.read_text(encoding='utf-8').split('---',2)
    article = dict(yaml.safe_load(meta),body=body.strip(),id='ai-eng/pii-rights-bias',
                   track_id='ai-eng',track_name='AI Engineering',source='seed',read=False,concepts=[],prev=None,next=None)
    cases,errors = [],[]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for theme in ['light','dark']:
                context = browser.new_context(viewport=dict(width=390,height=844),color_scheme=theme,reduced_motion='reduce')
                context.add_init_script("localStorage.setItem('token','table-fixture-only')")

                def api(route):
                    req = route.request
                    p = req.url.split('/api',1)[1].split('?',1)[0]
                    assert req.method == 'GET'
                    if p == '/library/ai-eng/pii-rights-bias':payload = article
                    elif p == '/settings':payload = dict(theme=theme)
                    else:
                        assert p in ['/tracks','/decks']
                        payload = []
                    route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))

                context.route('**/api/**',api)
                page = context.new_page()
                page.on('pageerror',lambda error:errors.append(str(error)))
                page.goto('http://127.0.0.1:4182/library/ai-eng/pii-rights-bias',wait_until='domcontentloaded')
                table = page.locator('article.article table')
                table.wait_for()
                page.evaluate('()=>document.fonts.ready')
                table.evaluate('(el)=>el.scrollIntoView({block:"center"})')
                assert table.locator('th').count() == 8
                assert table.locator('th').last.inner_text() == 'FPR'
                result = table.evaluate('''el=>{
                    const max=el.scrollWidth-el.clientWidth;el.scrollLeft=max;
                    const h=el.querySelector('th:last-child').getBoundingClientRect();
                    return {max,actual:el.scrollLeft,last_header_left:h.left,last_header_right:h.right,width:innerWidth};
                }''')
                assert result['max'] > 0 and result['actual'] >= result['max']-1
                assert result['last_header_left'] >= 0 and result['last_header_right'] <= 391
                assert table.locator('tbody tr').nth(0).locator('td').last.inner_text() == '2/20=10%'
                assert table.locator('tbody tr').nth(1).locator('td').last.inner_text() == '8/40=20%'
                page.screenshot(path=str(OUT/f'fpr-mobile-right-{theme}.png'))
                cases.append(dict(theme=theme,viewport=dict(width=390,height=844),measurements=result,passed=True))
                context.close()
        finally:
            browser.close()
    assert not errors and len(cases) == 2
    result = dict(passed=True,cases=cases,page_errors=errors,source_sha256=sha(path),
                  helper_sha256=sha(Path(__file__)),real_database_writes=0,
                  screenshots_sha256={p.name:sha(p) for p in OUT.glob('fpr-mobile-right-*.png')},
                  ui_sha256={p:sha(ROOT.parents[2]/p) for p in ['src/styles/base.css','src/styles/screens.css']})
    (OUT/'table-render.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,rightmost_fpr_column_cases=2)))


if __name__ == '__main__':
    main()
