"""Check the bounded article release and optionally render its real Library UI.

Requires PyYAML; browser mode additionally requires Playwright and Chromium.
All browser API requests use fixtures. No learner or AI writes are sent.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile

import yaml

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'docs/releases/2026-12-05-feedback.json'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--url')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    files = manifest['source_sha256']
    for name,digest in manifest['ui_source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==digest,name
    for name,digest in manifest['release_evidence_sha256'].items():
        assert hashlib.sha256((MANIFEST.parent/'2026-12-05-feedback-evidence'/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==digest,name
    for name, digest in manifest['support_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n', b'\n')).hexdigest() == digest, name
    assert len(files) == 8
    for name, digest in files.items():
        assert hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n', b'\n')).hexdigest() == digest, name
    evidence = MANIFEST.parent/'2026-12-05-feedback-evidence'
    for phase in manifest['phases']:
        receipt = evidence/(phase['phase']+'-native.json')
        assert hashlib.sha256(receipt.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == phase['native_receipt_sha256']
        native = json.loads(receipt.read_text(encoding='utf-8-sig'))
        assert native['passed']
        for name in phase['articles']:
            assert native['source_sha256'][name.removeprefix('content/tracks/ai-eng/')] == phase['article_original_source_sha256'][name]
        render = evidence/(phase['phase']+'-render.json')
        assert hashlib.sha256(render.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == phase['render_receipt_sha256']
        assert json.loads(render.read_text(encoding='utf-8'))['passed']
    base = manifest['base_commit']
    archive = subprocess.check_output(['git', 'archive', base, 'content'], cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        baseline = {entry.name: tar.extractfile(entry).read() for entry in tar.getmembers() if entry.isfile()}
    # All existing seed input outside these articles remains byte-identical.
    for name, previous in baseline.items():
        if name in files:
            continue
        assert (ROOT/name).read_bytes().replace(b'\r\n',b'\n') == previous.replace(b'\r\n',b'\n'), name
    actual_inputs = {p.relative_to(ROOT).as_posix() for p in (ROOT/'content').rglob('*') if p.is_file()}
    assert actual_inputs == set(baseline) | set(files) | set(manifest['support_sha256'])
    old_articles = {name for name in baseline if '/library/' in name and name.endswith('.md')}
    new_articles = {str(p.relative_to(ROOT)).replace('\\', '/') for p in (ROOT/'content/tracks').glob('*/library/*.md')}
    assert old_articles <= new_articles
    added = sorted(new_articles-old_articles)
    assert added == sorted(name for name in files if name not in old_articles)
    assert len(added) == 6
    result = dict(passed=True, articles_checked=8, card_or_question_source_changes=0,
                  existing_article_ids_removed=0, new_article_ids=[p.split('/')[2]+'/'+Path(p).stem for p in added],
                  full_track_review_complete=False)
    if args.url:
        from playwright.sync_api import sync_playwright
        cases, errors = [], []
        with sync_playwright() as pw:
            executable = os.environ.get('CHROME_PATH')
            if not executable and Path('C:/Program Files/Google/Chrome/Application/chrome.exe').exists():
                executable = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
            browser = pw.chromium.launch(headless=True, **({'executable_path': executable} if executable else {}))
            try:
                for name in sorted(files):
                    _, meta, body = (ROOT/name).read_text(encoding='utf-8').split('---', 2)
                    article_id = 'ai-eng/'+Path(name).stem
                    article = dict(yaml.safe_load(meta), id=article_id, body=body.strip(), track_id='ai-eng',
                                   track_name='AI Engineering', source='seed', read=False, concepts=[], prev=None, next=None)
                    blocks = re.findall(r'^```[^\n]*\n(.*?)^```', body, re.M|re.S)
                    headings = re.findall(r'^## (.+)$', body, re.M)
                    assert len(headings) == len(set(headings))
                    for width, height in [(390,844), (844,390), (1440,1000)]:
                        for theme in ['light', 'dark']:
                            context = browser.new_context(viewport=dict(width=width, height=height), color_scheme=theme, reduced_motion='reduce')
                            context.add_init_script("localStorage.setItem('token','fixture-only')")

                            def api(route):
                                assert route.request.method == 'GET'
                                path = route.request.url.split('/api',1)[1].split('?',1)[0]
                                if path == '/library/'+article_id:
                                    payload = article
                                elif path == '/settings':
                                    payload = dict(theme=theme)
                                else:
                                    assert path in ['/tracks', '/decks'], path
                                    payload = []
                                route.fulfill(status=200, content_type='application/json', body=json.dumps(payload, ensure_ascii=False))

                            context.route('**/api/**', api)
                            page = context.new_page()
                            page.on('pageerror', lambda error: errors.append(str(error)))
                            page.goto(args.url.rstrip('/')+'/library/'+article_id, wait_until='domcontentloaded')
                            page.locator('article.article').wait_for()
                            page.evaluate('()=>document.fonts.ready')
                            assert page.locator('article.article h2').all_text_contents() == headings
                            assert [s.rstrip() for s in page.locator('article.article pre code').all_text_contents()] == [s.rstrip() for s in blocks]
                            assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
                            scrolls = page.locator('article.article pre, article.article table').evaluate_all('''els=>els.map(el=>{
                                const max=el.scrollWidth-el.clientWidth;el.scrollLeft=max;
                                const ok=max<=1||el.scrollLeft>=max-1;el.scrollLeft=0;return ok;
                            })''')
                            assert all(scrolls)
                            cases.append(dict(article=article_id, width=width, height=height, theme=theme, code_blocks=len(blocks)))
                            context.close()
            finally:
                browser.close()
        assert len(cases) == 48 and not errors
        result.update(cases=cases, page_errors=errors, real_api_writes=0, real_ai_requests=0,
                      limits='Fixture API, desktop viewport emulation; no physical-device or assistive-technology assessment.')
    if args.output:
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k != 'cases'}))


if __name__ == '__main__':
    main()
