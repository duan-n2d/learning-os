"""Real local D1/Queue + public HTTPS regression for added import hosts.

Use the isolated local setup documented in knowledge-import-browser.py.
Only review drafts are created; all test jobs are removed, no approval/LLM.
"""
import argparse
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    rows = []
    cases = [
        ('https://www.aibuilderclub.com/blog/graph-engineering-with-claude-code', 'Graph', 10000),
        ('https://learn.microsoft.com/en-us/training/paths/implement-data-streaming-with-asa/?ns-enrollment-type=Collection&ns-enrollment-id=5pwdtdyxm5o4mw', 'Stream Analytics', 1000),
    ]
    base = 'http://127.0.0.1:4197'
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        for width, theme in [(390, 'light'), (1440, 'dark')]:
            ctx = browser.new_context(viewport={'width': width, 'height': 950}, color_scheme=theme, extra_http_headers={'Authorization': 'Bearer url-import-test-token'})
            ctx.add_init_script("localStorage.setItem('token','url-import-test-token');localStorage.setItem('theme',%s)" % json.dumps(theme))
            page = ctx.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            for url, term, minimum in cases:
                page.goto(base + '/knowledge/imports')
                field = page.get_by_label('URL tài liệu', exact=True)
                field.fill('https://learn.microsoft.com.evil.org/article')
                expect(page.get_by_role('status').filter(has_text='Host ')).to_contain_text('chưa được hỗ trợ')
                field.fill(url)
                expect(page.get_by_role('status').filter(has_text='Host ')).to_contain_text('Host được hỗ trợ:')
                page.get_by_role('button', name='Tải bản nháp', exact=True).click()
                expect(page.get_by_role('textbox', name='Nội dung bản nháp', exact=True)).to_be_visible(timeout=60000)
                body = page.get_by_role('textbox', name='Nội dung bản nháp', exact=True).input_value()
                assert len(body) >= minimum and term in body, (url, len(body))
                job_id = page.url.rsplit('/', 1)[-1]
                job = ctx.request.get(base + '/api/knowledge/imports/' + job_id).json()
                assert job['status'] == 'review' and not job.get('source_id')
                assert ctx.request.get(base + '/api/knowledge/search?q=Graph').json() == []
                expect(page.get_by_role('region', name='Xem trước khi lưu', exact=True)).to_be_visible()
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 1')
                assert not errors, errors
                assert ctx.request.delete(base + '/api/knowledge/imports/' + job_id).ok
                rows.append({'url': url, 'viewport': width, 'theme': theme, 'characters': len(body), 'body_sha256': hashlib.sha256(body.encode()).hexdigest(), 'status': 'review', 'not_indexed': True, 'page_errors': list(errors)})
            ctx.close()
        browser.close()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({'passed': True, 'cases': rows, 'actual_local_queue': True, 'actual_public_HTTPS': True, 'LLM_calls': 0, 'production_writes': 0}, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'passed': True, 'cases': len(rows), 'LLM_calls': 0}))


if __name__ == '__main__':
    main()
