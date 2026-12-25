"""Bind the first DP-600 technical-review batch to sources,notes and local Spark evidence."""
from pathlib import Path
import copy
import hashlib
import json
import re
import yaml

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((E / name).read_text(encoding='utf-8'))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def identity(*parts):
    return 's_' + hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]


def main():
    initial = read('initial-inventory.json')
    allowed = {x['path']: x['after_sha256'] for x in read('diagram-geometry-amendments.json')['rows']}
    for name in ['presentation-amendment.json', 'xmla-inline-wrap-amendment.json']:
        row = read(name)
        allowed[row['path']] = row['after_sha256']
    hashes = {}
    cards, questions = [], []
    all_card_ids, all_question_ids = [], []
    identity_rows = []
    for row in initial['source_files']:
        path = row['path']
        hashes[path] = sha(R / path)
        assert hashes[path] == allowed.get(path, row['sha256']), path
        if not path.startswith(('decks/', 'questions/')):
            continue
        old, new = yaml.safe_load(row['text']), yaml.safe_load((R / path).read_text(encoding='utf-8'))
        assert old == new
        if path.startswith('decks/'):
            before = [identity(old['id'], x['front'].strip()) for x in old['cards']]
            after = [identity(new['id'], x['front'].strip()) for x in new['cards']]
            all_card_ids.extend(after)
            if new['id'] in ['dp600-onelake-workspaces', 'dp600-pipelines-notebooks']:
                cards.extend(dict(deck=new['id'], path=path, number=n, id=identity(new['id'], c['front'].strip()), source_row=c)
                    for n, c in enumerate(new['cards'], 1))
        else:
            before = [identity('dp600', old['domain'], x['stem'].strip()) for x in old['questions']]
            after = [identity('dp600', new['domain'], x['stem'].strip()) for x in new['questions']]
            all_question_ids.extend(after)
            if path in ['questions/prepare-1.yaml', 'questions/prepare-2.yaml']:
                questions.extend(dict(file=Path(path).stem, path=path, file_domain=new['domain'], number=n,
                    id=identity('dp600', new['domain'], q['stem'].strip()), source_row=q) for n, q in enumerate(new['questions'], 1))
        assert before == after
        identity_rows.append(dict(path=path, before=before, after=after, source_content_unchanged=True))
    assert len(all_card_ids) == 291 and len(all_question_ids) == 148
    assert len(cards) == 51 and len(questions) == 36
    write(E / 'foundation-ingestion-id-audit.json', dict(passed=True, baseline='initial-inventory.json',
        cards_compared=291, questions_compared=148, card_id_changes=0, question_id_changes=0,
        source_card_question_changes=0, rows=identity_rows))

    spark = read('pyspark-ingestion-check.json')
    assert spark['passed'] and spark['spark_stopped'] and spark['fixture_directory_removed']
    assert spark['source_edits'] == spark['ids_changed'] == spark['project_database_writes'] == 0
    assert spark['expected_total'] == '19.00' and spark['invalid_join_total'] == '31.00'
    assert spark['validated_dimension_totals'] == {'VN': '17.00', 'Unknown': '2.00'}
    assert spark['quarantine_order_ids'] == ['O2', 'O4', 'O6', 'O7']
    assert set(spark['drop_duplicates_two_input_orders']) == {'10.00', '12.00'}
    assert not spark['delta_writer_or_merge_tested'] and not spark['fabric_tsql_tested']
    for path, digest in spark['source_sha256'].items():
        assert hashes[path] == digest
    invoked = read('pyspark-ingestion-invocation.json')
    assert invoked['exit_code'] == 0 and sha(R / invoked['log']) == invoked['log_sha256']
    checks = read('foundation-ingestion-checks.json')
    assert checks['passed'] and len(checks['commands']) == 2
    for row in checks['commands']:
        assert row['exit_code'] == 0 and sha(R / row['log']) == row['log_sha256']
    sources = read('foundation-ingestion-official-sources.json')
    assert len(sources['rows']) == 14 and all(x['status'] == 200 for x in sources['rows'])

    md = (R / 'foundation-ingestion-card-review.md').read_text(encoding='utf-8')
    parts = re.split(r'\n## (dp600-onelake-workspaces|dp600-pipelines-notebooks)[^\n]*\n', md)
    notes = {}
    for i in range(1, len(parts), 2):
        for line in parts[i + 1].splitlines():
            match = re.match(r'\| (\d+) \| ([^|]+) \| (.+) \|$', line)
            if match:
                notes[(parts[i], int(match[1]))] = (match[2].strip(), match[3].strip())
    assert len(notes) == 51
    for card in cards:
        front, note = notes[(card['deck'], card['number'])]
        assert front == card['source_row']['front']
        card.update(review_note=note, changed=False, accepted_complete=False)
    write(E / 'foundation-ingestion-card-review.json', dict(scope='51 source cards read with individual pending findings;not accepted decks',
        source_sha256={c['path']: hashes[c['path']] for c in cards}, rows=cards, reviewed=51,
        source_edits=0, ids_changed=0, accepted_complete=False))

    text = (R / 'foundation-ingestion-question-proposals.md').read_text(encoding='utf-8')
    parts = re.split(r'\n## (prepare-[12]) Q(\d+)\n', text)
    proposals = []
    for i in range(1, len(parts), 3):
        name, number, block = parts[i], int(parts[i + 1]), parts[i + 2]
        current = next(x for x in questions if x['file'] == name and x['number'] == number)
        old = current['source_row']
        proposed = copy.deepcopy(old)
        proposed['explanation'] = re.search(r'- Explanation đề xuất: “([^”]+)”', block)[1]
        stem = re.search(r'- Stem đề xuất: “([^”]+)”', block)
        if stem:
            proposed['stem'] = stem[1]
        answer = re.search(r'- Answer đề xuất: (\[[^\n]+\])', block)
        if answer:
            proposed['answer'] = json.loads(answer[1])
        assert all(old[k] == proposed[k] for k in old if k not in ['stem', 'answer', 'explanation'])
        proposals.append(dict(file=name, number=number, old_id=current['id'],
            proposed_id=identity('dp600', current['file_domain'], proposed['stem'].strip()), old=old, proposed=proposed,
            changed_fields=[k for k in old if old[k] != proposed[k]], id_change_required=old['stem'] != proposed['stem'],
            approval_received=False, applied=False))
    assert len(proposals) == 13 and sum(x['id_change_required'] for x in proposals) == 2
    write(E / 'foundation-ingestion-question-proposals.json', dict(scope='13 pending question proposals;two stems require approval',
        source_sha256={q['path']: hashes[q['path']] for q in questions}, rows=proposals,
        source_edits=0, ids_changed=0, seeded=False, deployed=False))

    learn_rows = []
    for slug in ['fabric-architecture-onelake', 'lakehouse-vs-warehouse', 'dataflow-pipeline-notebook']:
        path = 'learn/' + slug + '.yaml'
        doc = yaml.safe_load((R / path).read_text(encoding='utf-8'))
        learn_rows.append(dict(slug=slug, source_sha256=hashes[path], steps=len(doc['steps']), checks=len(doc['check']),
            review_report='foundation-ingestion-review.md', accepted_complete=False))
    assert sum(x['steps'] for x in learn_rows) == 21 and sum(x['checks'] for x in learn_rows) == 9
    library = ['fabric-architecture-licensing', 'onelake-shortcuts', 'lakehouse-warehouse-eventhouse',
        'dataflows-pipelines-notebooks', 'pyspark-essentials', 'tsql-warehouse']
    ledger = dict(scope='First DP600 technical review batch with pending findings;local Spark is not Fabric validation',
        source_sha256=hashes, learn_rows=learn_rows, reviewed_lessons=3, reviewed_steps=21, reviewed_checks=9,
        reviewed_library=6, library=library, reviewed_cards=51, reviewed_questions=36,
        question_rows=[dict(**q, review_report='foundation-ingestion-review.md', changed=False, accepted_complete=False) for q in questions],
        pending_question_proposals=13, pending_proposed_stem_changes=2, semantic_question_pair_flagged=['prepare-2 Q4','prepare-2 Q24'],
        actual_local_spark_verified=True, spark_version=spark['spark_version'], actual_fabric_runtime_verified=False,
        source_edits=0, ids_changed=0, full_track_review_complete=False, seeded=False, deployed=False,
        validation=checks, runtime_invocation=invoked, runtime_helper_sha256=sha(R / 'practice/check_pyspark_ingestion.py'))
    write(E / 'foundation-ingestion-review-ledger.json', ledger)
    status_path = R / 'lecture-review-validation.json'
    status = json.loads(status_path.read_text(encoding='utf-8'))
    status.update(status='foundation-ingestion-first-pass-reviewed-local-spark-verified-blueprint-and-corrections-pending',
        foundation_ingestion_review=dict(learn=3, steps=21, lesson_checks=9, library=6, cards=51, questions=36,
            pending_question_proposals=13, proposed_stem_changes=2, source_changed=False, ids_changed=0,
            local_spark_verified=True, actual_fabric_runtime_verified=False, validation=checks,
            seeded=False, deployed=False), full_track_review_complete=False)
    write(status_path, status)
    lines=['# Hai old→new đề xuất của lô nền tảng/ingestion', '', 'Chưa áp dụng; cần duyệt trước đổi stem.', '',
        '| Câu | ID cũ | ID đề xuất |', '|---|---|---|']
    for row in proposals:
        if row['id_change_required']:
            lines.append(f"| {row['file']} Q{row['number']} | `{row['old_id']}` | `{row['proposed_id']}` |")
    (R / 'foundation-ingestion-id-map.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print(json.dumps(dict(reviewed_learn=3, reviewed_steps=21, reviewed_checks=9, reviewed_library=6,
        reviewed_cards=51, reviewed_questions=36, pending_question_proposals=13, proposed_stem_changes=2,
        source_edits=0, id_changes=0, actual_fabric_tested=False, full_track_complete=False)))


if __name__ == '__main__':
    main()
