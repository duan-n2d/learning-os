"""Exercise assessment admission UI with explicit API fixtures, without database writes."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

p = argparse.ArgumentParser()
p.add_argument('output', type=Path)
p.add_argument('--base', default='http://127.0.0.1:4182')
args = p.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
results = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
    try:
        for width in [390, 1440]:
            for theme in ['light', 'dark']:
                context = browser.new_context(viewport=dict(width=width, height=1000), color_scheme=theme)
                context.add_init_script("localStorage.setItem('token','assessment-fixture-only')")
                scope = dict(id='ai-eng:fixture', track_id='ai-eng', title='Fixture gate', stage='B1', kind='stage',
                             lesson_id='ai-eng--gate', optional=False, minutes=25, pass_pct=70, targets={'foundations': 20},
                             domain_pass_pct={}, required_lessons=['ai-eng--read-first'], pool_size=25, available=25,
                             required_count=20, shortfalls=[], unpublished_lessons=[],
                             unfinished_lessons=['ai-eng--read-first'], ready=False)
                calls, errors = [], []

                def api(route):
                    req = route.request
                    url = req.url.split('/api', 1)[1].split('?', 1)[0]
                    if req.method != 'GET':
                        calls.append(dict(method=req.method, path=url, body=req.post_data_json))
                        assert req.method == 'POST' and url == '/exams'
                        assert req.post_data_json == dict(track_id='ai-eng', scope_id='ai-eng:fixture')
                        route.fulfill(status=200, content_type='application/json', body='{"id":"fixture-exam"}')
                        return
                    if url == '/settings':
                        data = dict(theme=theme)
                    elif url == '/tracks':
                        data = [dict(id='ai-eng', kind='tech', name='AI Engineering', questions=350, exam=None)]
                    elif url == '/assessment-scopes':
                        data = [scope]
                    elif url == '/storage/usage':
                        data = dict(status='unconfigured', level='unknown', stale=False, reads=None, writes=None)
                    elif url == '/exams/fixture-exam':
                        # Stop at this loading response: admission/navigation is the UI scope.
                        route.fulfill(status=503, content_type='application/json', body='{"error":"Fixture stops after admission"}')
                        return
                    else:
                        data = []
                    route.fulfill(status=200, content_type='application/json', body=json.dumps(data, ensure_ascii=False))

                context.route('**/api/**', api)
                page = context.new_page()
                page.on('pageerror', lambda e: errors.append(str(e)))

                def select():
                    page.goto(args.base + '/tests', wait_until='networkidle')
                    page.get_by_label('Mốc học theo phạm vi').select_option(scope['id'])
                    return page.get_by_role('button', name='Làm đề đúng phạm vi', exact=True)

                button = select()
                expect(button).to_be_disabled()
                expect(page.get_by_text('Còn 1 bài tiên quyết cần hoàn thành')).to_be_visible()
                scope.update(unfinished_lessons=[], unpublished_lessons=['ai-eng--read-first'])
                expect(select()).to_be_disabled()
                expect(page.get_by_text('Chưa phát hành đủ 1 bài tiên quyết', exact=False)).to_be_visible()
                scope.update(unpublished_lessons=[], available=19, shortfalls=[dict(domain='foundations', need=20, available=19)])
                expect(select()).to_be_disabled()
                expect(page.get_by_text('Không lấy câu bậc sau bù vào.', exact=False)).to_be_visible()
                assert not calls
                scope.update(available=25, shortfalls=[], ready=True)
                button = select()
                expect(button).to_be_enabled()
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
                page.screenshot(path=str(args.output / f'assessment-{width}-{theme}.png'), full_page=True)
                button.click()
                page.wait_for_url('**/exam/fixture-exam')
                assert len(calls) == 1 and not errors, errors
                results.append(dict(width=width, theme=theme, prerequisite_block=True, unpublished_block=True,
                                    shortage_block=True, ready_navigation=True, fixture_posts=len(calls)))
                context.close()
    finally:
        browser.close()
report = dict(passed=True, cases=results, API='fixtures', production_writes=0,
              scope='Admission UI only; actual Worker selection/snapshot/grading validated separately')
(args.output / 'assessment-browser.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', 'utf-8')
print(json.dumps(dict(passed=True, presentations=len(results), production_writes=0)))
