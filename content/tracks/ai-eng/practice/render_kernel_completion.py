"""Render eight new articles and Focus guides using local API fixtures.

Usage: python .../render_kernel_completion.py <temporary-output-directory>
No persisted learning events, production APIs or model calls.
"""
import argparse
import hashlib
import json
import time
from pathlib import Path
import yaml
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser()
p.add_argument('output', type=Path)
p.add_argument('--base', default='http://127.0.0.1:4182')
args = p.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
plan = json.loads((root / 'kernel-completion-plan.json').read_text('utf-8'))['lessons']
path = yaml.safe_load((root / 'path.yaml').read_text('utf-8'))
lessons = {l['id']: (c['id'], l) for c in path['chapters'] for l in c['lessons']}
errors, writes, cases = [], [], []
norm = lambda s: ' '.join(s.split())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
    try:
        for entry in plan:
            slug = entry['article']
            raw = (root / 'library' / (slug + '.md')).read_text('utf-8')
            _, meta, body = raw.split('---', 2)
            article = dict(yaml.safe_load(meta), body=body.strip(), id='ai-eng/' + slug, track_id='ai-eng',
                           track_name='AI Engineering', source='seed', read=False, concepts=[], prev=None, next=None)
            chapter, lesson = lessons[entry['id']]
            item = dict(id='ai-eng--' + lesson['id'], chapter_id='ai-eng--' + chapter, track_id='ai-eng',
                        position=0, title=lesson['title'], minutes=25, guide=lesson['guide'],
                        resources=lesson.get('resources', []), deck_id=lesson.get('deck'), domain=lesson.get('domain'),
                        status='new', mastered_at=None, notes=0, learn_id=None)
            session = dict(id='completion-guide', track_id='ai-eng', lesson_id=item['id'], planned_min=25, extra_min=0,
                           started_at=int(time.time() * 1000), server_now=int(time.time() * 1000),
                           ended_at=None, ended_early=False, track_name='AI Engineering', chapter_title=chapter, note=None, lesson=item)
            for width, height, theme in [(390, 844, 'light'), (1440, 1000, 'light'), (390, 844, 'dark'), (1440, 1000, 'dark')]:
                context = browser.new_context(viewport=dict(width=width, height=height), color_scheme=theme, reduced_motion='reduce')
                context.add_init_script("localStorage.setItem('token','completion-fixture-only')")

                def api(route):
                    req = route.request
                    url = req.url.split('/api', 1)[1].split('?', 1)[0]
                    if req.method != 'GET':
                        writes.append(url)
                        route.abort()
                        return
                    if url == '/library/ai-eng/' + slug:
                        payload = article
                    elif url == '/focus/completion-guide':
                        payload = session
                    elif url == '/settings':
                        payload = dict(theme=theme)
                    elif url == '/storage/usage':
                        payload = dict(status='unconfigured', level='unknown', stale=False, reads=None, writes=None)
                    elif url == '/learning/content':
                        payload = dict(concepts=[], resources=[])
                    else:
                        payload = []
                    route.fulfill(status=200, content_type='application/json', body=json.dumps(payload, ensure_ascii=False))

                context.route('**/api/**', api)
                page = context.new_page()
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto(args.base + '/library/ai-eng/' + slug, wait_until='networkidle')
                article_el = page.locator('article.article')
                article_el.wait_for()
                expected_headings = [s[3:].strip() for s in body.splitlines() if s.startswith('## ')]
                assert [norm(s) for s in article_el.locator('h2').all_text_contents()] == [norm(s) for s in expected_headings]
                assert article_el.locator('pre code').count() >= 1
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
                name = f'{slug}-{width}-{theme}.png'
                page.screenshot(path=str(args.output / name), full_page=True)
                # A regular viewport capture exposes text sizing as well as the full-page inventory.
                page.screenshot(path=str(args.output / ('viewport-' + name)))
                page.goto(args.base + '/focus/completion-guide', wait_until='networkidle')
                page.get_by_role('heading', name=lesson['title'], exact=True).wait_for()
                assert norm(lesson['guide']) in norm(page.locator('body').inner_text())
                assert page.locator(f'a[href="/library/ai-eng/{slug}"]').count() == 1
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
                cases.append(dict(article=slug, lesson=lesson['id'], width=width, theme=theme,
                                  headings_matched=len(expected_headings), guide_matched=True))
                context.close()
    finally:
        browser.close()
assert len(cases) == 32 and not errors and not writes, (errors, writes)
result = dict(passed=True, article_presentations=32, focus_presentations=32, cases=cases,
              page_errors=errors, production_writes=0, real_AI_calls=0, API='fixtures',
              source_sha256={f'library/{e["article"]}.md': sha(root / 'library' / (e['article'] + '.md')) for e in plan},
              path_sha256=sha(root / 'path.yaml'), helper_sha256=sha(Path(__file__)),
              limitation='DOM/headings/guide/link/overflow checks and screenshots; not a complete accessibility or all-line visual audit')
(args.output / 'render.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', 'utf-8')
print(json.dumps({k: result[k] for k in ['passed', 'article_presentations', 'focus_presentations', 'production_writes']}))
