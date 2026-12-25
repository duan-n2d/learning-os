"""Render authored card revisions in the real Deck/Review screens; intercept every API write."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import time
import yaml
from playwright.sync_api import sync_playwright
from apply_card_stage_review import inventories

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parents[2]
E=ROOT/'practice/runtime-evidence'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def norm(s):return ' '.join(s.split())


def main():
    parser=argparse.ArgumentParser();parser.add_argument('stage');args=parser.parse_args()
    assert args.stage in ['b1','b2','b3','b4','b5','b6','optional']
    out=E/(args.stage+'-card-review');before=read(out/'before.json');review=read(out/'review.json')
    native=read(out/'native-references.json');assert native['passed'] and native['source_sha256']==review['source_sha256']
    assert all(sha(ROOT/n)==h for n,h in before['protected_sources'].items())
    assert all(sha(ROOT/n)==h for n,h in review['source_sha256'].items())
    cards_before,questions_before=inventories()
    assert cards_before==before['card_inventory'] and questions_before==before['question_ids']
    all_fronts=[c['front'].strip() for c in cards_before]
    assert len(all_fronts)==len(set(all_fronts))==324
    track=yaml.safe_load((ROOT/'track.yaml').read_text(encoding='utf-8'))
    docs={name:yaml.safe_load((ROOT/'decks'/(name+'.yaml')).read_text(encoding='utf-8')) for name in before['before']}
    now=int(time.time()*1000);cards=[]
    for name,doc in docs.items():
        for card in doc['cards']:
            sid='s_'+hashlib.sha1((name+'\0'+card['front'].strip()).encode()).hexdigest()[:16]
            cards.append(dict(card,id=sid,deck_id=name,track_id='ai-eng',track_name=track['name'],lang=None,
                reading=card.get('reading'),han_viet=card.get('han_viet'),source='seed',suspended=False,due=None,state=None,
                preview={str(r):now+(r+1)*86400000 for r in range(1,5)}))
    assert len(cards)==review['reviewed_cards']
    known={c['id'] for c in cards};calls=[];errors=[];rows=[];list_rows=[];theme={'value':'light'}
    def route_api(route):
        req=route.request;path=req.url.split('/api',1)[1].split('?',1)[0]
        calls.append(dict(method=req.method,path=path))
        if req.method!='GET':
            assert req.method=='POST' and path.removeprefix('/review/') in known and req.post_data_json['rating']==4
            payload=dict(due=now+86400000,state=2,preview={str(r):now+(r+1)*86400000 for r in range(1,5)})
        elif path=='/settings':payload=dict(theme=theme['value'])
        elif path=='/tracks':payload=[dict(track,cards=324,due=len(cards),new_available=0,questions=350,learn_total=30,has_plan=True,learn_done=0,lessons_total=71,lessons_mastered=0,lessons_learning=0)]
        elif path=='/review/queue':payload=dict(cards=cards,due_total=len(cards),new_left=0)
        elif path.startswith('/decks/'):
            name=path.rsplit('/',1)[-1];assert name in docs
            payload=dict(deck=dict(id=name,track_id='ai-eng',name=docs[name]['name'],description=docs[name]['description']),
                track=track,cards=[c for c in cards if c['deck_id']==name])
        else:payload=[]
        route.fulfill(status=200,content_type='application/json',body=json.dumps(payload,ensure_ascii=False))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
        try:
            for mode,width,height,color in [('desktop',1440,1000,'light'),('mobile',390,844,'light'),('dark',1440,1000,'dark')]:
                theme['value']=color
                context=browser.new_context(viewport=dict(width=width,height=height),color_scheme=color,reduced_motion='reduce')
                context.add_init_script("localStorage.setItem('token','card-review-fixture-only')")
                context.route('**/api/**',route_api)
                page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                for name,doc in docs.items():
                    page.goto('http://127.0.0.1:4182/decks/'+name,wait_until='domcontentloaded')
                    page.wait_for_function('(n)=>document.querySelectorAll(".deck-item__front").length===n',arg=len(doc['cards']))
                    assert page.locator('.deck-item__front').all_text_contents()==[c['front'] for c in doc['cards']]
                    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                    list_rows.append(dict(deck=name,mode=mode,cards=len(doc['cards']),fronts_match=True,page_overflow=False))
                page.goto('http://127.0.0.1:4182/review?track=ai-eng',wait_until='domcontentloaded')
                for index,card in enumerate(cards):
                    page.wait_for_function('(text)=>document.querySelector(".fcard__front p")?.textContent===text',arg=card['front'])
                    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                    page.get_by_role('button',name='Lật thẻ',exact=True).click()
                    assert norm(page.locator('.fcard__meaning').inner_text())==norm(card['back'])
                    assert norm(page.locator('.fcard .example').inner_text())==norm(card['example'])
                    assert page.locator('.fcard__reading').count()==int(bool(card['reading']))
                    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                    if index in [3,9,35]:page.locator('.fcard').screenshot(path=str(out/(mode+'-card'+str(index+1)+'.png')))
                    rows.append(dict(id=card['id'],deck=card['deck_id'],front=card['front'],mode=mode,
                        source_meaning_example_match=True,front_back_overflow=False))
                    page.get_by_role('button',name='Thuộc rồi',exact=False).click()
                page.wait_for_function('()=>!document.querySelector(".fcard")')
                context.close();print(mode+': '+str(len(cards))+' cards flipped; writes intercepted',flush=True)
        finally:browser.close()
    assert len(rows)==3*len(cards) and not errors
    assert sum(c['method']=='POST' for c in calls)==len(rows)
    commands=[]
    for name in ['validate','content:check']:
        process=subprocess.run(['npm.cmd','run',name],cwd=REPO,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
        log=out/(name.replace(':','-')+'.log');log.write_text(process.stdout,encoding='utf-8')
        commands.append(dict(command='npm run '+name,exit_code=process.returncode,log=str(log.relative_to(ROOT)).replace('\\','/'),sha256=sha(log)))
        assert process.returncode==0,process.stdout[-2500:]
    assert inventories()==(cards_before,questions_before)
    assert all(sha(ROOT/n)==h for n,h in before['protected_sources'].items())
    receipt=dict(passed=True,stage=args.stage,reviewed_cards=len(cards),presentations=len(rows),faces_checked=2*len(rows),
        deck_list_presentations=len(list_rows),rows=rows,deck_list_rows=list_rows,page_errors=errors,api_calls=calls,
        api_fixture_only=True,real_database_writes=0,card_ids_compared=324,card_id_changes=0,question_ids_compared=350,question_id_changes=0,
        exact_front_duplicate_groups=0,protected_sources_unchanged=len(before['protected_sources']),source_sha256=review['source_sha256'],
        native_receipt_sha256=sha(out/'native-references.json'),review_sha256=sha(out/'review.json'),helper_sha256=sha(Path(__file__)),
        ui_sha256={p:sha(REPO/p) for p in ['src/screens/Review.tsx','src/screens/Deck.tsx']},commands=commands,
        scope='Actual React Deck/Review, all selected card faces and examples; ratings are intercepted, not persisted or FSRS acceptance',
        fully_duplicate_free=False,full_track_review_complete=False,seeded=False,deployed=False)
    (out/'check.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,cards=len(cards),presentations=len(rows),faces=2*len(rows),card_id_changes=0)))


if __name__=='__main__':main()
