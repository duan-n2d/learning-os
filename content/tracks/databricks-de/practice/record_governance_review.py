"""Record the governance review without modifying teaching source or identities."""
from pathlib import Path
import copy
import hashlib
import json
import re
import yaml

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / 'practice/runtime-evidence'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def identity(*parts):
    return 's_' + hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]


def main():
    base = load(E / 'pipeline-review-ledger.json')
    for path, digest in base['source_sha256'].items():
        assert sha(ROOT / path) == digest, path
    for path, digest in base['report_sha256'].items():
        assert sha(ROOT / path) == digest, path
    initial = load(E / 'initial-inventory.json')
    old_cards = {(x['path'], x['row']): x['id'] for x in initial['cards']}
    old_questions = {(x['path'], x['row']): x['id'] for x in initial['questions']}
    cards, questions, audit = [], [], []
    for path in base['source_sha256']:
        if not path.startswith(('decks/', 'questions/')):
            continue
        doc = yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))
        is_card = path.startswith('decks/')
        anchor = doc['id'] if is_card else doc.get('domain', Path(path).stem)
        for number, source in enumerate(doc['cards' if is_card else 'questions'], 1):
            sid = identity(anchor, source['front'].strip()) if is_card else identity(
                'databricks-de', anchor, source['stem'].strip())
            old_id = (old_cards if is_card else old_questions)[(path, number)]
            assert sid == old_id
            row = dict(path=path, number=number, id=sid, source_row=source,
                       changed=False, accepted_complete=False)
            if is_card:
                row['deck'] = anchor
                cards.append(row)
            else:
                row.update(file=Path(path).stem, file_domain=anchor)
                questions.append(row)
            audit.append(dict(path=path, number=number, kind='card' if is_card else 'question',
                              old_id=old_id, current_id=sid))
    assert len(cards) == len({x['id'] for x in cards}) == 211
    assert len(questions) == len({x['id'] for x in questions}) == 131
    runtime = load(E / 'delta-constraints.json')
    assert runtime['passed'] and runtime['fixture_directory_removed']
    assert not runtime['actual_unity_catalog_verified'] and not runtime['uc_grants_masks_lineage_sharing_tested']
    for path, digest in runtime['source_sha256'].items():
        assert sha(ROOT / path) == digest
    assert all(runtime[key]['committed_version_unchanged'] for key in
               ['negative_batch', 'null_check', 'nullable_negative', 'required_null'])
    sources = load(E / 'governance-official-sources.json')
    assert len(sources['rows']) == 9 and all(x['status'] == 200 for x in sources['rows'])
    checks = load(E / 'governance-checks.json')
    assert checks['passed']
    for row in checks['commands']:
        assert row['exit_code'] == 0 and sha(ROOT / row['log']) == row['log_sha256']
    selected_cards = [x for x in cards if x['deck'] == 'dbx-unity-catalog']
    notes = load(ROOT / 'governance-card-notes.json')['notes']
    assert len(selected_cards) == len(notes) == 28
    lines = ['# 28 thẻ Unity Catalog — nhận xét từng thẻ, chưa sửa', '',
             'Giữ nguồn/ID; chưa nghiệm thu native UC hoặc chốt target chứng chỉ.', '',
             '| # | Front | ID | Nhận xét |', '|---|---|---|---|']
    for row, note in zip(selected_cards, notes):
        row['review_note'] = note
        lines.append(f"| {row['number']} | {row['source_row']['front']} | `{row['id']}` | {note} |")
    (ROOT / 'governance-card-review.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    write(E / 'governance-card-review.json', dict(rows=selected_cards, reviewed=28,
          source_edits=0, ids_changed=0, accepted_complete=False))
    selected_questions = [dict(x, review_report='governance-lecture-review.md')
                          for x in questions if x['file'] == 'governance']
    assert len(selected_questions) == 24
    blocks = re.split(r'\n## governance Q(\d+)\n',
                      (ROOT / 'governance-question-proposals.md').read_text(encoding='utf-8'))
    proposals = []
    for i in range(1, len(blocks), 2):
        number, body = int(blocks[i]), blocks[i + 1]
        row = next(x for x in selected_questions if x['number'] == number)
        old = row['source_row']
        proposed = copy.deepcopy(old)
        proposed['explanation'] = re.search(r'- Explanation đề xuất: “([^”]+)”', body)[1]
        match = re.search(r'- Stem đề xuất: “([^”]+)”', body)
        if match:
            proposed['stem'] = match[1]
        for match in re.finditer(r'- Option (\d+) đề xuất: “([^”]+)”', body):
            proposed['options'][int(match[1])] = match[2]
        assert all(proposed[k] == old[k] for k in old if k not in ['explanation', 'options', 'stem'])
        proposals.append(dict(file='governance', number=number, old_id=row['id'],
                              proposed_id=identity('databricks-de', row['file_domain'], proposed['stem'].strip()),
                              old=old, proposed=proposed, changed_fields=[k for k in old if old[k] != proposed[k]],
                              id_change_required=old['stem'] != proposed['stem'], approval_received=False, applied=False))
    assert len(proposals) == 12 and sum(x['id_change_required'] for x in proposals) == 1
    assert next(x for x in proposals if x['number'] == 4)['changed_fields'] == ['options', 'explanation']
    write(E / 'governance-question-proposals.json', dict(rows=proposals, source_edits=0,
          ids_changed=0, seeded=False, deployed=False))
    effective = (load(E / 'core-ingestion-question-proposals.json')['rows'] +
                 load(E / 'pipeline-question-proposals.json')['rows'] + proposals)
    assert len(effective) == len({x['old_id'] for x in effective}) == 37
    assert sum(x['id_change_required'] for x in effective) == 2
    for row in effective:
        if row['id_change_required']:
            assert row['proposed_id'] not in {x['id'] for x in questions}
    write(E / 'effective-question-proposals.json', dict(rows=effective, pending=37,
          pending_stem_changes=2, applied=0, seeded=False, deployed=False))
    duplicate_pairs = copy.deepcopy(load(E / 'pipeline-semantic-duplicate-pairs.json')['rows'])
    for keep, replace in [(4, 14), (6, 20), (12, 21), (11, 23)]:
        pair = [next(x for x in selected_questions if x['number'] == n) for n in [keep, replace]]
        duplicate_pairs.append(dict(canonical=pair[0], proposed_replace=pair[1],
                                    replacement_stem_proposed=False, approval_received=False, applied=False))
    write(E / 'governance-semantic-duplicate-pairs.json', dict(rows=duplicate_pairs,
          scope='Eight repeated decision pairs in ingestion/governance;not a whole-track audit',
          replacements_applied=0, fully_duplicate_free=False))
    path = 'learn/unity-catalog-governance.yaml'
    doc = yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))
    lesson = dict(slug=doc['id'], path=path, source_sha256=sha(ROOT / path), steps=len(doc['steps']),
                  checks=len(doc['check']), review_report='governance-lecture-review.md', accepted_complete=False)
    assert lesson['steps'] == 7 and lesson['checks'] == 3
    total = copy.deepcopy(base)
    total['rows'].append(lesson)
    total['library'].append('unity-catalog-essentials')
    total['question_rows'] += selected_questions
    assert len({x['id'] for x in total['question_rows']}) == 64
    total.update(scope='Four target-independent lessons first-pass reviewed;not stage or full-track acceptance',
                 reviewed_lessons=4, reviewed_steps=31, reviewed_checks=13, reviewed_library=6,
                 reviewed_cards=87, reviewed_questions=64, pending_question_proposal_count=37,
                 pending_question_stem_change_count=2, semantic_duplicate_pairs_pending=8,
                 local_delta_constraints_verified=True, actual_unity_catalog_verified=False,
                 full_track_review_complete=False, validation=checks,
                 source_card_question_id_audit='governance-id-audit.json')
    for name in ['governance-lecture-review.md', 'governance-question-proposals.md',
                 'governance-card-notes.json', 'governance-card-review.md']:
        total['report_sha256'][name] = sha(ROOT / name)
    total['runtime_helper_sha256']['practice/check_delta_constraints.py'] = sha(ROOT / 'practice/check_delta_constraints.py')
    write(E / 'governance-review-ledger.json', total)
    write(E / 'technical-lecture-review-ledger.json', total)
    write(E / 'governance-id-audit.json', dict(passed=True, baseline='initial-inventory.json',
          cards_compared=211, questions_compared=131, card_id_changes=0, question_id_changes=0,
          card_question_source_hash_changes=0, source_edits_this_batch=0, rows=audit))
    status_path = ROOT / 'lecture-review-validation.json'
    status = load(status_path)
    status.update(status='four-target-independent-lessons-first-pass-reviewed-target-and-fixes-pending',
                  governance_first_pass_review=total, full_track_review_complete=False)
    write(status_path, status)
    lines = ['# Các stem đề xuất đổi ID — chưa được duyệt', '',
             '| File/câu | ID cũ | ID đề xuất |', '|---|---|---|']
    for row in effective:
        if row['id_change_required']:
            lines.append(f"| {row['file']} Q{row['number']} | `{row['old_id']}` | `{row['proposed_id']}` |")
    (ROOT / 'question-review-id-map.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(json.dumps(dict(learn=4, steps=31, checks=13, library=6, cards=87, questions=64,
                          pending_proposals=37, pending_stems=2, duplicate_pairs_pending=8,
                          ids_changed=0, actual_unity_catalog_verified=False, full_track_review_complete=False)))


if __name__ == '__main__':
    main()
