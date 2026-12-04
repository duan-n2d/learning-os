"""Browser regression: python tests/review-chat-layout.py --url http://127.0.0.1:4193.

Requires Playwright and Chromium (or --browser /path/to/chrome). All API traffic
is intercepted; this test never sends a real rating or AI request.
"""
import argparse
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def coverage(page):
    return page.evaluate('''() => {
      const points = [];
      document.querySelectorAll('.rate__btn').forEach(button => {
        for (const target of [button.querySelector('.rate__label'), button.querySelector('.rate__next')]) {
          const r = target.getBoundingClientRect();
          for (const f of [.1, .5, .9]) {
            const x = r.x + r.width*f, y = r.y + r.height/2;
            if (x>=0 && x<innerWidth && y>=0 && y<innerHeight)
              points.push(document.elementFromPoint(x,y)?.closest('.rate__btn') === button);
          }
        }
      });
      return {points, overflow: document.documentElement.scrollWidth>innerWidth+2};
    }''')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True)
    parser.add_argument('--browser')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    cards = json.loads((ROOT / 'tests/fixtures/review-chat-cards.json').read_text(encoding='utf-8'))
    errors, requests, cases = [], [], []
    point_count = keyboard_count = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, **({'executable_path': args.browser} if args.browser else {}))
        try:
            for card in cards:
                for width, height in [(320,640),(390,844),(768,1024),(844,390),(1440,1000)]:
                    for theme in ['light','dark']:
                        writes = []
                        context = browser.new_context(viewport={'width':width,'height':height}, color_scheme=theme, reduced_motion='reduce', service_workers='block')
                        context.add_init_script("localStorage.setItem('token','browser-fixture-only')")

                        def api(route):
                            req = route.request
                            path = req.url.split('/api',1)[1].split('?',1)[0]
                            requests.append({'method':req.method,'path':path})
                            if req.method != 'GET':
                                assert req.method == 'POST' and path == '/review/'+card['id']
                                assert req.post_data_json['rating'] == 4
                                writes.append(4)
                                body = {'due':1900000000000,'state':2,'preview':card['preview']}
                            elif path == '/review/queue':
                                body = {'cards':[card],'due_total':1,'new_left':0}
                            elif path == '/settings':
                                body = {'theme':theme}
                            else:
                                assert path in ['/tracks','/chat/threads','/notes'], path
                                body = []
                            route.fulfill(status=200,content_type='application/json',body=json.dumps(body,ensure_ascii=False))

                        context.route('**/api/**',api)
                        page = context.new_page()
                        page.on('pageerror',lambda e: errors.append(str(e)))
                        page.goto(args.url.rstrip('/')+'/review?track='+card['track_id'],wait_until='domcontentloaded')
                        flip = page.get_by_role('button',name='Lật thẻ',exact=True)
                        flip.wait_for()
                        launch = page.get_by_role('button',name='Mở khung chat hỏi AI',exact=True)
                        keyboard = card == cards[0] and (width,height) in [(390,844),(1440,1000)] and theme == 'light'
                        if keyboard:
                            launch.press('Space')
                            dialog = page.get_by_role('dialog',name='Hỏi AI',exact=True)
                            dialog.wait_for()
                            assert page.locator('.fcard__back').count() == 0
                            dialog.get_by_role('button',name='Đóng',exact=True).press('4')
                            dialog.locator('textarea').fill('1234')
                            page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                            assert writes == []
                            dialog.get_by_role('button',name='Đóng',exact=True).click()
                            flip.press('Space')
                            keyboard_count += 1
                        else:
                            flip.click()
                        page.locator('.rate__btn').last.wait_for()
                        page.evaluate('()=>document.fonts.ready')
                        maximum = page.evaluate('Math.max(0,document.documentElement.scrollHeight-innerHeight)')
                        sampled = 0
                        for y in sorted({0,round(maximum/4),round(maximum/2),round(maximum*.75),maximum}):
                            page.evaluate('(y)=>window.scrollTo(0,y)',y)
                            page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                            result = coverage(page)
                            assert not result['overflow'] and all(result['points'])
                            sampled += len(result['points'])
                        assert sampled > 0 and page.locator('.chat__fab').count() == 0
                        point_count += sampled
                        for _ in range(2):
                            launch.click()
                            page.get_by_role('dialog',name='Hỏi AI',exact=True).get_by_role('button',name='Đóng',exact=True).click()
                            assert page.locator('.chat__fab').count() == 0
                        if keyboard:
                            page.evaluate('document.activeElement?.blur()')
                            page.keyboard.press('4')
                            page.wait_for_function('()=>!document.querySelector(".fcard")')
                            assert writes == [4]
                        else:
                            assert writes == []
                        cases.append({'track':card['track_id'],'card':card['id'],'width':width,'height':height,'theme':theme,'uncovered_points':sampled,'keyboard':keyboard})
                        context.close()
        finally:
            browser.close()
    assert not errors and len(cases) == 30 and keyboard_count == 2
    result = {'passed':True,'url':args.url,'cases':cases,'keyboard_cases':keyboard_count,
        'uncovered_rating_points':point_count,'page_errors':errors,'intercepted_api_requests':len(requests),
        'real_api_writes':0,'real_ai_requests':0,
        'ui_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
            ['src/components/ChatBubble.tsx','src/components/LazyChatBubble.tsx','src/screens/Review.tsx']},
        'limits':'Desktop Chromium viewport emulation; no physical-device keyboard or assistive-technology assessment.'}
    Path(args.output).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['passed','keyboard_cases','uncovered_rating_points','real_api_writes']}))


if __name__ == '__main__':
    main()
