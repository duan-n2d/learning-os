"""Real local Queue + D1 + public HTTPS extraction. No mocked API or LLM calls.

Serve built assets on 4197 with /api proxied to local Wrangler 8794, using
APP_TOKEN=url-import-test-token and a task-owned --persist-to directory.
The test only permits the local preview URL. Images/results belong in TEMP.
"""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        for width in (390, 1440):
            for theme in ('light', 'dark'):
                name = f'{width}-{theme}'
                ctx = browser.new_context(viewport={'width': width, 'height': 950}, color_scheme=theme, extra_http_headers={'Authorization': 'Bearer url-import-test-token'})
                ctx.add_init_script("localStorage.setItem('token','url-import-test-token');localStorage.setItem('theme',%s)" % json.dumps(theme))
                page = ctx.new_page()
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.goto('http://127.0.0.1:4197/knowledge')
                page.get_by_role('link', name='Nhập từ URL', exact=True).click()
                page.get_by_label('URL tài liệu', exact=True).fill('https://docs.python.org/3/tutorial/appetite.html?learning_os_case=' + name)
                page.get_by_role('button', name='Tải bản nháp', exact=True).click()
                # Real worker/queue/network/D1 transitions queued -> fetching -> review.
                expect(page.get_by_role('textbox', name='Nội dung bản nháp', exact=True)).to_be_visible(timeout=60000)
                body = page.get_by_role('textbox', name='Nội dung bản nháp', exact=True).input_value()
                assert 'Python' in body and len(body) > 1000, len(body)
                job_id = page.url.rsplit('/', 1)[-1]
                before = ctx.request.get('http://127.0.0.1:4197/api/knowledge/search?q=Python').json()
                assert not before, 'Unapproved preview became searchable'
                page.get_by_role('textbox', name='Tiêu đề bản nháp', exact=True).fill('Python URL ' + name)
                page.get_by_role('textbox', name='Nội dung bản nháp', exact=True).fill(body + '\n\nReviewed import ' + name)
                expect(page.get_by_role('region', name='Xem trước khi lưu', exact=True)).to_be_visible()
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 1')
                expect(page.locator('.chat__fab')).to_have_count(0)
                page.screenshot(path=str(output.parent / ('preview-' + name + '.png')), full_page=True)
                page.get_by_role('button', name='Xác nhận lưu vào kho', exact=True).click()
                expect(page.get_by_role('link', name='Mở nguồn trong kho', exact=True)).to_be_visible()
                # Approving again is idempotent and returns the same source.
                job = ctx.request.get('http://127.0.0.1:4197/api/knowledge/imports/' + job_id).json()
                again = ctx.request.post('http://127.0.0.1:4197/api/knowledge/imports/' + job_id + '/approve', data={}).json()
                assert again['source_id'] == job['source_id']
                hits = ctx.request.get('http://127.0.0.1:4197/api/knowledge/search?q=Python').json()
                assert any(h['source_id'] == job['source_id'] for h in hits)
                page.get_by_role('link', name='Mở nguồn trong kho', exact=True).click()
                expect(page.get_by_role('heading', name='Python URL ' + name, exact=True)).to_be_visible()
                assert not errors, errors
                # The test only deletes its own records in the separate local DB.
                assert ctx.request.delete('http://127.0.0.1:4197/api/knowledge/sources/' + job['source_id']).ok
                assert ctx.request.delete('http://127.0.0.1:4197/api/knowledge/imports/' + job_id).ok
                rows.append({'viewport': width, 'theme': theme, 'actual_local_queue': True, 'actual_public_HTTPS_fetch': True, 'preview_characters': len(body), 'unapproved_not_searchable': True, 'approval_and_search_verified': True, 'page_errors': errors})
                ctx.close()
        browser.close()
    result = {'passed': True, 'cases': rows, 'fixture_API': False, 'LLM_calls': 0, 'production_learner_writes': 0}
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'passed': True, 'cases': len(rows), 'actual_public_fetches': len(rows), 'LLM_calls': 0}))


if __name__ == '__main__':
    main()
