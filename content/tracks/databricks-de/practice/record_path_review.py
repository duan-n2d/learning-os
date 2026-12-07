"""Record all existing path guides and current worker evidence without applying a blueprint."""
import copy
import json
import re
import yaml
from pathlib import Path
from record_governance_review import ROOT, E, load, write, sha, identity

REPO = ROOT.parents[2]


def main():
    base = load(E / 'platform-review-ledger.json')
    for key in ['source_sha256', 'report_sha256', 'runtime_helper_sha256', 'spark_execution_receipts_sha256']:
        for path, digest in base[key].items():
            assert sha(ROOT / path) == digest, path
    initial = load(E / 'initial-inventory.json')
    path = yaml.safe_load((ROOT / 'path.yaml').read_text(encoding='utf-8'))
    original_path_ids = [slug for ch in initial['chapters'] for slug in ch['lessons']]
    current_path_ids = [l['id'] for ch in path['chapters'] for l in ch['lessons']]
    assert original_path_ids == current_path_ids and len(set(current_path_ids)) == 19
    original_path_hash = next(x['sha256'] for x in initial['files'] if x['path'] == 'path.yaml')
    assert sha(ROOT / 'path.yaml') == original_path_hash
    report = (ROOT / 'path-lecture-review.md').read_text(encoding='utf-8')
    notes = {}
    for line in report.splitlines():
        match = re.match(r'\| ([a-z0-9-]+) \| (.+) \|$', line)
        if match:
            notes[match[1]] = match[2]
    rows = []
    for chapter in path['chapters']:
        for lesson in chapter['lessons']:
            assert lesson['id'] in notes, lesson['id']
            rows.append(dict(chapter=chapter['id'], id=lesson['id'], source_row=lesson,
                             review_note=notes[lesson['id']], changed=False, accepted_complete=False))
    assert len(rows) == len(notes) == 19
    assert sum(x['source_row']['minutes'] for x in rows) == 475
    links = load(E / 'path-link-audit.json')
    assert links['passed'] and links['path_sha256'] == original_path_hash and not links['unresolved']
    assert links['external_unique'] == 40 and all(r['status'] == 200 for r in links['external_rows'])
    assert links['internal_resource_count'] == 15 and links['guide_learn_link_count'] == 0
    assert links['missing_path_domains'] == ['troubleshooting'] and not links['checkpoint_ids']
    assert links['deck_counts'] == {'dbx-key-facts': 19}
    exam = load(E / 'path-exam-check.json')
    assert exam['passed'] and exam['real_database_writes'] == 0 and not exam['browser_verified']
    for p, digest in exam['source_sha256'].items():
        assert sha(ROOT / p) == digest
    for p, field in [('worker/exam.ts', 'worker_sha256'), ('worker/util.ts', 'util_sha256'), ('worker/plan.ts', 'plan_sha256')]:
        assert sha(REPO / p) == exam[field]
    for p, digest in exam['ui_source_sha256'].items():
        assert sha(REPO / p) == digest
    assert len(exam['short_tests']) == 19 and all(x['selected'] == 10 and x['time_limit_s'] is None for x in exam['short_tests'])
    assert len(exam['mapped_lessons']) == 19 and all(x['learn_id'] is None for x in exam['mapped_lessons'])
    assert exam['positive_guide_link_control'] == 'databricks-de/delta-transaction-log'
    assert exam['history_priority_verified'] and exam['invalid_domain_status'] == 400
    assert len(exam['mocks']) == 2
    expected = dict(platform=3, ingestion=9, transformation=10, jobs=7, cicd=5, troubleshooting=4, governance=7)
    for mock in exam['mocks']:
        assert len(mock['ids']) == len(set(mock['ids'])) == 45
        assert mock['time_limit_s'] == 5400 and mock['pass_pct'] == 70 and mock['counts'] == expected
    checks = load(E / 'path-checks.json')
    assert checks['passed'] and len(checks['commands']) == 2
    for row in checks['commands']:
        assert row['exit_code'] == 0 and sha(ROOT / row['log']) == row['log_sha256']
    audit_rows = []
    for kind, key in [('card', 'cards'), ('question', 'questions')]:
        for old in initial[key]:
            doc = yaml.safe_load((ROOT / old['path']).read_text(encoding='utf-8'))
            row = doc[key][old['row'] - 1]
            sid = identity(doc['id'], row['front'].strip()) if kind == 'card' else identity(
                'databricks-de', doc.get('domain', Path(old['path']).stem), row['stem'].strip())
            assert sid == old['id']
            audit_rows.append(dict(kind=kind, path=old['path'], number=old['row'], old_id=old['id'], current_id=sid))
    assert len(audit_rows) == 342
    audit = dict(passed=True, baseline='initial-inventory.json', cards_compared=211, questions_compared=131,
                 path_lessons_compared=19, card_id_changes=0, question_id_changes=0, path_id_changes=0,
                 source_edits_this_batch=0, rows=audit_rows,
                 path_ids_before=original_path_ids, path_ids_after=current_path_ids)
    write(E / 'path-id-audit.json', audit)
    total = copy.deepcopy(base)
    total.update(scope='All existing source learns/libraries/cards/questions/path guides first-pass reviewed;target and fixes pending',
                 path_guide_rows=rows, reviewed_path_guides=19, path_study_minutes=475,
                 all_existing_source_categories_first_pass_reviewed=True,
                 actual_worker_exam_source_fixture_verified=True, actual_worker_to_lesson_fixture_verified=True,
                 browser_path_workflow_verified=False, path_domains_without_lesson=['troubleshooting'],
                 path_learn_links=0, path_checkpoint_ids=[], source_card_question_id_audit='path-id-audit.json',
                 validation=checks, full_track_review_complete=False)
    total['report_sha256']['path-lecture-review.md'] = sha(ROOT / 'path-lecture-review.md')
    for p in ['practice/check_path_exam.mjs', 'practice/check_path_links.py']:
        total['runtime_helper_sha256'][p] = sha(ROOT / p)
    total['path_execution_receipts_sha256'] = {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p)
        for p in [E / 'path-exam-check.json', E / 'path-link-audit.json']}
    write(E / 'path-review-ledger.json', total)
    write(E / 'technical-lecture-review-ledger.json', total)
    status_path = ROOT / 'lecture-review-validation.json'
    status = load(status_path)
    status.update(status='all-existing-source-first-pass-reviewed-target-blueprint-dedup-knowledge-fixes-pending',
                  path_first_pass_review=total, full_track_review_complete=False)
    write(status_path, status)
    print(json.dumps(dict(learn=5, library=12, cards=211, questions=131, path_guides=19,
                          source_edits=0, ids_changed=0, source_linked_learns=0,
                          native_worker_fixture_verified=True, full_track_review_complete=False)))


if __name__ == '__main__':
    main()
