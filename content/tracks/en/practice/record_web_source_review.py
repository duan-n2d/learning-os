"""Record bounded web-content observations; keep direct HTTP evidence and teaching source intact."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import re
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/2026-12-04-web-source-review'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def identity(*parts):
    return 's_' + hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]


def current_source():
    files = [ROOT / 'track.yaml', ROOT / 'path.yaml']
    for folder, extension in [('decks', '*.yaml'), ('questions', '*.yaml'), ('learn', '*.yaml'), ('library', '*.md')]:
        files += sorted((ROOT / folder).glob(extension))
    hashes = {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in files}
    cards, questions = [], []
    for folder, target in [('decks', cards), ('questions', questions)]:
        for path in sorted((ROOT / folder).glob('*.yaml')):
            doc = yaml.safe_load(path.read_text(encoding='utf-8-sig'))
            for number, row in enumerate(doc['cards' if folder == 'decks' else 'questions'], 1):
                sid = identity(doc['id'], row['front'].strip()) if folder == 'decks' else identity(
                    'en', doc.get('domain', path.stem), row['stem'].strip())
                target.append(dict(path=str(path.relative_to(ROOT)).replace('\\', '/'), number=number, id=sid))
    return dict(source_sha256=hashes, cards=cards, questions=questions)


def main():
    before = current_source()
    assert len(before['cards']) == 562 and len(before['questions']) == 295
    assert len({x['id'] for x in before['cards']}) == 562
    assert len({x['id'] for x in before['questions']}) == 295
    assert any(x['id'] == 's_f842602ff68d6580' for x in before['questions'])
    observation_path = ROOT / 'source-content-observations.json'
    observations = json.loads(observation_path.read_text(encoding='utf-8'))
    old_path = ROOT / 'practice/runtime-evidence/2026-12-04-source-recheck/source-links.json'
    old_hash = sha(old_path)
    previous = json.loads(old_path.read_text(encoding='utf-8'))
    unconfirmed = {x['url'] for x in previous['unconfirmed']}
    assert previous['total'] == 30 and previous['http_200'] == 15 and len(unconfirmed) == 15
    assert len(observations['rows']) == 15
    assert {x['url'] for x in observations['rows']} == unconfirmed
    assert sum(x['readable'] for x in observations['rows']) == 10
    for row in observations['rows']:
        assert row['readable'] == bool(row['verified_scope'])
        for path in row['local_files']:
            assert path in before['source_sha256'], path
        row['current_source_references'] = [path for path in before['source_sha256']
                                           if row['url'] in (ROOT / path).read_text(encoding='utf-8-sig')]
        assert row['current_source_references'], row['url']
    path = yaml.safe_load((ROOT / 'path.yaml').read_text(encoding='utf-8-sig'))
    assert sum(len(ch['lessons']) for ch in path['chapters']) == 54
    assert len(list((ROOT / 'library').glob('*.md'))) == 29
    assert len(list((ROOT / 'learn').glob('*.yaml'))) == 12
    after = current_source()
    assert before == after and old_hash == sha(old_path)
    OUT.mkdir(parents=True, exist_ok=True)
    write(OUT / 'source-id-audit.json', dict(
        passed=True, baseline='Current source at start of this report-only run;not original pre-project IDs',
        cards_compared=562, questions_compared=295, card_id_changes=0, question_id_changes=0,
        source_file_changes=0, source_sha256=before['source_sha256'], rows=before,
        writing_replacement_not_applied=True, seeded=False, deployed=False))
    result = dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),
                  scope='Bounded manual web-content observations, not a direct HTTP/browser/media/proficiency test',
                  previous_direct_probe=dict(total=30, http_200=15, unconfirmed=15,
                                             path=str(old_path.relative_to(ROOT)).replace('\\', '/'), sha256=old_hash),
                  web_targets=15, web_readable=10, web_unreadable=5,
                  observations_sha256=sha(observation_path), rows=observations['rows'],
                  helper_sha256=sha(Path(__file__)), report_sha256=sha(ROOT / 'source-content-review.md'),
                  source_edits=0, ids_changed=0, complete_source_claim_verification=False,
                  full_track_review_complete=False, seeded=False, deployed=False)
    write(OUT / 'content-review.json', result)
    status_path = ROOT / 'lecture-review-validation.json'
    status = json.loads(status_path.read_text(encoding='utf-8'))
    status.update(latest_source_content_review=dict(date='2026-12-04', web_targets=15, web_readable=10,
                  web_unreadable=5, direct_get_status_updated=False, previous_direct_get_http_200=15,
                  evidence='practice/runtime-evidence/2026-12-04-web-source-review/content-review.json',
                  scope='Selected claim/content review only;not all assertions or direct HTTP confirmation'),
                  full_track_review_complete=False)
    write(status_path, status)
    print(json.dumps(dict(web_readable=10, web_unreadable=5, last_direct_http_200=15,
                          original_writing_still_pending=True, source_edits=0, ids_changed=0,
                          full_track_review_complete=False)))


if __name__ == '__main__':
    main()
