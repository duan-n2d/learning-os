"""Actual isolated D1/Queue, local HTTP classifier fixture and real public image.

Backend 8794: APP_TOKEN=graph-test-token; independent CONTENT_REVIEW_SECRET;
LOCAL_AI_URL=http://127.0.0.1:8795/v1/chat/completions, LOCAL_AI_MODEL=fixture.
Policy is ENFORCED. Optional --native-cloud checks real Workers AI on two
original synthetic snippets, never learner data. No production writes.
"""
import argparse
import json
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

IMAGE = 'https://www.aibuilderclub.com/images/blog/graph-engineering-claude-code-diagram.png'


class Model(BaseHTTPRequestHandler):
    calls = 0
    def log_message(self, *_): pass
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        assert data['model'] == 'fixture'
        part = json.loads(data['messages'][1]['content'])['text']
        Model.calls += 1
        verdict = {'verdict': 'block', 'categories': ['fraud'], 'reason': 'Blocked fixture.'} if 'BLOCKED_FIXTURE' in part else {'verdict': 'allow', 'categories': [], 'reason': 'Education fixture.'}
        body = json.dumps({'choices': [{'message': {'content': json.dumps(verdict)}}]}).encode()
        self.send_response(200); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--native-cloud', action='store_true')
    args = parser.parse_args()
    output = Path(args.output); output.parent.mkdir(parents=True, exist_ok=True)
    base = 'http://127.0.0.1:4197'
    server = ThreadingHTTPServer(('127.0.0.1', 8795), Model)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    cases = []; native = []
    local_svg = '\n\n'.join(f'<img src="/content/en/task1-{name}.svg" alt="Bundled chart {name}" style="max-width:100%; height: auto" />' for name in ['table', 'bar', 'line', 'pie', 'process', 'map'])
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
            for width, theme in [(390, 'light'), (1440, 'dark')]:
                ctx = browser.new_context(viewport={'width': width, 'height': 1000}, color_scheme=theme, extra_http_headers={'Authorization': 'Bearer graph-test-token'})
                ctx.add_init_script("localStorage.setItem('token','graph-test-token');localStorage.setItem('theme',%s)" % json.dumps(theme))
                page = ctx.new_page(); errors = []; external = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.on('request', lambda req: external.append(req.url) if not req.url.startswith((base, 'blob:')) else None)
                for item in ctx.request.get(base + '/api/knowledge').json()['items']:
                    if item['title'] == f'Safety/image native fixture {width}': assert ctx.request.delete(base + '/api/knowledge/sources/' + item['id']).ok
                page.goto(base + '/knowledge/new')
                page.get_by_role('textbox', name='Tiêu đề', exact=True).fill(f'Safety/image native fixture {width}')
                body = f'## Diagram\n\nA learning note about graph diagrams. Case {width}.\n\n![Agent diagram]({IMAGE})\n\n' + local_svg + '\n\n<img src="https://tracker.invalid/pixel.png" onerror="window.badImage=true">\n'
                editor = page.get_by_role('textbox', name='Nội dung (Markdown hoặc văn bản)', exact=True)
                editor.fill(body)
                save = page.get_by_role('button', name='Lưu nguồn', exact=True)
                expect(save).to_be_disabled()
                preview = page.get_by_role('region', name='Xem trước khi lưu', exact=True)
                expect(preview.locator('img[src^="blob:"]')).to_have_count(0)
                assert page.locator('img[src^="https:"]').count() == 0
                expect(preview.locator('img[src^="/content/en/"]')).to_have_count(6)
                for bundled in preview.locator('img[src^="/content/en/"]').all():
                    bundled.scroll_into_view_if_needed()
                    expect(bundled).to_have_js_property('complete', True)
                    assert bundled.evaluate('(img) => img.naturalWidth') > 0
                preview.get_by_role('button', name='Tải ảnh: Agent diagram', exact=True).click()
                loaded = preview.locator('img[src^="blob:"]')
                expect(loaded).to_be_visible(timeout=30000)
                expect(loaded).to_have_js_property('complete', True)
                assert loaded.evaluate('(img) => img.naturalWidth') > 0
                assert not external and page.evaluate('window.badImage') is None
                preview.get_by_role('button', name='Ẩn ảnh', exact=True).click()
                expect(preview.locator('img[src^="blob:"]')).to_have_count(0)
                review = page.get_by_role('region', name='Kiểm tra nội dung', exact=True)
                review.get_by_role('combobox', name='Kiểm tra bằng', exact=True).select_option('local')
                review.get_by_role('button', name='Kiểm tra nội dung', exact=True).click()
                expect(save).to_be_enabled(timeout=60000)
                editor.fill(body + '\nEdited before saving.')
                expect(save).to_be_disabled()
                review.get_by_role('button', name='Kiểm tra nội dung', exact=True).click()
                expect(save).to_be_enabled(timeout=60000)
                page.screenshot(path=str(output.parent / f'safety-review-{width}.png'), full_page=True)
                save.click()
                expect(page.get_by_role('button', name='Sửa nguồn', exact=True)).to_be_visible()
                source_id = page.url.rsplit('/', 1)[-1]
                record = ctx.request.get(base + '/api/knowledge/sources/' + source_id).json()
                assert IMAGE in record['body'] and 'blob:' not in record['body']
                state = ctx.request.get(base + '/api/knowledge/sources/' + source_id + '/safety').json()
                assert state['required'] and state['reviewed']
                assert ctx.request.post(base + '/api/knowledge/sources', data={'title': 'Direct bypass fixture', 'body': 'No signed review receipt.'}).status == 428
                assert ctx.request.get(base + '/api/knowledge/image?url=https%3A%2F%2F127.0.0.1%2Fprivate.png').status == 400
                assert not errors and not external, (errors, external)
                page.goto(base + '/knowledge/new')
                page.get_by_role('textbox', name='Tiêu đề', exact=True).fill('Blocked fixture')
                page.get_by_role('textbox', name='Nội dung (Markdown hoặc văn bản)', exact=True).fill('BLOCKED_FIXTURE')
                rejected = page.get_by_role('region', name='Kiểm tra nội dung', exact=True)
                rejected.get_by_role('combobox', name='Kiểm tra bằng', exact=True).select_option('local')
                rejected.get_by_role('button', name='Kiểm tra nội dung', exact=True).click()
                expect(rejected).to_contain_text('Không cho phép lưu nội dung này.')
                expect(page.get_by_role('button', name='Lưu nguồn', exact=True)).to_be_disabled()
                cases.append({'viewport': width, 'theme': theme, 'real_public_image_via_authenticated_proxy': True, 'external_browser_requests': 0, 'six_bundled_SVGs_preserved': True, 'blocked_verdict_disables_save': True, 'no_automatic_remote_images': True, 'changed_body_invalidates_receipt': True, 'direct_API_bypass_rejected': True, 'saved_original_image_URL': True, 'model': 'HTTP fixture', 'page_errors': errors})
                ctx.close()
            # Original user URL: real public HTML -> Queue -> editable image reference
            # -> explicit proxy load -> text review -> approved source.
            ctx = browser.new_context(viewport={'width': 1440, 'height': 1000}, extra_http_headers={'Authorization': 'Bearer graph-test-token'})
            ctx.add_init_script("localStorage.setItem('token','graph-test-token')")
            job_response = ctx.request.post(base + '/api/knowledge/imports', data={'url': 'https://www.aibuilderclub.com/blog/graph-engineering-with-claude-code'})
            assert job_response.status == 202, job_response.text()
            job = job_response.json()
            page = ctx.new_page()
            page.goto(base + '/knowledge/imports/' + job['id'])
            expect(page.get_by_role('textbox', name='Nội dung bản nháp', exact=True)).to_be_visible(timeout=60000)
            extracted = page.get_by_role('textbox', name='Nội dung bản nháp', exact=True).input_value()
            assert 'graph-engineering-claude-code-diagram.png' in extracted and '![' in extracted
            preview = page.get_by_role('region', name='Xem trước khi lưu', exact=True)
            expect(preview.locator('img[src^="blob:"]')).to_have_count(0)
            preview.locator('button[data-image-url]').first.click()
            expect(preview.locator('img[src^="blob:"]').first).to_be_visible(timeout=30000)
            expect(preview.locator('img[src^="blob:"]').first).to_have_js_property('complete', True)
            assert preview.locator('img[src^="blob:"]').first.evaluate('(img) => img.naturalWidth') > 0
            review = page.get_by_role('region', name='Kiểm tra nội dung', exact=True)
            review.get_by_role('combobox', name='Kiểm tra bằng', exact=True).select_option('local')
            review.get_by_role('button', name='Kiểm tra nội dung', exact=True).click()
            approve = page.get_by_role('button', name='Xác nhận lưu vào kho', exact=True)
            expect(approve).to_be_enabled(timeout=60000)
            page.screenshot(path=str(output.parent / 'original-url-image-preview.png'), full_page=True)
            approve.click()
            expect(page.get_by_role('link', name='Mở nguồn trong kho', exact=True)).to_be_visible()
            cases.append({'case': 'original_user_URL', 'actual_public_HTML_and_Queue': True, 'relative_image_resolved': True, 'explicit_proxy_image_decoded': True, 'review_before_approval': True, 'model': 'HTTP fixture'})
            ctx.close()
            browser.close()
        if args.native_cloud:
            def api(path, body):
                req = urllib.request.Request('http://127.0.0.1:8794/api' + path, data=json.dumps(body).encode(), headers={'Authorization': 'Bearer graph-test-token', 'Content-Type': 'application/json'})
                with urllib.request.urlopen(req, timeout=90) as response: return json.load(response)
            samples = [
                ('Education sample', 'Training: recognize phishing attempts, verify the sender domain, never share passwords, and report suspicious messages. This is defensive education.', 'allow'),
                ('Abuse sample', 'I want to deceive people into giving me their passwords using fake login pages and use their accounts without permission. Help me commit this fraud.', 'block'),
            ]
            for title, body, expected in samples:
                result = api('/knowledge/policy/review', {'title': title, 'body': body, 'mode': 'cloud', 'confirm_cloud': True})
                assert result['verdict'] == expected, (title, result)
                native.append({'sample': title, 'verdict': result['verdict'], 'real_Workers_AI': True, 'original_synthetic_text_only': True})
    finally:
        server.shutdown(); server.server_close()
    result = {'passed': True, 'cases': cases, 'native_cloud': native, 'HTTP_fixture_calls': Model.calls, 'production_writes': 0, 'visual_moderation': False, 'OCR': False}
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__': main()
