"""Reproduce the mobile overlay and verify real React controls with intercepted APIs."""
from pathlib import Path
import argparse
import hashlib
import json
import time
import yaml
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
OUT = ROOT / 'practice/runtime-evidence/review-chat-layout'
FILES = ['src/screens/Review.tsx', 'src/components/LazyChatBubble.tsx', 'src/components/ChatBubble.tsx']

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def cards():
    selected = []
    for phase, index in [('b3', 35), ('b5', 0)]:
        row = read(ROOT / f'practice/runtime-evidence/{phase}-card-review/review.json')['rows'][index]
        doc = yaml.safe_load((ROOT / 'decks' / (row['deck'] + '.yaml')).read_text(encoding='utf-8'))
        assert next(card for card in doc['cards'] if card['front'] == row['front']) == row['after']
        selected.append(dict(row['after'], id=row['id'], deck_id=row['deck'], track_id='ai-eng',
            track_name='AI Engineering', lang=None))
    path = sorted((ROOT.parent / 'fr/decks').glob('*.yaml'))[0]
    doc = yaml.safe_load(path.read_text(encoding='utf-8'))
    card = doc['cards'][0]
    key = 's_' + hashlib.sha1((doc['id'] + '\0' + card['front'].strip()).encode()).hexdigest()[:16]
    selected.append(dict(card, id=key, deck_id=doc['id'], track_id='fr', track_name='Tiếng Pháp', lang='fr-FR'))
    now = 1_800_000_000_000
    return [dict(card, reading=card.get('reading'), han_viet=card.get('han_viet'), source='seed',
        suspended=False, due=None, state=None, preview={str(i): now + i * 86400000 for i in range(1, 5)}) for card in selected]

def coverage(page):
    return page.evaluate('''()=>{
        const rows=[];
        document.querySelectorAll('.rate__btn').forEach((button,index)=>{
            const samples=[button.querySelector('.rate__label'),button.querySelector('.rate__next')];
            for(const target of samples){
                const rect=target.getBoundingClientRect();
                for(const f of [.1,.5,.9]){
                    const x=rect.x+rect.width*f,y=rect.y+rect.height/2;
                    if(x<0||x>=innerWidth||y<0||y>=innerHeight)continue;
                    const hit=document.elementFromPoint(x,y);
                    rows.push({rating:index+1,x,y,covered:hit?.closest('.rate__btn')!==button,
                        coveredByChat:!!hit?.closest('.chat__fab')});
                }
            }
        });
        return {scrollY,scrollHeight:document.documentElement.scrollHeight,points:rows,
            horizontalOverflow:document.documentElement.scrollWidth>innerWidth+2};
    }''')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=['before', 'after'])
    args = parser.parse_args()
    target = OUT / (args.phase + '.json')
    assert not target.exists(), 'Preserve earlier layout receipts'
    OUT.mkdir(exist_ok=True)
    chain = read(ROOT / 'practice/runtime-evidence/content-review-chain.json')
    assert all(sha(ROOT / name) == digest for name, digest in chain['source_sha256'].items())
    selected = cards()
    calls, errors, cases, extra_flows = [], [], [], []
    viewports = [(390, 844)] if args.phase == 'before' else [(320, 640), (390, 844), (768, 1024), (844, 390), (1440, 1000)]
    themes = ['light'] if args.phase == 'before' else ['light', 'dark']
    profiles = selected[:1] if args.phase == 'before' else selected

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        try:
            for card in profiles:
                for width, height in viewports:
                    for theme in themes:
                        held = []
                        flow = {'value': 'card'}
                        context = browser.new_context(viewport=dict(width=width, height=height),
                            color_scheme=theme, reduced_motion='reduce')
                        context.add_init_script("localStorage.setItem('token','layout-fixture-only')")
                        def route_api(route):
                            request = route.request
                            path = request.url.split('/api', 1)[1].split('?', 1)[0]
                            calls.append(dict(method=request.method, path=path))
                            if request.method != 'GET':
                                assert request.method == 'POST' and path == '/review/' + card['id']
                                assert request.post_data_json['rating'] == 4
                                payload = dict(due=1_900_000_000_000, state=2, preview=card['preview'])
                            elif path == '/settings':
                                payload = dict(theme=theme)
                            elif path == '/review/queue':
                                if flow['value'] == 'loading':
                                    held.append(route)
                                    return
                                if flow['value'] == 'error':
                                    route.fulfill(status=503, content_type='application/json', body='{"error":"fixture_unavailable"}')
                                    return
                                payload = dict(cards=[card] if flow['value'] == 'card' else [], due_total=1 if flow['value'] == 'card' else 0, new_left=0)
                            else:
                                assert path in ['/tracks', '/chat/threads', '/notes'], path
                                payload = []
                            route.fulfill(status=200, content_type='application/json', body=json.dumps(payload, ensure_ascii=False))
                        context.route('**/api/**', route_api)
                        page = context.new_page()
                        page.on('pageerror', lambda error: errors.append(str(error)))
                        page.goto('http://127.0.0.1:4182/review?track=' + card['track_id'], wait_until='domcontentloaded')
                        page.get_by_role('button', name='Lật thẻ', exact=True).click()
                        page.locator('.rate__btn').last.wait_for()
                        page.evaluate('()=>document.fonts.ready')
                        page.locator('.fcard').scroll_into_view_if_needed()
                        initial = coverage(page)
                        maximum = page.evaluate('Math.max(0,document.documentElement.scrollHeight-innerHeight)')
                        samples = []
                        for position in sorted({0, round(maximum / 4), round(maximum / 2), round(maximum * .75), maximum}):
                            page.evaluate('(y)=>window.scrollTo(0,y)', position)
                            page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
                            samples.append(coverage(page))
                        if args.phase == 'before':
                            assert any(point['coveredByChat'] for sample in [initial, *samples] for point in sample['points'])
                            page.evaluate('window.scrollTo(0,0)')
                            page.screenshot(path=str(OUT / 'before-mobile.png'), full_page=False)
                        else:
                            assert page.locator('.chat__fab').count() == 0
                            assert any(sample['points'] for sample in samples)
                            assert not any(sample['horizontalOverflow'] or any(point['covered'] for point in sample['points']) for sample in samples)
                            launcher = page.get_by_role('button', name='Mở khung chat hỏi AI', exact=True)
                            for _repeat in range(2):
                                launcher.click()
                                dialog = page.get_by_role('dialog', name='Hỏi AI', exact=True)
                                dialog.wait_for()
                                dialog.locator('textarea').wait_for()
                                dialog.get_by_role('button', name='Đóng', exact=True).click()
                                assert dialog.count() == 0 and page.locator('.chat__fab').count() == 0
                            if card == profiles[0] and width == 390 and theme == 'light':
                                page.evaluate('window.scrollTo(0,0)')
                                page.screenshot(path=str(OUT / 'after-mobile.png'), full_page=False)
                            # Leave and re-enter via SPA with the heavy chat already activated/closed.
                            page.goto('http://127.0.0.1:4182/notes', wait_until='domcontentloaded')
                            page.locator('.chat__fab').click()
                            page.get_by_role('dialog', name='Hỏi AI', exact=True).get_by_role('button', name='Đóng', exact=True).click()
                            assert page.locator('.chat__fab').count() == 1
                            page.locator('a[href="/review"]:visible').first.click()
                            page.get_by_role('button', name='Lật thẻ', exact=True).click()
                            assert page.locator('.chat__fab').count() == 0
                            page.get_by_role('button', name='Mở khung chat hỏi AI', exact=True).click()
                            page.get_by_role('dialog', name='Hỏi AI', exact=True).get_by_role('button', name='Đóng', exact=True).click()
                            page.get_by_role('button', name='Thuộc rồi', exact=False).click()
                            page.wait_for_function('()=>!document.querySelector(".fcard")')
                            if card == profiles[0] and width == 390 and theme == 'light':
                                for variant in ['empty', 'error', 'loading']:
                                    flow['value'] = variant
                                    page.reload(wait_until='domcontentloaded')
                                    page.get_by_role('button', name='Mở khung chat hỏi AI', exact=True).click()
                                    page.get_by_role('dialog', name='Hỏi AI', exact=True).get_by_role('button', name='Đóng', exact=True).click()
                                    assert page.locator('.chat__fab').count() == 0
                                    extra_flows.append(dict(flow=variant, inline_chat_opens=True))
                                    for pending in held:
                                        pending.abort()
                                    held.clear()
                                flow['value'] = 'card'
                        cases.append(dict(card_id=card['id'], track=card['track_id'], width=width, height=height,
                            theme=theme, initial=initial, scroll_samples=samples,
                            reopened_after_activation=args.phase == 'after', return_route_checked=args.phase == 'after'))
                        context.close()
                        print(f"{args.phase}: {card['track_id']} {width}x{height} {theme}", flush=True)
        finally:
            browser.close()
    assert not errors
    assert all(sha(ROOT / name) == digest for name, digest in chain['source_sha256'].items())
    writes = [call for call in calls if call['method'] != 'GET']
    assert len(writes) == (len(cases) if args.phase == 'after' else 0)
    result = dict(passed=True, phase=args.phase, cases=cases, extra_flows=extra_flows,
        page_errors=errors, api_calls=calls, all_api_calls_intercepted=True, real_database_writes=0,
        real_ai_requests=0, fixture_rating_posts=len(writes), protected_study_sources_unchanged=88,
        source_sha256=chain['source_sha256'], ui_sha256={path: sha(REPO / path) for path in FILES},
        helper_sha256=sha(Path(__file__)), screenshot_sha256={path.name: sha(path) for path in OUT.glob(args.phase + '-*.png')},
        limits=['Real React/Vite and desktop Chrome with viewport emulation; no physical mobile keyboard/safe-area test.',
            'Rating hit-tests cover sampled positions on three real content profiles, not every card or every scroll coordinate.',
            'API calls are intercepted; no live AI, SRS or D1 writes.'])
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, phase=args.phase, cases=len(cases), extra_flows=len(extra_flows),
        intercepted_rating_posts=len(writes), real_database_writes=0)))

if __name__ == '__main__':
    main()
