"""Check the two repaired code blocks on mobile,including exact displayed call/URI text."""
from pathlib import Path
import ast,hashlib,json
from playwright.sync_api import sync_playwright
from check_library_render import engine
from fix_presentation import OLD_CALL,NEW_CALL
from fix_xmla_wrapping import URI

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    articles={};hashes={};calls=[];rows=[];errors=[];out=E/'reflowed-article-mobile';out.mkdir(exist_ok=True)
    for slug in ['pyspark-essentials','xmla-external-tools']:
        path=R/'library'/(slug+'.md');a=engine.article(path)
        a.update(id='dp600/'+slug,track_id='dp600',track_name='Microsoft DP-600 Fabric Analytics Engineer')
        articles[a['id']]=a;hashes[slug]=hashlib.sha256(path.read_bytes()).hexdigest()
    def route(route):
        request=route.request;path=request.url.split('/api',1)[1].split('?',1)[0];calls.append(dict(method=request.method,path=path))
        assert request.method=='GET'
        if path=='/settings':payload={'theme':'light'}
        elif path=='/library':payload=list(articles.values())
        elif path.startswith('/library/'):payload=articles[path.removeprefix('/library/')]
        else:payload=[]
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            context=browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce')
            context.add_init_script("localStorage.setItem('token','render-test-only')");context.route('**/api/**',route)
            page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
            for slug,needle in [('pyspark-essentials','notebookutils.notebook.run'),('xmla-external-tools','powerbi://')]:
                page.goto('http://127.0.0.1:4182/library/dp600/'+slug,wait_until='domcontentloaded')
                block=page.locator('article.article pre').filter(has_text=needle);block.wait_for(state='visible')
                text=block.inner_text().strip()
                if slug=='pyspark-essentials':assert ast.dump(ast.parse(text))==ast.dump(ast.parse(OLD_CALL))==ast.dump(ast.parse(NEW_CALL))
                else:assert text==URI
                overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth+2');assert not overflow
                block.scroll_into_view_if_needed();page.evaluate('scrollBy(0,-70)');page.screenshot(path=str(out/(slug+'.png')))
                rows.append(dict(slug=slug,page_overflow=overflow,displayed_code_matches_source=True,screenshot='reflowed-article-mobile/'+slug+'.png'))
            context.close()
        finally:browser.close()
    assert not errors
    result=dict(passed=True,source_sha256=hashes,rows=rows,page_errors=errors,api_calls=calls,real_database_writes=0,seeded=False,deployed=False)
    (out/'check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Both mobile code blocks render verbatim without page overflow;PySpark AST and XMLA URI match.')

if __name__=='__main__':main()
