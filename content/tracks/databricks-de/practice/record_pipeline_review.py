"""Bind the second, target-independent review to unchanged source and receipts."""
from pathlib import Path
import copy
import hashlib
import json
import re

import yaml

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / 'practice/runtime-evidence'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def identity(*parts):
    return 's_' + hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]


def main():
    base = load(E / 'core-ingestion-review-ledger.json')
    for path, digest in base['source_sha256'].items():
        assert sha(ROOT / path) == digest, path
    initial = load(E / 'initial-inventory.json')
    old_cards = {(x['path'], x['row']): x['id'] for x in initial['cards']}
    old_questions = {(x['path'], x['row']): x['id'] for x in initial['questions']}
    cards, questions = [], []
    for path in base['source_sha256']:
        if not path.startswith(('decks/', 'questions/')):
            continue
        doc = yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))
        is_card = path.startswith('decks/')
        anchor = doc['id'] if is_card else doc.get('domain', Path(path).stem)
        for number, row in enumerate(doc['cards' if is_card else 'questions'], 1):
            sid = identity(anchor, row['front'].strip()) if is_card else identity(
                'databricks-de', anchor, row['stem'].strip())
            assert sid == (old_cards if is_card else old_questions)[(path, number)]
            entry = dict(path=path, number=number, id=sid, source_row=row,
                         changed=False, accepted_complete=False)
            if is_card:
                entry['deck'] = anchor
                cards.append(entry)
            else:
                entry.update(file=Path(path).stem, file_domain=anchor)
                questions.append(entry)
    assert len(cards) == len({x['id'] for x in cards}) == 211
    assert len(questions) == len({x['id'] for x in questions}) == 131
    snippets = load(E / 'pipeline-snippet-inspection.json')
    assert snippets['passed'] and not snippets['actual_lakeflow_execution']
    for path, digest in snippets['source_sha256'].items():
        assert sha(ROOT / path) == digest
    sources = load(E / 'pipeline-official-sources.json')
    assert len(sources['rows']) == 7 and all(r['status'] == 200 for r in sources['rows'])
    checks = load(E / 'pipeline-checks.json')
    assert checks['passed'] and len(checks['commands']) == 2
    for row in checks['commands']:
        assert row['exit_code'] == 0 and sha(ROOT / row['log']) == row['log_sha256']

    selected_cards = [x for x in cards if x['deck'] == 'dbx-ingestion-pipelines']
    notes = load(ROOT / 'pipeline-card-notes.json')['notes']
    assert len(selected_cards) == len(notes) == 29
    lines = ['# 29 thẻ ingestion/pipelines — review chưa áp dụng', '',
             'Giữ nguyên front/back/example/tags/ID nguồn; nhận xét không phải nghiệm thu.', '',
             '| # | Front | ID | Nhận xét |', '|---|---|---|---|']
    for row, note in zip(selected_cards, notes):
        row['review_note'] = note
        lines.append(f"| {row['number']} | {row['source_row']['front']} | `{row['id']}` | {note} |")
    (ROOT / 'pipeline-card-review.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    write(E / 'pipeline-card-review.json', dict(reviewed=29, rows=selected_cards,
          source_edits=0, ids_changed=0, accepted_complete=False))
    selected_questions = [dict(x, review_report='pipeline-lecture-review.md')
                          for x in questions if x['file'] == 'ingestion' and x['number'] >= 14]
    assert len(selected_questions) == 13
    blocks = re.split(r'\n## ingestion Q(\d+)\n',
                      (ROOT / 'pipeline-question-proposals.md').read_text(encoding='utf-8'))
    proposals = []
    for i in range(1, len(blocks), 2):
        number, body = int(blocks[i]), blocks[i + 1]
        row = next(x for x in selected_questions if x['number'] == number)
        proposed = copy.deepcopy(row['source_row'])
        proposed['explanation'] = re.search(r'- Explanation đề xuất: “([^”]+)”', body)[1]
        assert proposed != row['source_row']
        assert all(proposed[k] == row['source_row'][k] for k in proposed if k != 'explanation')
        proposals.append(dict(file='ingestion', number=number, old_id=row['id'],
                              proposed_id=row['id'], old=row['source_row'], proposed=proposed,
                              changed_fields=['explanation'], id_change_required=False,
                              approval_received=False, applied=False))
    assert len(proposals) == 11
    write(E / 'pipeline-question-proposals.json', dict(rows=proposals, source_edits=0,
          ids_changed=0, seeded=False, deployed=False))
    old_proposals = load(E / 'core-ingestion-question-proposals.json')['rows']
    effective = old_proposals + proposals
    assert len(effective) == len({x['old_id'] for x in effective}) == 25
    assert sum(x['id_change_required'] for x in effective) == 1
    write(E / 'effective-question-proposals.json', dict(rows=effective, pending=25,
          pending_stem_changes=1, applied=0, seeded=False, deployed=False))
    duplicate_pairs = []
    for keep, replace in [(2, 17), (7, 15), (6, 24), (9, 26)]:
        pair = [next(x for x in questions if x['file'] == 'ingestion' and x['number'] == n)
                for n in [keep, replace]]
        duplicate_pairs.append(dict(canonical=pair[0], proposed_replace=pair[1],
                                    replacement_stem_proposed=False, approval_received=False,
                                    applied=False))
    write(E / 'pipeline-semantic-duplicate-pairs.json', dict(rows=duplicate_pairs,
          scope='Four repeated decision pairs in ingestion;not a whole-track semantic audit',
          replacements_applied=0, fully_duplicate_free=False))

    path = 'learn/lakeflow-pipelines-expectations.yaml'
    doc = yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))
    lesson = dict(slug=doc['id'], path=path, source_sha256=sha(ROOT / path),
                  steps=len(doc['steps']), checks=len(doc['check']),
                  review_report='pipeline-lecture-review.md', accepted_complete=False)
    assert lesson['steps'] == 7 and lesson['checks'] == 3
    total = copy.deepcopy(base)
    total['scope'] = 'Three target-independent lessons first-pass reviewed;not stage or full-track acceptance'
    total['rows'].append(lesson)
    total['library'].append('lakeflow-declarative-pipelines')
    total['question_rows'] += selected_questions
    assert len({x['id'] for x in total['question_rows']}) == 40
    total.update(reviewed_lessons=3, reviewed_steps=24, reviewed_checks=10, reviewed_library=5,
                 reviewed_cards=59, reviewed_questions=40, pending_question_proposal_count=25,
                 pending_question_stem_change_count=1, pipeline_snippet_inspection_verified=True,
                 actual_lakeflow_runtime_verified=False, semantic_duplicate_pairs_pending=4,
                 fully_duplicate_free=False, validation=checks,
                 source_card_question_id_audit='pipeline-id-audit.json')
    for name in ['pipeline-lecture-review.md', 'pipeline-question-proposals.md',
                 'pipeline-card-notes.json', 'pipeline-card-review.md']:
        total['report_sha256'][name] = sha(ROOT / name)
    total['runtime_helper_sha256']['practice/check_pipeline_snippets.py'] = sha(
        ROOT / 'practice/check_pipeline_snippets.py')
    write(E / 'pipeline-review-ledger.json', total)
    write(E / 'technical-lecture-review-ledger.json', total)
    write(E / 'pipeline-id-audit.json', dict(passed=True, baseline='initial-inventory.json',
          cards_compared=211, questions_compared=131, card_id_changes=0,
          question_id_changes=0, card_question_source_hash_changes=0,
          source_edits_this_batch=0, source_sha256=total['source_sha256']))
    status_path = ROOT / 'lecture-review-validation.json'
    status = load(status_path)
    status.update(status='three-target-independent-lessons-first-pass-reviewed-target-and-fixes-pending',
                  pipeline_first_pass_review=total, full_track_review_complete=False)
    write(status_path, status)
    print(json.dumps(dict(learn=3, steps=24, checks=10, library=5, cards=59, questions=40,
                          pending_proposals=25, pending_stems=1, duplicate_pairs_pending=4,
                          ids_changed=0, actual_lakeflow_runtime_verified=False,
                          full_track_review_complete=False)))


if __name__ == '__main__':
    main()
