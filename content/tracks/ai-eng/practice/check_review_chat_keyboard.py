"""Check native chat-button keyboard activation and review shortcut isolation."""
from pathlib import Path
import argparse
import hashlib
import json
from playwright.sync_api import sync_playwright
from check_review_chat_layout import cards, coverage

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
OUT = ROOT / 'practice/runtime-evidence/review-chat-layout'
FILES = ['src/screens/Review.tsx', 'src/components/LazyChatBubble.tsx', 'src/components/ChatBubble.tsx']

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=['before', 'after'])
    args = parser.parse_args()
    target = OUT / ('keyboard-' + args.phase + '.json')
    assert not target.exists(), 'Preserve earlier keyboard receipts'
    card = cards()[0]
    cases, calls, errors = [], [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        try:
            for width, height in [(390, 844), (1440, 1000)]:
                writes = []
                context = browser.new_context(viewport=dict(width=width, height=height), reduced_motion='reduce')
                context.add_init_script("localStorage.setItem('token','keyboard-fixture-only')")
                def route_api(route):
                    request = route.request
                    path = request.url.split('/api', 1)[1].split('?', 1)[0]
                    calls.append(dict(method=request.method, path=path))
                    if request.method != 'GET':
                        assert path == '/review/' + card['id'] and request.method == 'POST'
                        assert request.post_data_json['rating'] == 4
                        writes.append(4)
                        payload = dict(due=1_900_000_000_000, state=2, preview=card['preview'])
                    elif path == '/review/queue':
                        payload = dict(cards=[card], due_total=1, new_left=0)
                    elif path == '/settings':
                        payload = dict(theme='light')
                    else:
                        assert path in ['/tracks', '/chat/threads']
                        payload = []
                    route.fulfill(status=200, content_type='application/json', body=json.dumps(payload, ensure_ascii=False))
                context.route('**/api/**', route_api)
                page = context.new_page()
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.goto('http://127.0.0.1:4182/review?track=ai-eng', wait_until='domcontentloaded')
                page.get_by_role('button', name='Lật thẻ', exact=True).wait_for()
                launcher = page.get_by_role('button', name='Mở khung chat hỏi AI', exact=True)
                launcher.focus()
                launcher.press('Space')
                dialog = page.get_by_role('dialog', name='Hỏi AI', exact=True)
                if args.phase == 'before':
                    page.locator('.fcard__back').wait_for()
                    assert dialog.count() == 0
                    launcher.click()
                else:
                    dialog.wait_for()
                    assert page.locator('.fcard__back').count() == 0
                page.wait_for_function('document.activeElement?.tagName==="TEXTAREA"')
                close = dialog.get_by_role('button', name='Đóng', exact=True)
                close.focus()
                assert close.evaluate('(el)=>el===document.activeElement')
                close.press('4')
                if args.phase == 'before':
                    page.wait_for_function('()=>!document.querySelector(".fcard")')
                    assert writes == [4]
                    cases.append(dict(width=width, height=height, space_wrongly_flipped_card=True,
                        rating_shortcut_reached_background=True, intercepted_rating_posts=len(writes)))
                else:
                    page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
                    assert writes == [] and page.locator('.fcard').count() == 1
                    dialog.locator('textarea').type('1234')
                    assert writes == []
                    close.click()
                    page.get_by_role('button', name='Lật thẻ', exact=True).press('Space')
                    page.locator('.fcard__back').wait_for()
                    page.evaluate('window.scrollTo(0,document.documentElement.scrollHeight)')
                    measured = coverage(page)
                    assert measured['points'] and not any(point['covered'] for point in measured['points'])
                    assert not measured['horizontalOverflow'] and page.locator('.chat__fab').count() == 0
                    page.evaluate('document.activeElement?.blur()')
                    page.keyboard.press('4')
                    page.wait_for_function('()=>!document.querySelector(".fcard")')
                    assert writes == [4]
                    cases.append(dict(width=width, height=height, space_opens_chat_without_flip=True,
                        chat_blocks_background_rating_shortcut=True, textarea_digits_do_not_rate=True,
                        flip_button_native_space_works=True, rating_shortcut_after_close_works=True,
                        closed_chat_control_hit_test=measured, intercepted_rating_posts=len(writes)))
                context.close()
        finally:
            browser.close()
    assert not errors and len(cases) == 2
    result = dict(passed=True, phase=args.phase, cases=cases, api_calls=calls,
        page_errors=errors, all_api_calls_intercepted=True, real_database_writes=0, real_ai_requests=0,
        helper_sha256=sha(Path(__file__)), layout_helper_sha256=sha(Path(__file__).with_name('check_review_chat_layout.py')),
        ui_sha256={path: sha(REPO / path) for path in FILES},
        limits=['Desktop Chrome emulating two viewport sizes; no physical mobile keyboard/assistive technology audit.'])
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, phase=args.phase, cases=2,
        bug_reproduced=args.phase == 'before', real_database_writes=0)))

if __name__ == '__main__':
    main()
