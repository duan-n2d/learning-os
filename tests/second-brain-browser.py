"""Built SPA + actual local Wrangler/D1; LLM served by an explicit HTTP fixture.

Start Wrangler with APP_TOKEN=second-brain-test-token,
LOCAL_AI_URL=http://127.0.0.1:8795/v1/chat/completions and LOCAL_AI_MODEL=fixture.
Use a separate --persist-to directory; never run this against production.
"""
import argparse
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


class Model(BaseHTTPRequestHandler):
    calls = 0

    def log_message(self, *_):
        pass

    def do_POST(self):
        assert self.path == '/v1/chat/completions'
        data = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        assert data['model'] == 'fixture'
        Model.calls += 1
        if any('"tool_result":"get_learning_progress"' in m['content'] for m in data['messages']):
            action = {'action': 'answer', 'answer': 'Checkpoint và commit có thể tạo replay [K1].\n\nBài tập đề xuất: mô phỏng retry; chưa lưu vào lịch học.'}
        else:
            action = {'action': 'get_learning_progress'}
        body = json.dumps({'choices': [{'message': {'content': json.dumps(action, ensure_ascii=False)}}]}, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--base', default='http://127.0.0.1:4197')
    p.add_argument('--output', required=True)
    args = p.parse_args()
    assert args.base in ('http://127.0.0.1:4197', 'http://localhost:4197'), 'Only the task-owned local preview is allowed'
    server = ThreadingHTTPServer(('127.0.0.1', 8795), Model)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    records = []
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
            for width in (360, 390, 768, 1440):
                for theme in ('light', 'dark'):
                    name = f'{width}-{theme}'
                    ctx = browser.new_context(viewport={'width': width, 'height': 950}, color_scheme=theme, extra_http_headers={'Authorization': 'Bearer second-brain-test-token'})
                    ctx.add_init_script("localStorage.setItem('token','second-brain-test-token');localStorage.setItem('theme',%s)" % json.dumps(theme))
                    page = ctx.new_page()
                    errors = []
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    page.goto(args.base + '/library')
                    page.get_by_role('link', name='Kho kiến thức cá nhân', exact=True).click()
                    page.get_by_role('link', name='Thêm kiến thức', exact=True).click()
                    page.get_by_label('Tiêu đề', exact=True).fill('Kafka ' + name)
                    text = '# Kafka checkpoint\n\nCommit trước checkpoint có thể tạo replay. Mẫu kiểm thử ' + name
                    page.get_by_label('Nhập file văn bản').set_input_files({'name': 'kafka.md', 'mimeType': 'text/markdown', 'buffer': text.encode()})
                    page.get_by_label('URL tham khảo (không bắt buộc)').fill('https://example.org/kafka')
                    page.get_by_role('button', name='Lưu nguồn', exact=True).click()
                    expect(page.get_by_role('button', name='Sửa nguồn', exact=True)).to_be_visible()
                    source_id = page.url.rsplit('/', 1)[-1]
                    expect(page.get_by_role('heading', name='Kafka ' + name, exact=True)).to_be_visible()
                    page.get_by_role('link', name='Về kho kiến thức', exact=True).click()
                    page.get_by_label('Tìm trong nguồn cá nhân').fill('checkpoint')
                    page.get_by_role('button', name='Tìm', exact=True).click()
                    expect(page.get_by_role('region', name='Kết quả tìm kiếm').get_by_role('link').first).to_be_visible()
                    page.get_by_label('Câu hỏi', exact=True).fill('Kafka checkpoint ' + name)
                    page.get_by_label('Xử lý bằng').select_option('local')
                    page.get_by_role('button', name='Hỏi trợ lý', exact=True).click()
                    expect(page.get_by_text('Bài tập đề xuất:', exact=False)).to_be_visible(timeout=30000)
                    page.get_by_text('Các bước đã thực hiện', exact=True).click()
                    expect(page.get_by_text('Xem tiến độ học tập:', exact=False)).to_be_visible()
                    expect(page.locator('.chat__fab')).to_have_count(0)
                    assert len(errors) == 0, errors
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), 'Horizontal overflow'
                    page.screenshot(path=str(output.parent / (name + '.png')), full_page=True)
                    # Editing updates search, while the old revision is still readable.
                    page.goto(args.base + '/knowledge/' + source_id)
                    page.get_by_role('button', name='Sửa nguồn', exact=True).click()
                    page.get_by_label('Nội dung (Markdown hoặc văn bản)').fill('Nội dung phiên bản hai: idempotency ' + name)
                    page.get_by_role('button', name='Lưu nguồn', exact=True).click()
                    expect(page.get_by_text('Phiên bản 2', exact=True)).to_be_visible()
                    page.goto(args.base + '/knowledge/' + source_id + '?revision=1')
                    expect(page.get_by_role('heading', name='Kafka checkpoint', exact=True)).to_be_visible()
                    expect(page.get_by_role('button', name='Sửa nguồn', exact=True)).to_have_count(0)
                    page.get_by_role('link', name='Mở bản hiện tại').click()
                    page.on('dialog', lambda dialog: dialog.accept())
                    page.get_by_role('button', name='Xóa nguồn', exact=True).click()
                    expect(page.get_by_role('heading', name='Kho kiến thức', exact=True)).to_be_visible()
                    response = ctx.request.get(args.base + '/api/knowledge/search?q=' + name)
                    assert response.ok
                    assert not any(h['source_id'] == source_id for h in response.json())
                    # Run evidence persists independently and can be removed explicitly.
                    runs = ctx.request.get(args.base + '/api/brain/runs').json()
                    for run in runs:
                        if run['question'] == 'Kafka checkpoint ' + name:
                            assert ctx.request.delete(args.base + '/api/brain/runs/' + run['id']).ok
                    records.append({'viewport': width, 'theme': theme, 'real_worker_d1': True, 'model': 'local HTTP fixture', 'source_create_edit_history_delete': True, 'file_import_search_agent': True, 'console_errors': errors})
                    ctx.close()
            browser.close()
        assert Model.calls == 2 * len(records), Model.calls
        output.write_text(json.dumps({'passed': True, 'cases': records, 'model_HTTP_calls': Model.calls, 'cloud_inference_calls': 0}, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps({'passed': True, 'browser_cases': len(records), 'model_fixture_HTTP_calls': Model.calls, 'cloud_inference_calls': 0}))
    finally:
        server.shutdown()


if __name__ == '__main__':
    main()
