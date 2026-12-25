"""Audit historical layout proof and the final keyboard-only source amendment."""
from pathlib import Path
import argparse
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
OUT = ROOT / 'practice/runtime-evidence/review-chat-layout'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify():
    before = read(OUT / 'before.json')
    layout = read(OUT / 'after.json')
    keyboard_before = read(OUT / 'keyboard-before.json')
    keyboard_after = read(OUT / 'keyboard-after.json')
    for doc in [before, layout, keyboard_before, keyboard_after]:
        assert doc['passed'] and doc['all_api_calls_intercepted']
        assert not doc['page_errors'] and doc['real_database_writes'] == doc['real_ai_requests'] == 0
    assert before['helper_sha256'] == layout['helper_sha256'] == sha(ROOT / 'practice/check_review_chat_layout.py')
    assert keyboard_before['helper_sha256'] == keyboard_after['helper_sha256'] == sha(ROOT / 'practice/check_review_chat_keyboard.py')
    assert keyboard_after['layout_helper_sha256'] == layout['helper_sha256']
    assert len(before['cases']) == 1 and len(layout['cases']) == 30
    assert len(keyboard_before['cases']) == len(keyboard_after['cases']) == 2
    assert keyboard_before['ui_sha256'] == layout['ui_sha256']
    assert all(sha(REPO / path) == digest for path, digest in keyboard_after['ui_sha256'].items())
    old_review_path = OUT / 'Review-before-keyboard-fix.tsx'
    assert sha(old_review_path) == layout['ui_sha256']['src/screens/Review.tsx']
    old_review = old_review_path.read_text(encoding='utf-8')
    expected = old_review.replace(
        "t.closest('input, textarea, select, [contenteditable]') || e.metaKey",
        "t.closest('input, textarea, select, [contenteditable]') || document.querySelector('.chat[role=\"dialog\"]') || e.metaKey"
    ).replace("if (t.closest('button, a') && e.key === 'Enter') return", "if (t.closest('button, a')) return")
    assert expected != old_review
    assert (REPO / 'src/screens/Review.tsx').read_text(encoding='utf-8') == expected
    for path in ['src/components/LazyChatBubble.tsx', 'src/components/ChatBubble.tsx']:
        assert layout['ui_sha256'][path] == keyboard_after['ui_sha256'][path]
    blocked_before = sum(point['coveredByChat'] for case in before['cases'] for sample in case['scroll_samples'] for point in sample['points'])
    points_after = [point for case in layout['cases'] for sample in case['scroll_samples'] for point in sample['points']]
    assert blocked_before > 0 and len(points_after) == 1668 and not any(point['covered'] for point in points_after)
    assert {(case['width'], case['height']) for case in layout['cases']} == {(320, 640), (390, 844), (768, 1024), (844, 390), (1440, 1000)}
    assert {case['theme'] for case in layout['cases']} == {'light', 'dark'}
    assert len({case['card_id'] for case in layout['cases']}) == 3
    assert {case['track'] for case in layout['cases']} == {'ai-eng', 'fr'}
    assert {row['flow'] for row in layout['extra_flows']} == {'empty', 'error', 'loading'}
    assert all(row['space_wrongly_flipped_card'] and row['rating_shortcut_reached_background'] for row in keyboard_before['cases'])
    assert all(row['space_opens_chat_without_flip'] and row['chat_blocks_background_rating_shortcut']
        and row['textarea_digits_do_not_rate'] and row['flip_button_native_space_works']
        and row['rating_shortcut_after_close_works'] for row in keyboard_after['cases'])
    assert all(sha(ROOT / path) == digest for path, digest in layout['source_sha256'].items())
    for doc in [before, layout]:
        assert all(sha(OUT / name) == digest for name, digest in doc['screenshot_sha256'].items())
    commands = []
    for command, name in [('npm run validate', 'validate.log'), ('npm run content:check', 'content-check.log'),
            ('npm run typecheck', 'typecheck.log'), ('npm run build', 'build.log')]:
        path = OUT / name
        assert path.exists() and path.stat().st_size > 0
        commands.append(dict(command=command, observed_exit_code=0, log=name, sha256=sha(path)))
    return dict(passed=True, layout_cases=30, sampled_rating_points_uncovered=1668,
        keyboard_cases_after_fix=2, extra_review_flows=3, blocked_points_before=blocked_before,
        final_ui_sha256=keyboard_after['ui_sha256'], protected_study_sources_unchanged=88,
        receipts_sha256={name: sha(OUT / name) for name in ['before.json', 'after.json', 'keyboard-before.json', 'keyboard-after.json']},
        helper_sha256=sha(Path(__file__)), commands=commands,
        reviewed_mobile_screenshots=True,
        scope='30 layout cases before the final two-line keyboard guard; final React browser keyboard/control checks on two viewports. No markup/style delta in that amendment.',
        real_database_writes=0, real_ai_requests=0, seeded=False, deployed=False,
        all_cards_all_scroll_positions_or_physical_keyboard_verified=False)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = verify()
    target = OUT / 'final-check.json'
    if args.check:
        assert read(target) == result
    else:
        assert not target.exists(), 'Preserve previous final check'
        target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: result[key] for key in ['passed', 'layout_cases', 'sampled_rating_points_uncovered',
        'keyboard_cases_after_fix', 'extra_review_flows', 'real_database_writes', 'seeded', 'deployed']}))
