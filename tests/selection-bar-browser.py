"""Highlight text in a real lesson and check copy and read-aloud. Fixture APIs, stubbed speech engine."""
import argparse, json
from pathlib import Path
import yaml
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
# A stub keeps the test independent of the voices installed on the machine and records what would be spoken.
SPEECH = """
window.__spoken = []; window.__hold = false; window.__voices = %s;
class U { constructor(text) { this.text = text; this.voice = null; this.lang = '' } }
Object.defineProperty(window, 'SpeechSynthesisUtterance', { value: U, configurable: true });
Object.defineProperty(window, 'speechSynthesis', { configurable: true, value: {
  getVoices: () => window.__voices, cancel: () => { window.__cancelled = (window.__cancelled || 0) + 1; if (window.__current) window.__current.onerror?.({error:'canceled'}) },
  speak: (u) => { window.__current = u; window.__spoken.push({ text: u.text, lang: u.lang, voice: u.voice && u.voice.lang, local: u.voice && u.voice.localService }); if (!window.__hold) setTimeout(() => u.onend && u.onend(), 20) } } });
"""
ALL = [dict(lang=l, name=n, default=l == 'en-US', localService=True) for l, n in [('en-US', 'David'), ('vi-VN', 'An'), ('de-DE', 'Hedda'), ('fr-FR', 'Hortense'), ('zh-HK', 'Tracy'), ('zh-CN', 'Huihui')]]
# Select from the first match of `start` to the end of the first later match of `end`, across elements.
SELECT = """([start, end]) => {
  const root = document.querySelector('.chat') || document.querySelector('.content'), w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), r = document.createRange();
  let on = false;
  while (w.nextNode()) { const n = w.currentNode; let i = 0;
    if (!on) { i = n.data.indexOf(start); if (i < 0) continue; r.setStart(n, i); on = true }
    const j = n.data.indexOf(end, i); if (j >= 0) { r.setEnd(n, j + end.length); r.startContainer.parentElement.scrollIntoView({ block: 'center' }); const s = getSelection(); s.removeAllRanges(); s.addRange(r); return s.toString() } }
  return null }"""


def lesson(track, slug):
    d = yaml.safe_load((ROOT / f'content/tracks/{track}/learn/{slug}.yaml').read_text(encoding='utf-8'))
    return dict(id=f'{track}/{slug}', track_id=track, track_name=track, slug=slug, chapter=d['chapter'], position=d['order'], title=d['title'], level=d['level'], minutes=d['minutes'],
                summary=d['summary'], steps=len(d['steps']), step=2, started=True, done=False, quiz_score=None, prev=None, next=None, learn=d['learn'], diagram=d['diagram'],
                stepList=[dict(key=None, note=None, flow=[]) | s for s in d['steps']], check=d['check'], checked=[])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--url', required=True); ap.add_argument('--shots', type=Path)
    ap.add_argument('--only', choices=['lesson', 'voices', 'places'], help='run one group; the groups are independent and may run at the same time'); args = ap.parse_args()
    errors, done = [], []
    with sync_playwright() as pw:
        chrome = Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
        browser = pw.chromium.launch(**({'executable_path': str(chrome)} if chrome.exists() else {}), headless=True)

        extra = {}

        def open_page(url, script='', voices=ALL, ready='.content .prose', **ctx):
            context = browser.new_context(**({'viewport': dict(width=1280, height=900)} | ctx), service_workers='block')
            context.grant_permissions(['clipboard-read', 'clipboard-write'], origin=args.url.rstrip('/'))
            context.add_init_script("localStorage.setItem('token','fixture-only');" + script); context.add_init_script(SPEECH % json.dumps(voices))

            def api(route):
                path = route.request.url.split('/api', 1)[1].split('?')[0]
                body = dict(theme='light') if path == '/settings' else extra[path] if path in extra else None if 'usage' in path else dict(concepts=[], resources=[]) if path == '/learning/content' else []
                route.fulfill(status=200, content_type='application/json', body=json.dumps(body, ensure_ascii=False))
            context.route('**/api/**', api)
            if not args.shots: context.route('**/*.woff2', lambda r: r.abort())
            page = context.new_page(); page.on('pageerror', lambda e: errors.append(str(e))); page.set_default_timeout(8000)
            page.goto(args.url.rstrip('/') + url, wait_until='domcontentloaded'); page.locator(ready).first.wait_for()
            return page

        def open_lesson(track, slug, **kw):
            extra[f'/learn/{track}/{slug}'] = lesson(track, slug)
            return open_page(f'/learn/{track}/{slug}?step=3', **kw)

        def pick(page, start, end):
            text = page.evaluate(SELECT, [start, end]); assert text, (start, end)
            page.locator('.selbar').wait_for(); return text

        def spoken(page): return [(s['lang'], s['voice'], s['text']) for s in page.evaluate('window.__spoken')]

        if args.only in (None, 'lesson'):
            page = open_lesson('de', 'goethe-a2-s1-01'); bar = page.locator('.selbar')
            assert bar.count() == 0
            text = pick(page, 'vielen Dank', 'zu Hause?')
            assert bar.get_by_role('button', name='Đọc tiếng Đức', exact=True).count() == 1, bar.inner_text()
            box = bar.bounding_box(); assert box['x'] >= 0 and box['x'] + box['width'] <= 1280 and box['y'] >= 0
            if args.shots: page.screenshot(path=str(args.shots / 'selection-desktop.png'))
            bar.get_by_role('button', name='Sao chép').click(); bar.get_by_text('Đã sao chép.').wait_for()
            assert page.evaluate('navigator.clipboard.readText()').replace('\r\n', '\n') == text
            assert page.evaluate('getSelection().toString().trim()') == text, 'copying must keep the selection'
            bar.get_by_role('button', name='Đọc tiếng Đức').click(); page.wait_for_function('window.__spoken.length > 0')
            assert {s[:2] for s in spoken(page)} == {('de-DE', 'de-DE')}, spoken(page)
            done.append('German passage: copy, keep selection, German voice')

            page.evaluate('window.__spoken = []'); pick(page, 'Liebe Grüße', 'chiếc xe đạp'); bar.get_by_role('button', name='Đọc tiếng Đức, Việt').click()
            page.wait_for_function('window.__spoken.length > 1'); assert [s[0] for s in spoken(page)] == ['de-DE', 'vi-VN'], spoken(page)
            assert all(s[0] == s[1] for s in spoken(page)); done.append('Mixed German and Vietnamese: two voices, right order')

            page.evaluate('window.__spoken = []; window.__hold = true'); pick(page, 'Leider ist', 'gekauft'); bar.get_by_role('button', name='Đọc tiếng Đức').click()
            n = page.evaluate('window.__cancelled || 0'); bar.get_by_role('button', name='Dừng đọc').click()
            assert page.evaluate('window.__cancelled') > n and bar.get_by_role('button', name='Đọc tiếng Đức').count() == 1
            page.keyboard.press('Escape'); bar.wait_for(state='detached'); done.append('Stop and Escape')
            # Keyboard shortcut focuses the toolbar; Enter copies the saved selection.
            page.evaluate('window.__hold = false')
            page.evaluate("navigator.clipboard.writeText('fixture-cleared')")
            page.locator('.stepbar__dot').nth(2).focus()
            text = pick(page, 'vielen Dank', 'zu Hause?')
            page.evaluate('window.__focusBefore = document.activeElement')
            page.keyboard.press('Alt+Shift+R')
            assert bar.get_by_role('button').first.evaluate('(el) => el === document.activeElement')
            page.keyboard.press('Enter')
            bar.locator('[role=status]').wait_for()
            page.wait_for_function("text => navigator.clipboard.readText().then(t => t === text)", arg=text)
            assert page.evaluate('navigator.clipboard.readText()').replace('\r\n', '\n') == text
            page.keyboard.press('Tab')
            assert bar.get_by_role('button').nth(1).evaluate('(el) => el === document.activeElement')
            page.keyboard.press('Enter')
            page.keyboard.press('Escape'); bar.wait_for(state='detached')
            assert page.evaluate('document.activeElement === window.__focusBefore')
            done.append('Keyboard shortcut, Tab, Enter and Escape with focus restored')
            # A mouse drag shows the bar only after release; a click elsewhere removes it.
            quote = page.locator('.content .prose blockquote').first; b = quote.bounding_box()
            page.mouse.move(b['x'] + 25, b['y'] + 12); page.mouse.down(); page.mouse.move(b['x'] + 180, b['y'] + 40, steps=5); page.wait_for_timeout(250)
            assert bar.count() == 0; page.mouse.up(); bar.wait_for(); page.mouse.click(b['x'] + 5, b['y'] + b['height'] + 30); bar.wait_for(state='detached'); done.append('Mouse drag and click away')
            page.evaluate('window.__hold = true; window.__spoken = []')
            pick(page, 'vielen Dank', 'zu Hause?')
            bar.get_by_role('button').nth(1).click()
            n = page.evaluate('window.__cancelled || 0')
            page.locator('.stepbar__dot').first.click()
            bar.wait_for(state='detached')
            assert page.evaluate('window.__cancelled') > n
            done.append('Step change cancels selected speech')

            page.context.close()

        if args.only in (None, 'voices'):
            page = open_lesson('zh', 'hsk1-l1-01'); pick(page, '她在睡觉', 'đang ngủ'); page.locator('.selbar').get_by_role('button', name='Đọc tiếng Trung, Việt').click()
            page.wait_for_function('window.__spoken.length > 1'); got = spoken(page)
            assert got[0][:2] == ('zh-CN', 'zh-CN') and 'shuì' not in ''.join(s[2] for s in got), got; page.context.close(); done.append('Chinese: Mandarin voice, pinyin skipped')

            page = open_lesson('fr', 'delf-a1-ce3-01', voices=[v for v in ALL if v['lang'] in ('en-US', 'fr-FR')]); pick(page, 'Mardi, jeudi', 'Tilleuls. Thứ Ba'); bar = page.locator('.selbar')
            bar.get_by_role('button', name='Đọc tiếng Pháp, Việt').click(); bar.get_by_text('Máy chưa có giọng đọc cục bộ tiếng Việt').wait_for()
            page.wait_for_function('window.__spoken.length > 0'); assert {s[:2] for s in spoken(page)} == {('fr-FR', 'fr-FR')}, spoken(page); page.context.close(); done.append('Missing Vietnamese voice: skipped and explained')

            for voices in ([], [dict(lang='de-DE', name='Cloud', default=True, localService=False)], [dict(lang='de-DE', name='Unknown', default=True)]):
                page = open_lesson('de', 'goethe-a2-s1-01', voices=voices)
                pick(page, 'vielen Dank', 'zu Hause?')
                bar = page.locator('.selbar')
                bar.get_by_role('button').nth(1).click()
                page.wait_for_function("document.querySelector('.selbar [role=status]').textContent.length > 0")
                assert spoken(page) == [], spoken(page)
                page.context.close()
            done.append('No local voice: no speech and explanatory status')

        if args.only in (None, 'places'):
            page = open_lesson('de', 'goethe-a2-s1-01', viewport=dict(width=360, height=740), has_touch=True, is_mobile=True); pick(page, 'vielen Dank', 'zu Hause?'); box = page.locator('.selbar').bounding_box()
            assert box['x'] >= 0 and box['x'] + box['width'] <= 360 and box['y'] + box['height'] <= 740; assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
            if args.shots: page.screenshot(path=str(args.shots / 'selection-mobile.png'))
            page.context.close(); done.append('Phone width: bar fits')

            def spoken_after(page, name):
                page.evaluate('window.__spoken = []'); page.locator('.selbar').get_by_role('button', name=name, exact=True).click(); page.wait_for_function('window.__spoken.length > 0')
                return [s[:2] for s in spoken(page)]
            extra['/library/fr/fixture'] = dict(id='fr/fixture', track_id='fr', track_name='FR', slug='fixture', title='Bài thử', summary='', category='', level=None, minutes=3, position=1, tags=[], source='seed', read_at=None,
                body='La gare est fermée le dimanche.\n\nNhà ga đóng cửa Chủ nhật.', prev=None, next=None, concepts=[], related=[], notes=[], cards=[])
            page = open_page('/library/fr/fixture'); pick(page, 'La gare', 'Chủ nhật'); assert spoken_after(page, 'Đọc tiếng Pháp, Việt') == [('fr-FR', 'fr-FR'), ('vi-VN', 'vi-VN')]; page.context.close(); done.append('Library article')
            extra['/library/fr/prononciation-liaison-nasales'] = extra['/library/fr/fixture'] | dict(id='fr/prononciation-liaison-nasales', slug='prononciation-liaison-nasales')
            page = open_page('/library/fr/prononciation-liaison-nasales')
            page.evaluate('window.__hold = true')
            pick(page, 'La gare', 'dimanche')
            bar = page.locator('.selbar')
            bar.get_by_role('button').nth(1).click()
            page.locator('.article-pronunciation__sample').first.click()
            page.wait_for_function("window.__spoken.at(-1).text === 'petit'")
            n = page.evaluate('window.__cancelled || 0')
            # Closing a new toolbar selection must not cancel the Article reader.
            pick(page, 'La gare', 'dimanche')
            page.keyboard.press('Escape'); bar.wait_for(state='detached')
            assert page.evaluate('window.__cancelled || 0') == n
            assert page.evaluate('window.__spoken.every(u => u.local === true)')
            page.context.close(); done.append('Article reader survives unrelated toolbar close')
            thread = dict(id='t1', title='Hỏi', track_id='de', messages=2, created_at=1, updated_at=1)
            extra['/chat/threads'] = [thread]; extra['/chat/threads/t1'] = thread | dict(has_more=False, list=[dict(id=1, role='user', content='Nghĩa?', created_at=1), dict(id=2, role='assistant', content='Bahnhof (nhà ga).', created_at=2)])
            page = open_page('/chat', "localStorage.setItem('chat-thread','t1')", ready='.chat__prose'); pick(page, 'Bahnhof', 'Bahnhof'); assert spoken_after(page, 'Đọc tiếng Đức') == [('de-DE', 'de-DE')]; page.context.close(); done.append('Chat answer uses the course of its conversation')
        browser.close()
    assert not errors, errors
    print(json.dumps(dict(passed=True, cases=done), ensure_ascii=False, indent=1))


if __name__ == '__main__': main()
