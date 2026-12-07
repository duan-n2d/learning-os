"""Supplement the common renderer with every dark step and a full mobile overflow repro."""
from pathlib import Path
import json,re
from playwright.sync_api import sync_playwright
from check_diagram_render import engine,lessons

E=Path(__file__).resolve().parent/'runtime-evidence'

def main():
    source=lessons(None);by_id={l['id']:l for l in source};theme={'value':'dark'}
    rows=[];errors=[];calls=[];out=E/'final-dark-steps';out.mkdir(exist_ok=True)
    def route(route):
        request=route.request;path=request.url.split('/api',1)[1].split('?',1)[0]
        calls.append(dict(method=request.method,path=path))
        if path=='/settings':payload={'theme':theme['value']}
        elif path=='/learn':payload=source
        elif path.startswith('/learn/') and request.method=='GET':payload=by_id[path.removeprefix('/learn/')]
        elif request.method=='PUT' and path.endswith('/progress'):payload={'ok':True}
        else:payload=[]
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',color_scheme='dark')
            context.add_init_script("localStorage.setItem('token','render-test-only')");context.route('**/api/**',route)
            page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
            for lesson in source:
                page.goto('http://127.0.0.1:4182/learn/'+lesson['id'],wait_until='domcontentloaded')
                svg=page.locator('svg.diagram');svg.wait_for(state='visible');page.evaluate('document.fonts.ready')
                visible={n['id'] for n in lesson['diagram']['nodes']}
                for i,step in enumerate(lesson['stepList']):
                    if 'show' in step:visible=set(step['show'])
                    page.get_by_role('button',name=re.compile('^Bước '+str(i+1)+':')).click()
                    page.wait_for_function('(t)=>document.querySelector("svg.diagram")?.getAttribute("aria-label")==="Sơ đồ: "+t',arg=step['title'])
                    measure=svg.evaluate(engine.MEASURE)
                    edges=[e for e in lesson['diagram']['edges'] if e['from'] in visible and e['to'] in visible]
                    measure.update(lesson=lesson['slug'],viewport='dark',step=i+1,
                                   state_matches_source=measure['nodes']==len(visible) and measure['edges']==len(edges))
                    rows.append(measure)
                print('dark all steps:'+lesson['slug'],flush=True)
            context.close();theme['value']='light'
            mobile=browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce')
            mobile.add_init_script("localStorage.setItem('token','render-test-only')");mobile.route('**/api/**',route)
            page=mobile.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto('http://127.0.0.1:4182/learn/databricks-de/auto-loader-ingestion',wait_until='domcontentloaded')
            page.get_by_role('button',name=re.compile('^Bước 3:')).click()
            page.wait_for_function('()=>document.querySelector(".stepcard__body")?.innerText.includes("Bắt đầu từ")')
            overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth+2');assert not overflow
            page.screenshot(path=str(out/'mobile-auto-loader-step3.png'),full_page=True)
            mobile.close()
        finally:browser.close()
    passed=not errors and all(not r['issues'] and not r['pageOverflow'] and r['state_matches_source'] for r in rows)
    result=dict(passed=passed,scope='Every dark-mode step plus full-page mobile Auto Loader step3 reproduction',
                source_sha256={l['slug']:l['source_sha256'] for l in source},states=rows,page_errors=errors,
                mobile_step3_overflow=overflow,mobile_screenshot='final-dark-steps/mobile-auto-loader-step3.png',
                api_calls=calls,real_writes=0,seeded=False,deployed=False)
    (out/'render-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=passed,dark_states=len(rows),mobile_step3_overflow=overflow)))
    assert passed

if __name__=='__main__':main()
