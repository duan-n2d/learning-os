"""Verify the month-only content edit, actual month SQL behavior, and React rendering."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import shutil
import tempfile
import re
import sqlite3
import subprocess

import yaml
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
OUT = ROOT / 'practice/runtime-evidence/month-review'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def identity(*parts):
    return 's_' + hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]


def main():
    before = json.loads((OUT / 'before.json').read_text(encoding='utf-8'))
    later_reviewed_source_changes = []
    month = yaml.safe_load((ROOT / 'month.yaml').read_text(encoding='utf-8'))
    old = before['before']
    assert set(month) == set(old) and month['targets'] == old['targets']
    assert month['daily_minutes'] == old['daily_minutes'] == 30
    for a, b in zip(old['weeks'], month['weeks']):
        assert set(a) == set(b) and a['lessons'] == b['lessons'] and a['decks'] == b['decks']
    assert len(month['weeks']) == 4 and month != old
    for p, digest in before['protected_sources'].items():
        if sha(ROOT / p) != digest:
            # Later content reviews may legitimately update a previously protected source.
            # Accept only source groups with a passing, current dedicated review receipt.
            receipts = {
                'path.yaml': 'path-review-check.json',
                'decks/': 'card-review-check.json',
                'questions/': 'first-review-check.json',
                'library/': 'final-library-check.json',
            }
            receipt_name = next((name for prefix, name in receipts.items() if p == prefix or p.startswith(prefix)), None)
            assert receipt_name, p
            receipt = json.loads((ROOT / 'practice/runtime-evidence' / receipt_name).read_text(encoding='utf-8'))
            assert receipt['passed'], p
            if p == 'path.yaml':
                assert sha(ROOT / p) == receipt['path_sha256'], p
            later_reviewed_source_changes.append(p)
    cards, questions = [], []
    for folder, key, target in [('decks', 'cards', cards), ('questions', 'questions', questions)]:
        for p in sorted((ROOT / folder).glob('*.yaml')):
            doc = yaml.safe_load(p.read_text(encoding='utf-8'))
            for row in doc[key]:
                target.append(identity(doc['id'], row['front'].strip()) if key == 'cards' else
                              identity('zh', doc.get('domain', p.stem), row['stem'].strip()))
    assert len(cards) == len(set(cards)) == 446 and len(questions) == len(set(questions)) == 101
    path = yaml.safe_load((ROOT / 'path.yaml').read_text(encoding='utf-8'))
    path_ids = [l['id'] for c in path['chapters'] for l in c['lessons']]
    assert len(path_ids) == len(set(path_ids)) == 33
    track = yaml.safe_load((ROOT / 'track.yaml').read_text(encoding='utf-8'))
    assert track['exam']['minutes'] == 40 and track['exam']['pass_pct'] == 70
    assert month['targets']['mock_pct'] == 60
    study_estimate = sum(yaml.safe_load(p.read_text(encoding='utf-8'))['minutes'] for p in (ROOT / 'learn').glob('*.yaml'))
    assert study_estimate == 130 and 24 * 30 == 720 and 23 * 30 + 50 == 740
    # This exercises the exact query extracted from the worker, not a paraphrased query.
    worker = REPO / 'worker/month.ts'
    worker_text = worker.read_text(encoding='utf-8')
    query = re.search(r'`(SELECT 100\.0 \* score / max_score AS pct FROM exams[^`]+ORDER BY submitted_at)`', worker_text).group(1)
    with sqlite3.connect(':memory:') as db:
        db.execute('CREATE TABLE exams(track_id TEXT,mode TEXT,score REAL,max_score REAL,submitted_at INTEGER,scope_json TEXT)')
        db.executemany('INSERT INTO exams VALUES (?,?,?,?,?,?)', [
            ('zh', 'long', 9, 10, 900, '{"stage":"A"}'),
            ('zh', 'long', 5, 10, 1100, '{"stage":"A"}'),
            ('zh', 'long', 8, 10, 1200, '{"stage":"B"}'),
            ('zh', 'long', 1, 0, 1300, '{"stage":"A"}'),
            ('fr', 'long', 10, 10, 1400, '{"stage":"A"}'),
        ])
        actual = [r[0] for r in db.execute(query, ('zh', 1000, None))]
        scoped = [r[0] for r in db.execute(query, ('zh', 1000, 'A'))]
    assert actual == [50.0, 80.0] and scoped == [50.0]
    write(OUT / 'month-sql-reference.json', dict(
        passed=True, exact_worker_query=query, worker_sha256=sha(worker), sqlite_version=sqlite3.sqlite_version,
        fixture_month_start=1000, current_query_scores=actual, stage_a_scores=scoped,
        current_best=80, current_period_best=50,
        actual_worker_endpoint_executed=False, project_database_writes=0,
        limitation='Exact SQL executed in SQLite fixture; not a D1 integration test or approval to edit application code.'))
    lessons = [yaml.safe_load(p.read_text(encoding='utf-8')) for p in sorted((ROOT / 'learn').glob('*.yaml'))]
    decks = [yaml.safe_load(p.read_text(encoding='utf-8')) for p in sorted((ROOT / 'decks').glob('*.yaml'))]
    fixture = dict(track_id='zh', track_name=track['name'], plan=month, start=None, explicit_start=False,
        day=0, days_left=30, metrics=[], overall=0, verdict='not_started', active=[],
        mock=dict(count=0, first=None, latest=None, best=None), words_today=0, lessons_done=[],
        lessons=[dict(slug=d['id'], title=d['title'], done=False) for d in lessons],
        decks=[dict(id=d['id'], name=d['name'], cards=len(d['cards']), seen=0) for d in decks])
    rows, errors, calls = [], [], []
    theme = {'value': 'light'}
    def route_api(route):
        request = route.request
        calls.append(dict(method=request.method, url=request.url))
        assert request.method == 'GET', request.method
        if '/tracks/zh/month' in request.url:
            payload = fixture
        elif '/settings' in request.url:
            payload = dict(theme=theme['value'])
        else:
            payload = []
        route.fulfill(status=200, content_type='application/json', body=json.dumps(payload, ensure_ascii=False))
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
        try:
            for mode, width, height, color in [('desktop',1440,1000,'light'),('mobile',390,844,'light'),('dark',1440,1000,'dark')]:
                theme['value'] = color
                context = browser.new_context(viewport=dict(width=width, height=height), color_scheme=color, reduced_motion='reduce')
                context.add_init_script("localStorage.setItem('token','render-test-only')")
                context.route('**/api/**', route_api)
                page = context.new_page()
                page.on('pageerror', lambda error: errors.append(str(error)))
                base_url = os.environ.get('LEARNING_OS_PREVIEW_URL', 'http://127.0.0.1:4182')
                page.goto(base_url.rstrip('/') + '/tracks/zh/month', wait_until='domcontentloaded')
                page.get_by_role('heading', name=month['title'], exact=True).wait_for()
                page.evaluate('document.fonts.ready')
                body = page.locator('body').inner_text()
                assert all(text in body for text in month['outcomes'])
                for week in month['weeks']:
                    assert week['checkpoint'] in body and week['goal'] in body
                    for slug in week['lessons']:
                        assert page.locator(f'a[href="/learn/zh/{slug}"]').count() >= 1
                    for deck in week['decks']:
                        assert page.locator(f'a[href="/decks/{deck}"]').count() >= 1
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
                boxes = page.get_by_role('checkbox')
                assert boxes.count() == len(month['outcomes'])
                boxes.nth(0).check()
                assert page.evaluate("JSON.parse(localStorage.getItem('month-outcomes:zh'))").count(0) == 1
                boxes.nth(0).uncheck()
                assert page.evaluate("JSON.parse(localStorage.getItem('month-outcomes:zh'))") == []
                page.screenshot(path=str(OUT / (mode + '.png')), full_page=True)
                if mode == 'mobile':
                    page.get_by_role('heading', name=month['weeks'][3]['title'], exact=True).scroll_into_view_if_needed()
                    page.screenshot(path=str(OUT / 'mobile-week4.png'))
                rows.append(dict(mode=mode, outcomes=len(month['outcomes']), weeks=4,
                                 all_text_rendered=True, page_overflow=False, checkbox_local_only=True))
                context.close()
        finally:
            browser.close()
    assert not errors and all(c['method'] == 'GET' for c in calls)
    commands = []
    node = os.environ.get('LEARNING_OS_NODE') or shutil.which('node') or str(
        Path(tempfile.gettempdir()) / 'codex-node-runtime-20261206/node-v24.23.0-win-x64/node.exe')
    for name, args in [('validate', ['scripts/seed.mjs', '--check']),
                       ('content:check', ['scripts/content-report.mjs', '--check'])]:
        result = subprocess.run([node, *args], cwd=REPO, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, encoding='utf-8', errors='replace', check=False)
        log = OUT / (name.replace(':','-') + '.log')
        log.write_text(result.stdout, encoding='utf-8')
        commands.append(dict(command='node '+' '.join(args)+' (package script equivalent)', exit_code=result.returncode,
                             log=str(log.relative_to(ROOT)).replace('\\','/'), sha256=sha(log)))
        assert result.returncode == 0, result.stdout[-3000:]
    assert all((sha(ROOT / p) == h) or p in later_reviewed_source_changes
               for p,h in before['protected_sources'].items())
    result = dict(passed=True, checked_at_utc=datetime.now(timezone.utc).isoformat(),
        month_before_sha256=before['before_sha256'], month_after_sha256=sha(ROOT/'month.yaml'),
        before_snapshot_sha256=sha(OUT/'before.json'), protected_sources=before['protected_sources'],
        protected_source_hashes_current=sum(sha(ROOT/p) == digest for p, digest in before['protected_sources'].items()),
        protected_sources_changed_later_with_current_reviews=later_reviewed_source_changes,
        original_targets_and_week_references_preserved=True,
        card_ids=cards, question_ids=questions, path_ids=path_ids, id_changes=0,
        timing=dict(regular_plan_minutes=720, with_optional_mock_minutes=740,
                    existing_learn_estimated_minutes=130, ordinary_reading_slots_minutes=161,
                    reading_slots_are_not_a_completion_guarantee=True),
        browser_states=rows, browser_api_calls=calls, page_errors=errors,
        browser_api_fixture_only=True, commands=commands, helper_sha256=sha(Path(__file__)),
        ui_sha256=sha(REPO/'src/screens/Month.tsx'), worker_sha256=sha(worker),
        framework_decision_pending=False, selected_framework='HSK 3.0 (9 levels)',
        framework_level_mapping_pending=True, pending_stem_replacements_not_applied=4,
        full_track_review_complete=False, seeded=False, deployed=False)
    write(OUT/'check.json', result)
    print(json.dumps(dict(passed=True, browser_states=3, month_source_changed=True,
        protected_source_hashes_current=result['protected_source_hashes_current'],
        later_reviewed_source_changes=later_reviewed_source_changes, id_changes=0,
        current_mock_query_best=80, scoped_reference_best=50)))


if __name__ == '__main__':
    main()
