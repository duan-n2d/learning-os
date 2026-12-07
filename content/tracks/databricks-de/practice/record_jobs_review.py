"""Cumulative first-pass review; no teaching edits, seed, deploy, or target changes."""
import copy
import json
import re
from pathlib import Path
import yaml

from record_governance_review import ROOT, E, load, write, sha, identity


def main():
    base = load(E / 'governance-review-ledger.json')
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
    runtime = load(E / 'bundle-cli-reference.json')
    assert runtime['passed'] and runtime['fixture_directory_removed']
    assert runtime['source_layout_rejected_outside_sync_root']
    assert runtime['corrected_layout_reached_workspace_permission_probe']
    assert runtime['mutations_rejected_by_fixture']
    assert not runtime['successful_bundle_validation']
    assert not runtime['deployed'] and not runtime['real_workspace_contacted'] and not runtime['job_executed']
    for path, digest in runtime['source_sha256'].items():
        assert sha(ROOT / path) == digest
    first = load(E / 'bundle-cli-initial-expectation-failed.json')
    assert not first['passed'] and not first['real_workspace_contacted']
    sources = load(E / 'jobs-official-sources.json')
    assert len(sources['rows']) == 10 and all(x['status'] == 200 for x in sources['rows'])
    checks = load(E / 'jobs-checks.json')
    assert checks['passed'] and len(checks['commands']) == 2
    for row in checks['commands']:
        assert row['exit_code'] == 0 and sha(ROOT / row['log']) == row['log_sha256']
    selected_cards = [x for x in cards if x['deck'] == 'dbx-jobs-production']
    notes = load(ROOT / 'jobs-card-notes.json')['notes']
    assert len(selected_cards) == len(notes) == 27
    lines = ['# 27 thẻ Jobs/CI/CD — nhận xét từng thẻ, chưa sửa', '',
             'Giữ nguyên nguồn và ID; chưa chốt target hoặc nghiệm thu native workspace.', '',
             '| # | Front | ID | Nhận xét |', '|---|---|---|---|']
    for row, note in zip(selected_cards, notes):
        row['review_note'] = note
        lines.append(f"| {row['number']} | {row['source_row']['front']} | `{row['id']}` | {note} |")
    (ROOT / 'jobs-card-review.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    write(E / 'jobs-card-review.json', dict(rows=selected_cards, reviewed=27,
          source_edits=0, ids_changed=0, accepted_complete=False))
    selected_questions = [dict(x, review_report='jobs-cicd-lecture-review.md')
                          for x in questions if x['file'] == 'productionizing']
    assert len(selected_questions) == 31
    blocks = re.split(r'\n## productionizing Q(\d+)\n',
                      (ROOT / 'jobs-question-proposals.md').read_text(encoding='utf-8'))
    proposals = []
    for i in range(1, len(blocks), 2):
        number, body = int(blocks[i]), blocks[i + 1]
        row = next(x for x in selected_questions if x['number'] == number)
        old = row['source_row']
        proposed = copy.deepcopy(old)
        proposed['explanation'] = re.search(r'- Explanation đề xuất: “([^”]+)”', body)[1]
        for match in re.finditer(r'- Option (\d+) đề xuất: “([^”]+)”', body):
            proposed['options'][int(match[1])] = match[2]
        assert proposed != old
        assert all(proposed[k] == old[k] for k in old if k not in ['explanation', 'options'])
        proposals.append(dict(file='productionizing', number=number, old_id=row['id'], proposed_id=row['id'],
                              old=old, proposed=proposed, changed_fields=[k for k in old if old[k] != proposed[k]],
                              id_change_required=False, approval_received=False, applied=False))
    assert len(proposals) == 21 and sum('options' in x['changed_fields'] for x in proposals) == 2
    write(E / 'jobs-question-proposals.json', dict(rows=proposals, source_edits=0,
          ids_changed=0, seeded=False, deployed=False))
    effective = []
    for file in ['core-ingestion', 'pipeline', 'governance', 'jobs']:
        effective.extend(load(E / f'{file}-question-proposals.json')['rows'])
    assert len(effective) == len({x['old_id'] for x in effective}) == 58
    assert sum(x['id_change_required'] for x in effective) == 2
    write(E / 'effective-question-proposals.json', dict(rows=effective, pending=58,
          pending_stem_changes=2, applied=0, seeded=False, deployed=False))
    duplicate_pairs = copy.deepcopy(load(E / 'governance-semantic-duplicate-pairs.json')['rows'])
    for keep, replace in [(('productionizing', 10), ('productionizing', 16)),
                          (('productionizing', 11), ('productionizing', 20)),
                          (('ingestion', 20), ('productionizing', 2))]:
        pair = [next(x for x in questions if (x['file'], x['number']) == key) for key in [keep, replace]]
        duplicate_pairs.append(dict(canonical=pair[0], proposed_replace=pair[1],
                                    replacement_stem_proposed=False, approval_received=False, applied=False))
    assert len(duplicate_pairs) == 11
    write(E / 'jobs-semantic-duplicate-pairs.json', dict(rows=duplicate_pairs,
          scope='Eleven decision pairs in reviewed banks;not a whole-track audit',
          replacements_applied=0, fully_duplicate_free=False))
    path = 'learn/asset-bundles-cicd.yaml'
    doc = yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))
    lesson = dict(slug=doc['id'], path=path, source_sha256=sha(ROOT / path), steps=len(doc['steps']),
                  checks=len(doc['check']), review_report='jobs-cicd-lecture-review.md', accepted_complete=False)
    assert lesson['steps'] == 7 and lesson['checks'] == 3
    total = copy.deepcopy(base)
    total['rows'].append(lesson)
    total['library'] += ['asset-bundles-and-cicd', 'jobs-and-workflows']
    total['question_rows'] += selected_questions
    assert len(total['rows']) == 5 and sum(x['steps'] for x in total['rows']) == 38
    assert len({x['id'] for x in total['question_rows']}) == 95
    total.update(scope='All five existing learns first-pass reviewed;not stage or full-track acceptance',
                 reviewed_lessons=5, reviewed_steps=38, reviewed_checks=16, reviewed_library=8,
                 reviewed_cards=114, reviewed_questions=95, pending_question_proposal_count=58,
                 pending_question_stem_change_count=2, semantic_duplicate_pairs_pending=11,
                 real_cli_loopback_reference_verified=True, successful_bundle_validation=False,
                 actual_jobs_runtime_verified=False, full_track_review_complete=False, validation=checks,
                 source_card_question_id_audit='jobs-id-audit.json')
    for name in ['jobs-cicd-lecture-review.md', 'jobs-question-proposals.md',
                 'jobs-card-notes.json', 'jobs-card-review.md']:
        total['report_sha256'][name] = sha(ROOT / name)
    total['runtime_helper_sha256']['practice/check_bundle_cli_reference.py'] = sha(ROOT / 'practice/check_bundle_cli_reference.py')
    write(E / 'jobs-review-ledger.json', total)
    write(E / 'technical-lecture-review-ledger.json', total)
    write(E / 'jobs-id-audit.json', dict(passed=True, baseline='initial-inventory.json', cards_compared=211,
          questions_compared=131, card_id_changes=0, question_id_changes=0,
          card_question_source_hash_changes=0, source_edits_this_batch=0, rows=audit))
    status_path = ROOT / 'lecture-review-validation.json'
    status = load(status_path)
    status.update(status='all-existing-learns-first-pass-reviewed-target-and-knowledge-fixes-pending',
                  jobs_first_pass_review=total, full_track_review_complete=False)
    write(status_path, status)
    print(json.dumps(dict(learn=5, steps=38, checks=16, library=8, cards=114, questions=95,
                          pending_proposals=58, pending_stems=2, duplicate_pairs_pending=11,
                          ids_changed=0, successful_bundle_validation=False, full_track_review_complete=False)))


if __name__ == '__main__':
    main()
