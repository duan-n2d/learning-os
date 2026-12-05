"""Actual local Worker/D1 + HTTP model fixture; optional real Workers AI check.

Use task-owned Wrangler 8794 with APP_TOKEN=graph-test-token and LOCAL_AI_URL
http://127.0.0.1:8795/v1/chat/completions, LOCAL_AI_MODEL=fixture. Migrate an
isolated local D1 and load tests/fixtures/learning-graph.sql. Built preview on
4197 must proxy /api to 8794. Screenshots/receipts belong in TEMP.
"""
import argparse
import json
import re
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BODY = 'RAG retrieves evidence before generating an answer. Embeddings represent meaning as vectors.'


class Model(BaseHTTPRequestHandler):
    calls = 0
    def log_message(self, *_): pass
    def do_POST(self):
        assert self.path == '/v1/chat/completions'
        data = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        assert data['model'] == 'fixture'
        Model.calls += 1
        if 'Phân loại tài liệu' in data['messages'][0]['content']:
            action = {'concepts': [
                {'concept_id': '', 'title': 'RAG', 'summary': '', 'aliases': [], 'role': 'explains', 'position': 0, 'quote': BODY.split('. ')[0] + '.'},
                {'concept_id': 'ai/embeddings', 'title': 'Embeddings', 'summary': '', 'aliases': [], 'role': 'related', 'position': 0, 'quote': 'Embeddings represent meaning as vectors.'},
            ], 'edges': [{'from': 0, 'to': 1, 'type': 'prerequisite'}]}
        elif any('"tool_result":"get_review_recommendations"' in m['content'] for m in data['messages']):
            action = {'action': 'answer', 'answer': 'Đọc lại nguồn giải thích [L1], rồi tự giải thích bằng lời của bạn. Chưa thay lịch ôn.'}
        else:
            action = {'action': 'get_review_recommendations'}
        body = json.dumps({'choices': [{'message': {'content': json.dumps(action, ensure_ascii=False)}}]}, ensure_ascii=False).encode()
        self.send_response(200); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--native-cloud', action='store_true')
    args = parser.parse_args()
    output = Path(args.output); output.parent.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 8795), Model)
    thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
    base = 'http://127.0.0.1:4197'
    cases = []
    native = None
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
            for width, theme in [(390, 'light'), (1440, 'dark')]:
                ctx = browser.new_context(viewport={'width': width, 'height': 1000}, color_scheme=theme, extra_http_headers={'Authorization': 'Bearer graph-test-token'})
                ctx.add_init_script("localStorage.setItem('token','graph-test-token');localStorage.setItem('theme',%s)" % json.dumps(theme))
                page = ctx.new_page(); errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.on('dialog', lambda dialog: dialog.accept())
                title = f'Original graph fixture {width}'
                existing = ctx.request.get(base + '/api/knowledge').json()['items']
                for item in existing:
                    if item['title'] == title:
                        assert ctx.request.delete(base + '/api/knowledge/sources/' + item['id']).ok
                page.goto(base + '/knowledge/new')
                page.get_by_role('textbox', name='Tiêu đề', exact=True).fill(title)
                page.get_by_role('textbox', name='Nội dung (Markdown hoặc văn bản)', exact=True).fill(BODY + f'\nCase {width}.')
                page.get_by_role('combobox', name='Liên kết lộ trình', exact=True).select_option('ai-eng')
                page.get_by_role('button', name='Lưu nguồn', exact=True).click()
                graph = page.get_by_role('region', name='Liên kết kiến thức', exact=True)
                expect(graph).to_be_visible()
                source_id = page.url.rsplit('/', 1)[-1]
                expect(graph.get_by_role('button', name='Đề xuất liên kết bằng AI', exact=True)).to_be_disabled()
                graph.get_by_role('combobox', name='Phân tích bằng', exact=True).select_option('local')
                graph.get_by_role('button', name='Đề xuất liên kết bằng AI', exact=True).click()
                expect(graph).to_contain_text('Đề xuất chưa được áp dụng', timeout=60000)
                assert 'concept có sẵn' in graph.inner_text()
                graph.get_by_role('combobox', name='Vai trò 1', exact=True).select_option('practices')
                graph.get_by_role('checkbox', name=re.compile('cần biết trước')).check()
                page.screenshot(path=str(output.parent / f'graph-proposal-{width}.png'), full_page=True)
                graph.get_by_role('button', name='Áp dụng các liên kết đã chọn', exact=True).click()
                expect(graph).to_contain_text('Đã áp dụng các liên kết', timeout=15000)
                stored = ctx.request.get(base + '/api/knowledge/sources/' + source_id + '/links').json()
                assert next(l for l in stored['links'] if l['concept_id'] == 'ai/rag')['role'] == 'practices'
                expect(graph.get_by_role('link', name='Evidence manual', exact=True)).to_be_visible()
                expect(graph.get_by_role('link', name='Evidence lab', exact=True)).to_be_visible()
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 1')
                page.screenshot(path=str(output.parent / f'graph-approved-{width}.png'), full_page=True)
                graph.get_by_role('link', name='Retrieval-Augmented Generation', exact=True).click()
                expect(page.get_by_role('heading', name='Retrieval-Augmented Generation', exact=True)).to_be_visible()
                expect(page.get_by_role('link', name=re.compile(re.escape(title)))).to_be_visible()
                page.goto(base + '/library/ai-eng/reading')
                connections = page.get_by_role('region', name='Kết nối với kho và bài học', exact=True)
                expect(connections.get_by_role('link', name=title, exact=True)).to_be_visible()
                connections.get_by_role('link', name='Evidence lab', exact=True).click()
                expect(page.get_by_role('heading', name='Evidence lab', exact=True)).to_be_visible()
                expect(page.get_by_role('region', name='Kết nối với kho và bài học', exact=True).get_by_role('link', name=title, exact=True)).to_be_visible()
                page.goto(base + '/knowledge')
                recommendations = page.get_by_role('region', name='Gợi ý học lại', exact=True)
                expect(recommendations).to_contain_text('Evidence question')
                expect(recommendations.get_by_role('link', name='Evidence manual', exact=True)).to_be_visible()
                page.get_by_role('textbox', name='Câu hỏi', exact=True).fill('RAG: tôi nên học lại phần nào?')
                page.get_by_role('combobox', name='Xử lý bằng', exact=True).select_option('local')
                page.get_by_role('button', name='Hỏi trợ lý', exact=True).click()
                expect(page.get_by_role('heading', name='Nguồn học tập', exact=True)).to_be_visible(timeout=60000)
                expect(page.get_by_role('link', name=re.compile(r'^\[L1\]'))).to_be_visible()
                assert not errors, errors
                cases.append({'viewport': width, 'theme': theme, 'actual_local_D1': True, 'model': 'HTTP fixture', 'review_and_remap': True, 'reverse_concept_link': True, 'review_resources': True, 'agent_L_citations': True, 'page_errors': errors})
                ctx.close()
            browser.close()
        if args.native_cloud:
            def api(path, body):
                request = urllib.request.Request('http://127.0.0.1:8794/api' + path, data=json.dumps(body).encode(), headers={'Authorization': 'Bearer graph-test-token', 'Content-Type': 'application/json'})
                with urllib.request.urlopen(request, timeout=90) as response: return json.load(response)
            source = api('/knowledge/sources', {'title': 'Original synthetic native AI label check', 'body': BODY + '\nNative cloud check only.', 'track_id': 'ai-eng'})
            proposal = api('/knowledge/sources/' + source['id'] + '/links/analyze', {'mode': 'cloud', 'confirm_cloud': True})
            assert proposal['state'] == 'ready' and proposal['provider'] == 'workers', proposal
            assert any(c['id'] == 'ai/rag' for c in proposal['draft']['concepts']), proposal
            native = {'real_Workers_AI': True, 'synthetic_source_only': True, 'proposed_concepts': len(proposal['draft']['concepts']), 'canonical_RAG_found': True, 'unapproved': True}
    finally:
        server.shutdown(); server.server_close()
    result = {'passed': True, 'cases': cases, 'native_cloud': native, 'HTTP_fixture_calls': Model.calls, 'production_writes': 0}
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__': main()
