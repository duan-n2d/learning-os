"""Real local UI + D1/Queue + remote embedding/Vectorize, using original synthetic data.
Run after semantic-native-eval.py cleans its sources, against preview 4197/backend 8794.
Never point this script at production. The disposable evaluation index is required.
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
    cases = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        for width, theme in ((390, 'light'), (1440, 'dark')):
            context = browser.new_context(viewport={'width': width, 'height': 1050}, color_scheme=theme, extra_http_headers={'Authorization': 'Bearer semantic-native-test-token'})
            context.add_init_script("localStorage.setItem('token','semantic-native-test-token');localStorage.setItem('theme',%s)" % json.dumps(theme))
            base = 'http://127.0.0.1:4197/api'
            assert context.request.get(base + '/knowledge').json()['items'] == []
            assert context.request.get(base + '/knowledge/semantic/status').json()['enabled'] is False
            source = context.request.post(base + '/knowledge/sources', data={'title': 'Replay UI ' + str(width), 'body': 'An event handler stores a unique event identifier before acknowledging delivery. Replaying an event with the same identifier does not create a second database row.'}).json()
            page = context.new_page(); errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            try:
                page.goto('http://127.0.0.1:4197/knowledge')
                enable = page.get_by_role('button', name='Bật tìm theo ý nghĩa', exact=True)
                expect(enable).to_be_disabled()
                page.get_by_role('checkbox').first.check()
                enable.click()
                expect(page.get_by_role('button', name='Tắt tìm theo ý nghĩa', exact=True)).to_be_visible()
                # The component polls actual status; no API fixtures or fake vector values.
                expect(page.get_by_text('1/1 nguồn đã lập chỉ mục', exact=False)).to_be_visible(timeout=240000)
                page.get_by_label('Tìm trong nguồn cá nhân').fill('Làm sao chạy lại thông điệp mà không ghi thêm bản sao?')
                with page.expect_response(lambda r: '/knowledge/search?' in r.url and r.status == 200) as response:
                    page.get_by_role('button', name='Tìm', exact=True).click()
                assert any(h['source_id'] == source['id'] for h in response.value.json())
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 1')
                expect(page.locator('.chat__fab')).to_have_count(0)
                page.screenshot(path=str(output.parent / f'semantic-{width}-{theme}.png'), full_page=True)
                with page.expect_response(lambda r: '/knowledge/search?' in r.url and 'mode=keyword' in r.url) as keyword:
                    page.get_by_role('checkbox', name='Chỉ tìm theo từ khóa cho câu hỏi này', exact=True).check()
                assert not any(h['source_id'] == source['id'] for h in keyword.value.json())
                page.get_by_role('button', name='Tắt tìm theo ý nghĩa', exact=True).click()
                expect(page.get_by_role('button', name='Bật tìm theo ý nghĩa', exact=True)).to_be_disabled()
                assert not errors, errors
                cases.append({'width': width, 'theme': theme, 'consent_required': True, 'real_embeddings_and_vectors': True, 'semantic_paraphrase_found': True, 'keyword_only_verified': True, 'disable_verified': True, 'page_errors': errors})
            finally:
                context.request.post(base + '/knowledge/semantic/settings', data={'enabled': False})
                context.request.delete(base + '/knowledge/sources/' + source['id'])
                context.close()
        browser.close()
    result = {'passed': True, 'cases': cases, 'API_fixtures': False, 'production_learner_data_sent': False}
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'passed': True, 'cases': len(cases), 'real_embeddings_and_vectors': True}))


if __name__ == '__main__':
    main()
