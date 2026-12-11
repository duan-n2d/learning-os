"""Actual MonthScreen with current source as GET fixtures, never persistence."""
from pathlib import Path
import hashlib,json,time,yaml
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    p=R/'month.yaml';plan=yaml.safe_load(p.read_text(encoding='utf-8'));sha=hashlib.sha256(p.read_bytes()).hexdigest()
    lessons=[];decks=[]
    for f in (R/'learn').glob('*.yaml'):
        d=yaml.safe_load(f.read_text(encoding='utf-8'));lessons.append(dict(slug=d['id'],title=d['title'],done=False))
    for f in (R/'decks').glob('*.yaml'):
        d=yaml.safe_load(f.read_text(encoding='utf-8'));decks.append(dict(id=d['id'],name=d['name'],cards=len(d['cards']),seen=0))
    labels={'words':('Từ/thẻ đã học','từ'),'mastered':('Từ đã thuộc chắc','từ'),'lessons':('Bài học từng bước','bài'),'quiz_pct':('Điểm bài ngắn (TB)','%'),'mock_pct':('Điểm thi thử (cao nhất)','%'),'active_days':('Ngày có học','ngày')}
    metrics=[dict(key=k,label=labels[k][0],unit=labels[k][1],actual=0,target=v,ratio=0) for k,v in plan['targets'].items()]
    settings={};payload={};calls=[];errors=[];rows=[];out=E/'month-render';out.mkdir(exist_ok=True)
    def route(route):
        req=route.request;assert req.method=='GET','Unexpected real mutation '+req.method
        url=req.url.split('/api',1)[1].split('?',1)[0];calls.append(dict(method=req.method,path=url))
        value=payload if url=='/tracks/de/month' else settings if url=='/settings' else []
        route.fulfill(status=200,content_type='application/json',body=json.dumps(value,ensure_ascii=False))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for state in ['not-started','active-behind']:
                payload.update(track_id='de',track_name='Tiếng Đức',plan=plan,start=None if state=='not-started' else int(time.time()*1000)-14*86400000,explicit_start=state!='not-started',day=0 if state=='not-started' else 15,days_left=30 if state=='not-started' else 15,metrics=metrics,overall=0,verdict='not_started' if state=='not-started' else 'behind',active=[],mock=dict(count=0,first=None,latest=None,best=None),words_today=0,lessons_done=[],lessons=lessons,decks=decks)
                for mode,width,height,theme in [('desktop',1440,1000,'light'),('mobile',390,844,'light'),('dark',1440,1000,'dark')]:
                    settings.update(theme=theme,session_minutes=25)
                    ctx=browser.new_context(viewport=dict(width=width,height=height),reduced_motion='reduce',color_scheme=theme)
                    ctx.add_init_script("localStorage.setItem('token','render-test-only')");ctx.route('**/api/**',route)
                    page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                    page.goto('http://127.0.0.1:4182/tracks/de/month',wait_until='domcontentloaded')
                    page.get_by_role('heading',name=plan['title'],exact=True).wait_for()
                    assert page.locator('.month__week').count()==4 and page.locator('.month__metric').count()==6
                    assert page.locator('.checklist input[type=checkbox]').count()==len(plan['outcomes'])
                    for i,w in enumerate(plan['weeks']):
                        box=page.locator('.month__week').nth(i)
                        assert w['goal'] in box.inner_text() and w['checkpoint'] in box.inner_text()
                        assert len(box.locator('.month__daily li').all_text_contents())==len(w['daily'])
                        for slug in w['lessons']:assert box.locator('a[href="/learn/de/'+slug+'"]').count()==1
                        for deck in w['decks']:assert box.locator('a[href="/decks/'+deck+'"]').count()==1
                    for o in plan['outcomes']:assert o in page.locator('.checklist').inner_text()
                    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                    assert 'Làm một bài thi thử ngay ngày 1' in page.locator('body').inner_text()
                    screenshot=out/(state+'-'+mode+'.png');page.screenshot(path=str(screenshot),full_page=True)
                    rows.append(dict(state=state,mode=mode,source_sha256=sha,no_horizontal_overflow=True,screenshot=str(screenshot.relative_to(E)),generic_early_mock_prompt_still_present=True))
                    ctx.close()
        finally:browser.close()
    assert not errors and len(rows)==6 and sha==hashlib.sha256(p.read_bytes()).hexdigest()
    result=dict(passed=True,month_sha256=sha,rows=rows,page_errors=errors,api_calls=calls,real_writes=0,scope='Actual MonthScreen/current YAML GET fixtures;not a DB/API aggregation test or learner assessment',known_product_limits=['Generic first-day mock suggestion remains in MonthScreen.','Positive quiz/mock targets remain required and mixed/lifetime metrics still affect the overall verdict;content states these are diagnostic for a novice.'],full_track_complete=False,seeded=False,deployed=False)
    (E/'month-render-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Passed6 month render states;generic early-mock prompt recorded as unresolved;no writes.')
if __name__=='__main__':main()
