"""Bind the remaining existing sources to review notes; do not apply target/content/ID changes."""
import copy
import json
import re
import yaml
from pathlib import Path
from collections import Counter
from record_governance_review import ROOT, E, load, write, sha, identity


def main():
    base = load(E / 'spark-review-ledger.json')
    for key in ['source_sha256', 'report_sha256', 'runtime_helper_sha256', 'spark_execution_receipts_sha256']:
        for path, digest in base[key].items():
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
            old = (old_cards if is_card else old_questions)[(path, number)]
            assert sid == old
            row = dict(path=path, number=number, id=sid, source_row=source, changed=False, accepted_complete=False)
            if is_card:
                row['deck'] = anchor
                cards.append(row)
            else:
                row.update(file=Path(path).stem, file_domain=anchor)
                questions.append(row)
            audit.append(dict(path=path, number=number, old_id=old, current_id=sid))
    assert len(cards) == len({x['id'] for x in cards}) == 211
    assert len(questions) == len({x['id'] for x in questions}) == 131
    runtime = load(E / 'billing-reference.json')
    assert runtime['passed'] and runtime['in_memory_fixture_closed']
    assert not runtime['databricks_system_tables_accessed'] and not runtime['actual_account_cost_measured']
    assert runtime['net_dbu'] == '100' and float(runtime['incorrect_original_only_dbu']) == 120
    assert float(runtime['incorrect_sku_only_price_join_usd']) == 130
    assert float(runtime['correct_fake_dbu_list_cost_usd']) == 56
    for path, digest in runtime['source_sha256'].items():
        assert sha(ROOT / path) == digest
    sources = load(E / 'platform-official-sources.json')
    assert len(sources['rows']) == 8 and all(x['status'] == 200 for x in sources['rows'])
    assert sources['exam_observed']['weights'] == [6, 21, 22, 16, 10, 10, 15]
    checks = load(E / 'platform-checks.json')
    assert checks['passed'] and len(checks['commands']) == 2
    for row in checks['commands']:
        assert row['exit_code'] == 0 and sha(ROOT / row['log']) == row['log_sha256']
    notes = load(ROOT / 'platform-card-notes.json')
    selected_cards = []
    lines = ['# 66 thẻ platform/key-facts — nhận xét chưa áp dụng', '',
             'Giữ nguyên source/IDs; proposed retirement không phải đã archive.', '',
             '| Deck/# | Front | ID | Nhận xét |', '|---|---|---|---|']
    for deck, name, expected in [('dbx-platform-workspace', 'platform', 26), ('dbx-key-facts', 'key_facts', 40)]:
        rows = [x for x in cards if x['deck'] == deck]
        assert len(rows) == len(notes[name]) == expected
        for row, note in zip(rows, notes[name]):
            row['review_note'] = note
            lines.append(f"| {deck} #{row['number']} | {row['source_row']['front']} | `{row['id']}` | {note} |")
        selected_cards += rows
    (ROOT / 'platform-card-review.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    write(E / 'platform-card-review.json', dict(rows=selected_cards, reviewed=66,
          source_edits=0, ids_changed=0, accepted_complete=False))
    retirement = load(ROOT / 'card-retirement-proposals.json')
    assert not retirement['applied'] and not retirement['approval_received'] and len(retirement['rows']) == 24
    lookup = {(x['deck'], x['number']): x for x in cards}
    archives = {(x['archive_deck'], x['archive_number']) for x in retirement['rows']}
    assert len(archives) == 24
    retire_rows = []
    sizes = Counter(x['deck'] for x in cards)
    lines = ['# 24 đề gộp/retire — chưa được duyệt hoặc áp dụng', '',
             'Không xóa source, DB row, ID hoặc SRS history. Cần thiết kế retirement và path/deck trước seed.', '',
             '| Thẻ đề retire (front/ID) | Canonical giữ (deck/#, front/ID) | Lý do |', '|---|---|---|']
    for item in retirement['rows']:
        old = lookup[(item['archive_deck'], item['archive_number'])]
        canonical = [lookup[tuple(key)] for key in item['canonical']]
        assert all((x['deck'], x['number']) not in archives for x in canonical)
        sizes[old['deck']] -= 1
        retire_rows.append(dict(archive=old, canonical=canonical, reason=item['reason'], applied=False, approval_received=False))
        keep = '<br>'.join(f"{x['deck']} #{x['number']}: {x['source_row']['front']} (`{x['id']}`)" for x in canonical)
        lines.append(f"| {old['deck']} #{old['number']}: {old['source_row']['front']} (`{old['id']}`) | {keep} | {item['reason']} |")
    assert sizes['dbx-key-facts'] == 17 and sizes['dbx-platform-workspace'] == 25 and sum(sizes.values()) == 187
    lines += ['', 'Nếu duyệt đủ24: active211→187; key-facts40→17 dưới sàn25. Không thêm8 thẻ filler.',
              'Chuyển deck sẽ đổi ID theo schema hiện tại; cần blueprint/ID decision, không tự thực hiện.',
              'Exact front Repair run: giữ jobs-production#8, đề retire key-facts#33; hiện cả hai source vẫn giữ nguyên.']
    (ROOT / 'card-retirement-review.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    write(E / 'card-retirement-review.json', dict(rows=retire_rows, proposed_retirements=24,
          current_cards=211, active_cards_if_approved=187, deck_sizes_if_approved=dict(sizes),
          deck_minimum_violations_if_approved=['dbx-key-facts'], history_preserving_design_required=True,
          applied=0, seeded=False, deployed=False, fully_duplicate_free=False))
    selected_questions = [dict(x, review_report='platform-cost-lecture-review.md') for x in questions if x['file'] == 'platform']
    assert len(selected_questions) == 23
    blocks = re.split(r'\n## platform Q(\d+)\n', (ROOT / 'platform-question-proposals.md').read_text(encoding='utf-8'))
    proposals = []
    for i in range(1, len(blocks), 2):
        number, body = int(blocks[i]), blocks[i + 1]
        row = next(x for x in selected_questions if x['number'] == number)
        old = row['source_row']
        proposed = copy.deepcopy(old)
        proposed['explanation'] = re.search(r'- Explanation đề xuất: “([^”]+)”', body)[1]
        for match in re.finditer(r'- Option (\d+) đề xuất: “([^”]+)”', body):
            proposed['options'][int(match[1])] = match[2]
        assert all(proposed[k] == old[k] for k in old if k not in ['explanation', 'options'])
        proposals.append(dict(file='platform', number=number, old_id=row['id'], proposed_id=row['id'],
                              old=old, proposed=proposed, changed_fields=[k for k in old if old[k] != proposed[k]],
                              id_change_required=False, approval_received=False, applied=False))
    assert len(proposals) == 16 and sum('options' in x['changed_fields'] for x in proposals) == 2
    write(E / 'platform-question-proposals.json', dict(rows=proposals, source_edits=0,
          ids_changed=0, seeded=False, deployed=False))
    effective = []
    for prefix in ['core-ingestion', 'pipeline', 'governance', 'jobs', 'spark', 'platform']:
        effective.extend(load(E / f'{prefix}-question-proposals.json')['rows'])
    assert len(effective) == len({x['old_id'] for x in effective}) == 84
    assert sum(x['id_change_required'] for x in effective) == 2
    write(E / 'effective-question-proposals.json', dict(rows=effective, pending=84,
          pending_stem_changes=2, applied=0, seeded=False, deployed=False))
    duplicates = copy.deepcopy(load(E / 'spark-semantic-duplicate-pairs.json')['rows'])
    for keep, replace in [(('platform', 5), ('platform', 20)), (('platform', 12), ('platform', 22)),
                          (('governance', 9), ('platform', 16)), (('platform', 3), ('productionizing', 24))]:
        pair = [next(x for x in questions if (x['file'], x['number']) == key) for key in [keep, replace]]
        duplicates.append(dict(canonical=pair[0], proposed_replace=pair[1], replacement_stem_proposed=False,
                               approval_received=False, applied=False))
    assert len(duplicates) == 16
    write(E / 'platform-semantic-duplicate-pairs.json', dict(rows=duplicates,
          scope='Sixteen identified repeated-decision pairs;not proof of exhaustive semantic deduplication',
          replacements_applied=0, fully_duplicate_free=False))
    total = copy.deepcopy(base)
    total['library'] += ['cost-and-cluster-choices', 'exam-overview-and-prep']
    total['question_rows'] += selected_questions
    assert len(total['library']) == len(set(total['library'])) == 12
    assert len(total['question_rows']) == len({x['id'] for x in total['question_rows']}) == 131
    total.update(scope='Existing learn/library/cards/questions first-pass reviewed;path and target/fixes pending',
                 reviewed_library=12, reviewed_cards=211, reviewed_questions=131,
                 pending_question_proposal_count=84, semantic_duplicate_pairs_pending=16,
                 pending_card_retirement_proposals=24, local_billing_sql_fixture_verified=True,
                 actual_account_billing_accessed=False, full_track_review_complete=False, validation=checks,
                 source_card_question_id_audit='platform-id-audit.json')
    for name in ['platform-cost-lecture-review.md', 'platform-question-proposals.md', 'platform-card-notes.json',
                 'platform-card-review.md', 'card-retirement-proposals.json', 'card-retirement-review.md']:
        total['report_sha256'][name] = sha(ROOT / name)
    total['runtime_helper_sha256']['practice/check_billing_reference.py'] = sha(ROOT / 'practice/check_billing_reference.py')
    write(E / 'platform-review-ledger.json', total)
    write(E / 'technical-lecture-review-ledger.json', total)
    write(E / 'platform-id-audit.json', dict(passed=True, baseline='initial-inventory.json', cards_compared=211,
          questions_compared=131, card_id_changes=0, question_id_changes=0,
          card_question_source_hash_changes=0, source_edits_this_batch=0, rows=audit))
    status_path = ROOT / 'lecture-review-validation.json'
    status = load(status_path)
    status.update(status='existing-content-first-pass-read-path-target-dedup-and-knowledge-fixes-pending',
                  platform_first_pass_review=total, full_track_review_complete=False)
    write(status_path, status)
    print(json.dumps(dict(learn=5, library=12, cards=211, questions=131, pending_proposals=84,
                          pending_stems=2, duplicate_pairs_pending=16, pending_card_retirements=24,
                          ids_changed=0, full_track_review_complete=False)))


if __name__ == '__main__':
    main()
