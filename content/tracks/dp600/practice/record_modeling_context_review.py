"""Record bounded native-M/SQL evidence and merge first-pass coverage without accepting pending fixes."""
from pathlib import Path
import copy
import hashlib
import json
import re
import yaml

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'
REPO = R.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((E / name).read_text(encoding='utf-8'))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def identity(*parts):
    return 's_' + hashlib.sha1('\0'.join(parts).encode()).hexdigest()[:16]


def main():
    base = read('foundation-ingestion-review-ledger.json')
    hashes = base['source_sha256']
    for path, digest in hashes.items():
        assert sha(R / path) == digest, path
    native, relational, reused = read('powerquery-native-check.json'), read('modeling-reference-check.json'), read('modeling-b2-reuse.json')
    for proof in [native, relational]:
        assert proof['passed'] and proof['source_edits'] == proof['ids_changed'] == proof['project_database_writes'] == 0
        for path, digest in proof['source_sha256'].items():
            assert hashes[path] == digest
    assert native['case_count'] == 12 and all(row['Passed'] for row in native['cases'])
    assert native['fixture_directory_removed'] and not native['user_credential_store_used']
    assert not native['query_folding_backend_tested'] and not native['dax_engine_tested']
    assert sha(R / native['raw_output']) == native['raw_output_sha256']
    assert sha(R / 'practice/modeling-powerquery-cases.pq') == native['query_sha256']
    setup = read('pqtest-setup.json')
    assert setup['authenticode_status'] == 'Valid' and 'Microsoft Corporation' in setup['authenticode_signer']
    assert setup['executable_sha256'] == native['executable_sha256'] == sha(Path(setup['executable']))
    assert setup['version'] == native['engine_version']['Application'] == '2.160.2'
    assert relational['fixture_sqlite_closed'] and relational['grain']['one_shipping_per_order'] == 7
    assert relational['filter_sets']['replace_with_red_sum'] == 20 and relational['filter_sets']['blue_intersect_red_sum'] is None
    assert relational['bridge']['sum_of_customer_totals'] == 400 and relational['bridge']['all_accounts_total'] == 300
    assert reused['passed'] and reused['exit_code'] == 0 and sha(R / reused['log']) == reused['log_sha256']
    assert 'Ran 6 tests' in (R / reused['log']).read_text(encoding='utf-8')
    for path, digest in reused['shared_source_sha256'].items():
        assert sha(REPO / path) == digest
    checks = read('modeling-context-checks.json')
    assert checks['passed'] and len(checks['commands']) == 2
    for row in checks['commands']:
        assert row['exit_code'] == 0 and sha(R / row['log']) == row['log_sha256']
    sources = read('modeling-context-official-sources.json')
    assert len(sources['rows']) == 13 and all(row['status'] == 200 for row in sources['rows'])

    card_md = (R / 'modeling-context-card-review.md').read_text(encoding='utf-8')
    blocks = re.split(r'\n## (dp600-dataflows-powerquery|dp600-semantic-model-design)[^\n]*\n', card_md)
    cards = []
    for i in range(1, len(blocks), 2):
        deck_name = blocks[i]
        path = 'decks/' + deck_name + '.yaml'
        doc = yaml.safe_load((R / path).read_text(encoding='utf-8'))
        notes = {}
        for line in blocks[i + 1].splitlines():
            match = re.match(r'\| (\d+) \| ([^|]+) \| (.+) \|$', line)
            if match:
                notes[int(match[1])] = (match[2].strip(), match[3].strip())
        assert len(notes) == len(doc['cards'])
        for number, card in enumerate(doc['cards'], 1):
            front, note = notes[number]
            assert front == card['front']
            cards.append(dict(deck=deck_name, number=number, id=identity(doc['id'], front.strip()),
                source_row=card, review_note=note, changed=False, accepted_complete=False))
    assert len(cards) == 56
    old_cards = read('foundation-ingestion-card-review.json')['rows']
    card_ids = {x['id'] for x in old_cards + cards}
    assert len(card_ids) == 107
    write(E / 'modeling-context-card-review.json', dict(scope='56 source cards read with pending findings,not accepted corrected decks',
        source_sha256={p: hashes[p] for p in ['decks/dp600-dataflows-powerquery.yaml','decks/dp600-semantic-model-design.yaml']},
        reviewed=56, rows=cards, source_edits=0, ids_changed=0))

    selections = {'prepare-3': [2,8,9,10,11,12,15,16,17,18,22], 'semantic-1': list(range(6,18)) + [30,31,32]}
    questions = []
    for name, numbers in selections.items():
        path = 'questions/' + name + '.yaml'
        doc = yaml.safe_load((R / path).read_text(encoding='utf-8'))
        for number in numbers:
            row = doc['questions'][number - 1]
            questions.append(dict(file=name, number=number, path=path, file_domain=doc['domain'],
                id=identity('dp600', doc['domain'], row['stem'].strip()), source_row=row,
                review_report='modeling-context-review.md', changed=False, accepted_complete=False))
    assert len(questions) == 26
    question_ids = {x['id'] for x in base['question_rows'] + questions}
    assert len(question_ids) == 62
    text = (R / 'modeling-context-question-proposals.md').read_text(encoding='utf-8')
    blocks = re.split(r'\n## (prepare-3|semantic-1) Q(\d+)\n', text)
    proposals = []
    for i in range(1, len(blocks), 3):
        name, number, block = blocks[i], int(blocks[i + 1]), blocks[i + 2]
        row = next(x for x in questions if x['file'] == name and x['number'] == number)
        old = row['source_row']
        proposed = copy.deepcopy(old)
        proposed['explanation'] = re.search(r'- Explanation đề xuất: “([^”]+)”', block)[1]
        stem = re.search(r'- Stem đề xuất: “([^”]+)”', block)
        if stem:
            proposed['stem'] = stem[1]
        for label, field in [('Options', 'options'), ('Answer', 'answer')]:
            match = re.search(r'- ' + label + r' đề xuất: (\[[^\n]+\])', block)
            if match:
                proposed[field] = json.loads(match[1])
        assert old['type'] == proposed['type'] and old['difficulty'] == proposed['difficulty']
        proposals.append(dict(file=name, number=number, old_id=row['id'], proposed_id=identity('dp600',row['file_domain'],proposed['stem'].strip()),
            old=old, proposed=proposed, changed_fields=[k for k in old if old[k] != proposed[k]],
            id_change_required=old['stem'] != proposed['stem'], approval_received=False, applied=False))
    assert len(proposals) == 14 and sum(x['id_change_required'] for x in proposals) == 3
    previous = read('foundation-ingestion-question-proposals.json')['rows']
    assert len({x['old_id'] for x in previous + proposals}) == 27 and sum(x['id_change_required'] for x in previous + proposals) == 5
    write(E / 'modeling-context-question-proposals.json', dict(scope='14 pending proposals;three clarified/replacement stems need approval',
        source_sha256={q['path']: hashes[q['path']] for q in questions}, rows=proposals,
        source_edits=0, ids_changed=0, seeded=False, deployed=False))
    learn_rows = []
    for slug in ['medallion-in-fabric','star-schema-semantic-model']:
        path = 'learn/' + slug + '.yaml'
        doc = yaml.safe_load((R / path).read_text(encoding='utf-8'))
        learn_rows.append(dict(slug=slug, source_sha256=hashes[path], steps=len(doc['steps']), checks=len(doc['check']),
            review_report='modeling-context-review.md', accepted_complete=False))
    assert sum(x['steps'] for x in learn_rows) == 14 and sum(x['checks'] for x in learn_rows) == 6
    all_learn = base['learn_rows'] + learn_rows
    assert len({x['slug'] for x in all_learn}) == 5 and sum(x['steps'] for x in all_learn) == 35
    library = ['star-schema-design','power-query-m-essentials','dax-filter-context-calculate','dax-time-intelligence']
    assert len(set(base['library'] + library)) == 10
    phase = dict(scope='Modeling/context first-pass review;native M tested,DAX and Fabric not executed',
        source_sha256=hashes, learn_rows=learn_rows, library=library, reviewed_library=4, reviewed_cards=56, question_rows=questions,
        reviewed_questions=26, pending_question_proposals=14, proposed_stem_changes=3,
        actual_native_m_verified=True, native_m_engine=native['engine_version'], actual_dax_engine_verified=False,
        actual_fabric_runtime_verified=False, sql_reference_only=True, shared_data_eng_tests=6,
        validation=checks, source_edits=0, ids_changed=0, full_track_review_complete=False, seeded=False, deployed=False,
        runtime_helper_sha256={p:sha(R / p) for p in ['practice/check_powerquery_native.py','practice/modeling-powerquery-cases.pq','practice/check_modeling_reference.py']})
    write(E / 'modeling-context-review-ledger.json', phase)
    total = dict(scope='Cumulative first-pass reading with unapplied findings,not acceptance', source_sha256=hashes,
        rows=all_learn, reviewed_lessons=5, reviewed_steps=35, reviewed_checks=15, reviewed_library=10,
        library=base['library'] + library, reviewed_cards=107, reviewed_questions=62,
        card_review_receipts=['foundation-ingestion-card-review.json','modeling-context-card-review.json'],
        question_review_receipts=['foundation-ingestion-review-ledger.json','modeling-context-review-ledger.json'],
        pending_question_proposal_count=27, pending_question_stem_change_count=5,
        source_card_question_id_audit='foundation-ingestion-id-audit.json', card_ids_changed=0, question_ids_changed=0,
        actual_fabric_runtime_verified=False, full_track_review_complete=False, seeded=False, deployed=False)
    write(E / 'technical-lecture-review-ledger.json', total)
    path = R / 'lecture-review-validation.json'
    status = json.loads(path.read_text(encoding='utf-8'))
    status.update(status='five-lessons-first-pass-reviewed-native-m-and-local-spark-verified-corrections-and-blueprint-pending',
        modeling_context_review=dict(learn=2, steps=14, lesson_checks=6, library=4, cards=56, questions=26,
            native_m_verified=True, native_m_case_count=12, actual_dax_engine_verified=False, actual_fabric_runtime_verified=False,
            new_question_proposals=14, new_proposed_stem_changes=3, validation=checks, source_changed=False, ids_changed=0),
        cumulative_technical_review=total, full_track_review_complete=False)
    write(path, status)
    lines=['# Ba old→new đề xuất lô modeling/context', '', 'Chưa áp dụng; cần duyệt trước đổi stem.', '',
        '| Câu | ID cũ | ID đề xuất |','|---|---|---|']
    for row in proposals:
        if row['id_change_required']:
            lines.append(f"| {row['file']} Q{row['number']} | `{row['old_id']}` | `{row['proposed_id']}` |")
    (R / 'modeling-context-id-map.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(reviewed_lessons=5, reviewed_steps=35, reviewed_library=10, reviewed_cards=107, reviewed_questions=62,
        pending_question_proposals=27,pending_stem_changes=5,native_m_cases=12,dax_engine_tested=False,ids_changed=0,full_track_complete=False)))


if __name__=='__main__':
    main()
