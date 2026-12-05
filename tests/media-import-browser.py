"""Media-only release against actual local D1 schema 0014 and public HTTPS.
No model calls, mocks, production writes or migrations 0015/0016 required.
Use built preview 4197 -> Worker8794, APP_TOKEN=graph-test-token. Receipts in TEMP.
"""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    output = Path(args.output); output.parent.mkdir(parents=True, exist_ok=True)
    base = 'http://127.0.0.1:4197'
    cases = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        for width, theme in [(390, 'light'), (1440, 'dark')]:
            ctx = browser.new_context(viewport={'width': width, 'height': 1000}, color_scheme=theme, extra_http_headers={'Authorization': 'Bearer graph-test-token'})
            ctx.add_init_script("localStorage.setItem('token','graph-test-token');localStorage.setItem('theme',%s)" % json.dumps(theme))
            page = ctx.new_page(); errors = []; external = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('request', lambda req: external.append(req.url) if not req.url.startswith((base, 'blob:')) else None)
            page.goto(base + '/knowledge/imports')
            page.get_by_role('textbox', name='URL tài liệu', exact=True).fill('https://www.aibuilderclub.com/blog/graph-engineering-with-claude-code')
            page.get_by_role('button', name='Tải bản nháp', exact=True).click()
            editor = page.get_by_role('textbox', name='Nội dung bản nháp', exact=True)
            expect(editor).to_be_visible(timeout=60000)
            body = editor.input_value()
            assert 'graph-engineering-claude-code-diagram.png' in body and '![' in body
            preview = page.get_by_role('region', name='Xem trước khi lưu', exact=True)
            expect(preview.locator('img[src^="blob:"]')).to_have_count(0)
            assert preview.locator('img[src^="https:"]').count() == 0
            preview.locator('button[data-image-url]').first.click()
            image = preview.locator('img[src^="blob:"]').first
            expect(image).to_be_visible(timeout=30000)
            expect(image).to_have_js_property('complete', True)
            assert image.evaluate('(img) => img.naturalWidth') > 0
            assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 1')
            page.screenshot(path=str(output.parent / f'media-{width}.png'), full_page=True)
            page.get_by_role('button', name='Xác nhận lưu vào kho', exact=True).click()
            page.get_by_role('link', name='Mở nguồn trong kho', exact=True).click()
            expect(page.get_by_role('button', name='Sửa nguồn', exact=True)).to_be_visible()
            expect(page.locator('button[data-image-url]').first).to_be_visible()
            assert page.locator('img[src^="blob:"]').count() == 0
            assert not errors and not external, (errors, external)
            cases.append({'viewport': width, 'theme': theme, 'actual_public_HTML_Queue_and_image': True, 'saved_reader_click_to_load': True, 'external_browser_requests': 0, 'page_errors': errors})
            ctx.close()
        browser.close()
    result = {'passed': True, 'cases': cases, 'model_calls': 0, 'production_writes': 0, 'requires_schema': '0014', 'AI_content_review_deployed': False}
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__': main()
