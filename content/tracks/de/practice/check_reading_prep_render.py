"""Render the amended prerequisite in the real library UI and keep phase evidence."""
from pathlib import Path
import json,importlib.util
from playwright.sync_api import sync_playwright
from reading_prep_state import R,E,SLUG,verified_article

def main():
    before,after,sha=verified_article()
    helper=Path(__file__).resolve().parent/'check_library_render.py'
    spec=importlib.util.spec_from_file_location('de_library_adapter',helper);adapter=importlib.util.module_from_spec(spec);spec.loader.exec_module(adapter)
    data=adapter.article(R/'library'/(SLUG+'.md'));out=E/'b5-reading-prep-render';out.mkdir(exist_ok=True)
    rows=[];errors=[];calls=[];theme={'value':'light'}
    def api(route):
        req=route.request;assert req.method=='GET';path=req.url.split('/api',1)[1].split('?',1)[0];calls.append(path)
        payload={'theme':theme['value']} if path=='/settings' else [data] if path=='/library' else data if path=='/library/de/'+SLUG else []
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for mode,w,h,t in [('desktop',1440,1000,'light'),('mobile',390,844,'light'),('dark',1440,1000,'dark')]:
                theme['value']=t;c=browser.new_context(viewport={'width':w,'height':h},color_scheme=t);c.add_init_script("localStorage.setItem('token','render-test-only')");c.route('**/api/**',api)
                page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto('http://127.0.0.1:4182/library/de/'+SLUG,wait_until='domcontentloaded');page.locator('article.article h1').wait_for(state='attached')
                text=page.locator('article.article').inner_text()
                for fragment in ['Chuẩn bị trước bộ đọc G–N','Eine E-Mail kommt','die thay','bestätigt','Một mốc bắt đầu không tự cung cấp','Lời giải có căn cứ']:
                    assert fragment in text,fragment
                overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth+2');assert not overflow
                folder=out/mode;folder.mkdir(exist_ok=True);shot=folder/(SLUG+'.png');page.screenshot(path=str(shot),full_page=True)
                page.get_by_role('heading',name='Chuẩn bị trước bộ đọc G–N: nhận diện phần bổ nghĩa',exact=True).scroll_into_view_if_needed()
                page.screenshot(path=str(folder/'preparation.png'),full_page=False)
                rows.append(dict(slug=SLUG,mode=mode,page_overflow=False,prep_text_present=True,screenshot=str(shot.relative_to(E))));c.close()
        finally:browser.close()
    assert not errors and len(rows)==3
    result=dict(passed=True,source_sha256={SLUG:sha},rows=rows,page_errors=errors,api_calls=calls,real_writes=0,scope='Actual React/Markdown/CSS;new prerequisite and preserved original article;GET fixtures only',seeded=False,deployed=False)
    (out/'article-render-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Prepared article rendered in3 modes;original source and additive ledger verified.')
if __name__=='__main__':main()
