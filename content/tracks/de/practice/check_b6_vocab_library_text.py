"""Check the new article's actual mobile DOM and capture the two semantic contrasts."""
from pathlib import Path
import hashlib,importlib.util,json,re
from playwright.sync_api import sync_playwright

P=Path(__file__).resolve().parent
R=P.parent
E=P/'runtime-evidence'
SLUG='b6-vocabulary-perspective-and-process'


def main():
    spec=importlib.util.spec_from_file_location('de_vocab_ui',P/'check_library_render.py')
    adapter=importlib.util.module_from_spec(spec);spec.loader.exec_module(adapter)
    slugs=[SLUG,SLUG+'-roles',SLUG+'-time']
    articles=[adapter.article(R/'library'/(slug+'.md')) for slug in slugs]
    by_id={a['id']:a for a in articles};calls=[];checks={}
    def api(route):
        request=route.request;assert request.method=='GET'
        path=request.url.split('/api',1)[1].split('?',1)[0];calls.append(path)
        payload={'theme':'light'} if path=='/settings' else articles if path=='/library' else by_id.get(path.removeprefix('/library/'),[])
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            context=browser.new_context(viewport={'width':390,'height':844})
            context.add_init_script("localStorage.setItem('token','render-test-only')")
            context.route('**/api/**',api);page=context.new_page();out=E/'b6-vocab-library-render';out.mkdir(parents=True,exist_ok=True)
            expected={slugs[0]:[1,2,3,4],slugs[1]:[5,6,7,8],slugs[2]:[9,10]}
            fragments={slugs[0]:['Ich kenne die Lehrerin.'],slugs[1]:['Ich hole die Unterlagen aus dem Nebenraum.','Mai lernt Deutsch und unterrichtet Vietnamesisch.','Ich lerne Deutsch und unterrichte Vietnamesisch.'],slugs[2]:['Wir ziehen uns um.']}
            for slug in slugs:
                page.goto('http://127.0.0.1:4182/library/de/'+slug,wait_until='domcontentloaded')
                page.locator('article.article h1').wait_for(state='attached');page.locator('article.article h2').first.wait_for(state='visible')
                headings=page.locator('article.article h2').all_text_contents()
                numbers=[int(re.match(r'^(\\d+)\\.',h).group(1)) for h in headings if re.match(r'^(\\d+)\\.',h)]
                assert numbers==expected[slug],(slug,headings,page.locator('article.article').inner_text()[:800])
                text=' '.join(page.locator('article.article').inner_text().split())
                for fragment in fragments[slug]:assert fragment in text,(slug,fragment)
                assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                for number in ([6] if slug==slugs[1] else [9] if slug==slugs[2] else []):
                    h=next(x for x in headings if x.startswith(str(number)+'.'));page.get_by_role('heading',name=h,exact=True).scroll_into_view_if_needed();page.screenshot(path=str(out/('mobile-section-'+str(number)+'.png')),full_page=False)
                checks[slug]={'source_sha256':hashlib.sha256((R/'library'/(slug+'.md')).read_bytes()).hexdigest(),'headings':len(headings),'numbered_sections':numbers,'rendered_text_chars':len(text)}
            report={'passed':True,'source_sha256':{s:checks[s]['source_sha256'] for s in slugs},'pages':checks,'viewport':'mobile390','real_writes':0,'api_calls':calls}
            (out/'text-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\\n',encoding='utf-8')
            print(json.dumps({'passed':True,'pages':len(checks),'all_numbered_sections_present':True,'real_writes':0},ensure_ascii=False))
        finally:browser.close()


if __name__=='__main__':
    main()
