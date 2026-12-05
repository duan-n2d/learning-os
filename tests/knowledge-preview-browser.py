"""Built UI regression; every API call is intercepted, including on production.

Tests preview rendering, no autosave/AI, raw Markdown preservation and saved-reader
parity. API responses are fixtures, not a backend or model evaluation.
"""
import argparse
import json
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, expect

SAMPLE = '## Retry example\n\n- First item\n- Second item\n\n| Attempt | Result |\n| --- | --- |\n| 1 | Retry |\n\n```python\nif ready:\n    commit()\n```\n\n**Important** [Docs](https://docs.python.org)\n\n<script>window.previewUnsafe = true</script>\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='http://127.0.0.1:4197')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    assert args.base in ['http://127.0.0.1:4197', 'https://learning-os.pescfc5.workers.dev']
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    cases = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        for width, theme in [(390, 'light'), (1440, 'dark')]:
            for mode in ['new-file', 'edit', 'url-draft']:
                source = {'id': 'ks_1111111111111111', 'title': 'Preview example', 'body': SAMPLE, 'revision': 1, 'url': None, 'track_id': None, 'created_at': 1, 'updated_at': 1}
                job = {'id': 'ki_2222222222222222', 'url': 'https://docs.python.org/3/', 'final_url': None, 'track_id': None, 'status': 'review', 'title': source['title'], 'body': SAMPLE, 'error': None, 'attempts': 1, 'source_id': None, 'created_at': 1, 'updated_at': 1}
                mutations, unexpected, errors = [], [], []
                ctx = browser.new_context(viewport={'width': width, 'height': 950}, color_scheme=theme)
                ctx.add_init_script("localStorage.setItem('token','fixture-only');localStorage.setItem('theme',%s)" % json.dumps(theme))
                def intercept(route):
                    req = route.request
                    path = urlparse(req.url).path.removeprefix('/api')
                    if req.method != 'GET':
                        if path not in ['/knowledge/sources', '/knowledge/sources/' + source['id'], '/knowledge/imports/' + job['id'] + '/approve']:
                            unexpected.append((req.method, path)); route.abort(); return
                        mutations.append(req.post_data_json)
                        source.update(title=req.post_data_json['title'], body=req.post_data_json['body'], revision=2)
                        job.update(status='saved', source_id=source['id'])
                        value = job if path.endswith('/approve') else source
                    elif path == '/settings': value = {'theme': theme}
                    elif path == '/tracks': value = []
                    elif path == '/concepts': value = []
                    elif path == '/brain/status': value = {'local_configured': False}
                    elif path == '/knowledge/policy': value = {'required': False}
                    elif path == '/knowledge/sources/' + source['id'] + '/safety': value = {'required': False, 'reviewed': True, 'revision': source['revision']}
                    elif path == '/knowledge/sources/' + source['id'] + '/links': value = {'revision': source['revision'], 'proposal': None, 'links': []}
                    elif path == '/knowledge/sources/' + source['id'] + '/related': value = []
                    elif path == '/knowledge/sources/' + source['id']: value = source
                    elif path == '/knowledge/sources/' + source['id'] + '/revisions': value = []
                    elif path == '/knowledge/imports/' + job['id']: value = job
                    else: unexpected.append((req.method, path)); route.abort(); return
                    route.fulfill(status=200, content_type='application/json', body=json.dumps(value))
                ctx.route('**/api/**', intercept)
                page = ctx.new_page()
                page.on('pageerror', lambda error: errors.append(str(error)))
                route = '/knowledge/new' if mode == 'new-file' else '/knowledge/' + source['id'] if mode == 'edit' else '/knowledge/imports/' + job['id']
                page.goto(args.base + route)
                if mode == 'edit': page.get_by_role('button', name='Sửa nguồn', exact=True).click()
                preview = page.get_by_role('region', name='Xem trước khi lưu', exact=True)
                expect(preview).to_be_visible()
                if mode == 'new-file':
                    expect(preview).to_contain_text('Nhập nội dung hoặc chọn file')
                    page.get_by_label('Nhập file văn bản', exact=True).set_input_files({'name': 'example.md', 'mimeType': 'text/markdown', 'buffer': SAMPLE.encode()})
                editor = page.get_by_role('textbox', name='Nội dung bản nháp' if mode == 'url-draft' else 'Nội dung (Markdown hoặc văn bản)', exact=True)
                expect(editor).to_have_value(SAMPLE)
                changed = SAMPLE + '\n### Updated before save\n\nFresh text.\n'
                editor.fill(changed)
                expect(preview.get_by_role('heading', name='Updated before save', exact=True)).to_be_visible()
                expect(preview.locator('table td').first).to_have_text('1')
                assert '    commit()' in preview.locator('pre code').inner_text()
                assert preview.locator('script').count() == 0
                assert page.evaluate('window.previewUnsafe') is None
                assert not mutations, 'Preview must not autosave'
                before = preview.locator('.prose').inner_html()
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 1')
                preview.get_by_text('Cách định dạng nội dung', exact=True).click()
                expect(preview).to_contain_text('không cần YAML')
                assert not mutations
                page.screenshot(path=str(output.parent / f'preview-{mode}-{width}.png'), full_page=True)
                page.get_by_role('button', name='Xác nhận lưu vào kho' if mode == 'url-draft' else 'Lưu nguồn', exact=True).click()
                if mode == 'url-draft':
                    page.get_by_role('link', name='Mở nguồn trong kho', exact=True).click()
                expect(page.get_by_role('button', name='Sửa nguồn', exact=True)).to_be_visible()
                assert len(mutations) == 1 and mutations[0]['body'] == changed
                assert page.locator('main .prose').inner_html() == before
                assert not errors and not unexpected, (errors, unexpected)
                cases.append({'mode': mode, 'viewport': width, 'theme': theme, 'no_autosave': True, 'raw_Markdown_preserved': True, 'saved_render_matches_preview': True, 'page_errors': errors})
                ctx.close()
        browser.close()
    result = {'passed': True, 'cases': cases, 'API_fixture': True, 'real_model_calls': 0, 'production_writes': 0}
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'passed': True, 'cases': len(cases), 'production_writes': 0}))


if __name__ == '__main__':
    main()
