"""Flip every reviewed foundation card in the actual app,intercepting all ratings."""
from pathlib import Path
import argparse,hashlib,json,time,yaml
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--decks',default='de-greetings,de-family');parser.add_argument('--review',default='foundation-card-review.json');parser.add_argument('--out',default='foundation-card-render');parser.add_argument('--report',default='foundation-card-render-check.json');args=parser.parse_args()
    track=yaml.safe_load((R/'track.yaml').read_text(encoding='utf-8'));cards=[];hashes={};now=int(time.time()*1000)
    for name in args.decks.split(','):
        p=R/'decks'/(name+'.yaml');d=yaml.safe_load(p.read_text(encoding='utf-8'));hashes[name]=hashlib.sha256(p.read_bytes()).hexdigest()
        for card in d['cards']:
            sid='s_'+hashlib.sha1((d['id']+'\0'+card['front'].strip()).encode()).hexdigest()[:16]
            cards.append({**card,'id':sid,'deck_id':d['id'],'track_id':'de','track_name':track['name'],'lang':'de-DE','source':'seed','suspended':False,'due':None,'state':None,'preview':{str(r):now+(r+1)*86400000 for r in range(1,5)}})
    assert cards;count=len(cards);ids={c['id'] for c in cards};calls=[];errors=[];rows=[];theme={'value':'light'}
    def route(route):
        req=route.request;path=req.url.split('/api',1)[1].split('?',1)[0];body=req.post_data_json if req.method!='GET' else None
        calls.append({'method':req.method,'path':path,'body':body})
        if req.method!='GET':
            assert req.method=='POST' and path.removeprefix('/review/') in ids and body['rating']==4
            payload={'due':now+86400000,'state':2,'preview':{str(r):now+(r+1)*86400000 for r in range(1,5)}}
        elif path=='/settings':payload={'theme':theme['value']}
        elif path=='/tracks':payload=[{**track,'cards':681,'due':count,'new_available':0,'questions':125,'learn_total':14,'has_plan':True,'learn_done':0,'lessons_total':29,'lessons_mastered':0,'lessons_learning':0}]
        elif path=='/review/queue':payload={'cards':cards,'due_total':count,'new_left':0}
        else:payload=[]
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
    out=E/args.out;out.mkdir(exist_ok=True)
    review=json.loads((E/args.review).read_text(encoding='utf-8'));assert {r['deck'] for r in review['rows']}==set(args.decks.split(',')) and len(review['rows'])==count
    changed={(r['deck'],r['front']) for r in review['rows'] if r['changed_fields']}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for mode,width,height,color in [('desktop',1440,1000,'light'),('mobile',390,844,'light'),('dark',1440,1000,'dark')]:
                theme['value']=color;c=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce',color_scheme=color);c.add_init_script("localStorage.setItem('token','render-test-only')");c.route('**/api/**',route)
                page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:4182/review?track=de',wait_until='domcontentloaded')
                for i,card in enumerate(cards):
                    page.wait_for_function('(text)=>document.querySelector(".fcard__front p")?.textContent===text',arg=card['front'])
                    front_overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth+2');assert not front_overflow
                    page.get_by_role('button',name='Lật thẻ',exact=True).click()
                    if card.get('reading'):
                        assert page.locator('.fcard__reading').inner_text()==card['reading']
                    else:
                        assert card['deck_id']=='de-grammar-patterns' and page.locator('.fcard__reading').count()==0
                    assert page.locator('.fcard__meaning').inner_text()==card['back']
                    assert page.locator('.fcard .example').inner_text()==card['example']
                    back_overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth+2');assert not back_overflow
                    screenshot=None
                    if (card['deck_id'],card['front']) in changed:
                        folder=out/mode;folder.mkdir(exist_ok=True);screenshot=str((folder/(card['id']+'.png')).relative_to(E));page.locator('.fcard').screenshot(path=str(E/screenshot))
                    rows.append({'deck':card['deck_id'],'id':card['id'],'front':card['front'],'mode':mode,'reading_meaning_example_match_source':True,'front_overflow':front_overflow,'back_overflow':back_overflow,'screenshot':screenshot})
                    page.get_by_role('button',name='Thuộc rồi',exact=False).click()
                page.wait_for_function('()=>!document.querySelector(".fcard")');c.close();print(mode+':'+str(count)+' cards flipped;ratings intercepted',flush=True)
            assert not errors and len(rows)==count*3 and len([c for c in calls if c['method']=='POST'])==count*3
        finally:browser.close()
    result={'passed':True,'cards':count,'presentations':count*3,'faces_checked':count*6,'rows':rows,'source_sha256':hashes,'page_errors':errors,'api_calls':calls,'real_writes':0,'seeded':False,'deployed':False,'scope':'Actual Review React/CSS;every selected card flipped in desktop/mobile/dark;source text matched;ratings fulfilled in browser fixture','limits':['No learner pronunciation/comprehension assessment;dictionary playback has separate evidence.','No real scheduler or persisted learning history was modified or tested.']}
    (E/args.report).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'passed':True,'cards':count,'presentations':count*3,'real_writes':0}))
if __name__=='__main__':main()
