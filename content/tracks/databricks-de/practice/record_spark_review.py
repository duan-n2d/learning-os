"""Bind Spark review notes, actual execution and unchanged teaching identities."""
import copy
import json
import re
from pathlib import Path
import yaml
from record_governance_review import ROOT, E, load, write, sha, identity


def main():
    base = load(E / 'jobs-review-ledger.json')
    for key in ['source_sha256', 'report_sha256', 'runtime_helper_sha256']:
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
            row = dict(path=path, number=number, id=sid, source_row=source,
                       changed=False, accepted_complete=False)
            if is_card:
                row['deck'] = anchor
                cards.append(row)
            else:
                row.update(file=Path(path).stem, file_domain=anchor)
                questions.append(row)
            audit.append(dict(path=path, number=number, old_id=old, current_id=sid))
    assert len(cards) == len({x['id'] for x in cards}) == 211
    assert len(questions) == len({x['id'] for x in questions}) == 131
    runtime = load(E / 'spark-processing-reference.json')
    assert runtime['passed'] and runtime['fixture_directory_removed']
    assert runtime['spark_version'] == '4.3.0'
    assert runtime['article_join_row_counts_inner_left_semi_anti'] == [4, 6, 2, 2]
    assert runtime['explode_counts'] == dict(explode=2, explode_outer=4)
    replay = runtime['foreach_batch_native_restart']
    assert [x['batch_id'] for x in replay['attempts']] == [0, 0]
    assert replay['naive_rows_total'] == [4, 600] and replay['guarded_rows_total'] == [2, 300]
    assert not runtime['databricks_runtime_tested'] and not runtime['delta_streaming_sink_tested']
    for path, digest in runtime['source_sha256'].items():
        assert sha(ROOT / path) == digest
    sources = load(E / 'spark-official-sources.json')
    assert len(sources['rows']) == 6 and all(x['status'] == 200 for x in sources['rows'])
    checks = load(E / 'spark-checks.json')
    assert checks['passed'] and len(checks['commands']) == 2
    for row in checks['commands']:
        assert row['exit_code'] == 0 and sha(ROOT / row['log']) == row['log_sha256']
    selected_cards = [x for x in cards if x['deck'] == 'dbx-spark-processing']
    notes = load(ROOT / 'spark-card-notes.json')['notes']
    assert len(selected_cards) == len(notes) == 31
    lines = ['# 31 thẻ Spark SQL/streaming — review chưa áp dụng', '',
             'Giữ nguồn và ID; native lab chỉ chứng minh các ca được nêu, không toàn bộ DBR/Photon.', '',
             '| # | Front | ID | Nhận xét |', '|---|---|---|---|']
    for row, note in zip(selected_cards, notes):
        row['review_note'] = note
        lines.append(f"| {row['number']} | {row['source_row']['front']} | `{row['id']}` | {note} |")
    (ROOT / 'spark-card-review.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    write(E / 'spark-card-review.json', dict(rows=selected_cards, reviewed=31,
          source_edits=0, ids_changed=0, accepted_complete=False))
    selected_questions = [dict(x, review_report='spark-streaming-lecture-review.md') for x in questions
                          if x['file'] == 'processing' and x['number'] >= 15]
    assert len(selected_questions) == 13
    blocks = re.split(r'\n## processing Q(\d+)\n',
                      (ROOT / 'spark-question-proposals.md').read_text(encoding='utf-8'))
    proposals = []
    for i in range(1, len(blocks), 2):
        number, body = int(blocks[i]), blocks[i + 1]
        row = next(x for x in selected_questions if x['number'] == number)
        old = row['source_row']
        proposed = copy.deepcopy(old)
        proposed['explanation'] = re.search(r'- Explanation đề xuất: “([^”]+)”', body)[1]
        assert old['explanation'] != proposed['explanation']
        assert all(proposed[k] == old[k] for k in old if k != 'explanation')
        proposals.append(dict(file='processing', number=number, old_id=row['id'], proposed_id=row['id'],
                              old=old, proposed=proposed, changed_fields=['explanation'],
                              id_change_required=False, approval_received=False, applied=False))
    assert len(proposals) == 10
    write(E / 'spark-question-proposals.json', dict(rows=proposals, source_edits=0,
          ids_changed=0, seeded=False, deployed=False))
    effective = []
    for prefix in ['core-ingestion', 'pipeline', 'governance', 'jobs', 'spark']:
        effective.extend(load(E / f'{prefix}-question-proposals.json')['rows'])
    assert len(effective) == len({x['old_id'] for x in effective}) == 68
    assert sum(x['id_change_required'] for x in effective) == 2
    write(E / 'effective-question-proposals.json', dict(rows=effective, pending=68,
          pending_stem_changes=2, applied=0, seeded=False, deployed=False))
    duplicates = copy.deepcopy(load(E / 'jobs-semantic-duplicate-pairs.json')['rows'])
    pair = [next(x for x in questions if x['file'] == 'processing' and x['number'] == n) for n in [8, 27]]
    duplicates.append(dict(canonical=pair[0], proposed_replace=pair[1], replacement_stem_proposed=False,
                           approval_received=False, applied=False))
    write(E / 'spark-semantic-duplicate-pairs.json', dict(rows=duplicates,
          scope='Twelve repeated decision pairs in reviewed banks;not a whole-track semantic audit',
          replacements_applied=0, fully_duplicate_free=False))
    total = copy.deepcopy(base)
    total['library'] += ['spark-sql-cheat-sheet', 'structured-streaming-basics']
    total['question_rows'] += selected_questions
    assert len(total['library']) == len(set(total['library'])) == 10
    assert len(total['question_rows']) == len({x['id'] for x in total['question_rows']}) == 108
    total.update(scope='All five learns, ten libraries and four question banks first-pass reviewed;not acceptance',
                 reviewed_library=10, reviewed_cards=145, reviewed_questions=108,
                 pending_question_proposal_count=68, semantic_duplicate_pairs_pending=12,
                 local_spark_sql_verified=True, local_spark_foreach_batch_failure_restart_verified=True,
                 delta_streaming_sink_tested=False, actual_databricks_runtime_verified=False,
                 full_track_review_complete=False, validation=checks,
                 source_card_question_id_audit='spark-id-audit.json')
    for name in ['spark-streaming-lecture-review.md', 'spark-question-proposals.md',
                 'spark-card-notes.json', 'spark-card-review.md']:
        total['report_sha256'][name] = sha(ROOT / name)
    total['runtime_helper_sha256']['practice/check_spark_processing.py'] = sha(ROOT / 'practice/check_spark_processing.py')
    total['spark_execution_receipts_sha256'] = {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in
        [E / 'spark-processing-reference.json', E / 'spark-processing-native.log',
         E / 'spark-processing-initial-serialization-failed.log']}
    write(E / 'spark-review-ledger.json', total)
    write(E / 'technical-lecture-review-ledger.json', total)
    write(E / 'spark-id-audit.json', dict(passed=True, baseline='initial-inventory.json', cards_compared=211,
          questions_compared=131, card_id_changes=0, question_id_changes=0,
          card_question_source_hash_changes=0, source_edits_this_batch=0, rows=audit))
    status_path = ROOT / 'lecture-review-validation.json'
    status = load(status_path)
    status.update(status='existing-learns-ten-libraries-four-banks-first-pass-reviewed-target-and-fixes-pending',
                  spark_first_pass_review=total, full_track_review_complete=False)
    write(status_path, status)
    print(json.dumps(dict(learn=5, steps=38, library=10, cards=145, questions=108,
                          pending_proposals=68, pending_stems=2, duplicate_pairs_pending=12,
                          ids_changed=0, native_spark_restart_verified=True, full_track_review_complete=False)))


if __name__ == '__main__':
    main()
