"""Record full current-source reading and bounded actual Kafka/Avro evidence."""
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


def qid(stem):
    return 's_' + hashlib.sha1(('kafka\0kafka-foundations\0' + stem.strip()).encode()).hexdigest()[:16]


def main():
    initial = read('initial-inventory.json')
    amendment = read('presentation-amendment.json')
    hashes = {}
    original = {}
    for row in initial['source_files']:
        path = row['path']
        original[path] = row
        hashes[path] = sha(R / path)
        expected = amendment['after_sha256'] if path == amendment['path'] else row['sha256']
        assert hashes[path] == expected, path
    assert len(hashes) == 8
    broker, avro = read('kafka-broker-check.json'), read('avro-resolution-check.json')
    for proof in [broker, avro]:
        assert proof['passed'] and proof['source_edits'] == proof['ids_changed'] == proof['project_database_writes'] == 0
        assert not proof['seeded'] and not proof['deployed']
        for path, digest in proof['source_sha256'].items():
            assert hashes[path] == digest, path
    assert broker['key_order']['records_read'] == 24 and broker['key_order']['per_key_single_partition_and_sequence_verified']
    assert broker['consumer_group']['active_partition_owners'] == 2 and broker['consumer_group']['idle_members'] == 1
    assert broker['replay']['abrupt_child_exit_code'] == 23 and broker['replay']['committed_next_offset'] == 1
    assert (broker['replay']['naive_sink_rows'], broker['replay']['unique_sink_rows']) == (2, 1)
    assert broker['completion_gap']['offset_zero_skipped_on_restart'] and broker['commit_before_effect']['record_skipped_on_restart']
    assert broker['broker_stopped'] and broker['fixture_directory_removed'] and broker['broker_exit_code'] == 143
    assert broker['fixture_sqlite_connections_closed']
    assert sha(E / 'broker-runtime.log') == broker['broker_log_sha256']
    log = (E / 'broker-runtime.log').read_text(encoding='utf-8')
    assert 'Kafka version: 4.1.2' in log
    assert re.search(r'Stabilized group review-three-members generation \d+ with 3 members', log)
    assert len(avro['failures']) == 3 and avro['new_reader_reads_old']['currency'] == 'VND'
    assert not avro['schema_registry_service_tested'] and not broker['debezium_or_schema_registry_tested']
    setup = read('kafka-binary-setup.json')
    assert setup['passed'] and setup['checksum_verified'] and setup['version'] == broker['kafka_version']
    checks = read('technical-review-checks.json')
    assert checks['passed'] and len(checks['commands']) == 2
    for row in checks['commands']:
        assert row['exit_code'] == 0 and sha(R / row['log']) == row['log_sha256']

    deck = yaml.safe_load((R / 'decks/kafka-data-engineering-foundations.yaml').read_text(encoding='utf-8'))
    question_doc = yaml.safe_load((R / 'questions/foundations.yaml').read_text(encoding='utf-8'))
    questions = question_doc['questions']
    assert question_doc['domain'] == 'kafka-foundations' and len(questions) == 12 and len(deck['cards']) == 25
    assert len({x['front'] for x in deck['cards']}) == 25 and len({x['stem'] for x in questions}) == 12
    body = (R / 'technical-review-findings.md').read_text(encoding='utf-8')
    notes = {}
    for line in body.splitlines():
        match = re.match(r'\| (\d+) \| ([^|]+) \| (.+) \|$', line)
        if match:
            notes[int(match[1])] = (match[2].strip(), match[3].strip())
    assert set(notes) == set(range(1, 26))
    card_rows = []
    for number, card in enumerate(deck['cards'], 1):
        assert card['front'] == notes[number][0]
        identity = 's_' + hashlib.sha1((deck['id'] + '\0' + card['front'].strip()).encode()).hexdigest()[:16]
        card_rows.append(dict(number=number, id=identity, source_row=card, review_note=notes[number][1], changed=False))
    proposal_md = (R / 'question-review-decisions.md').read_text(encoding='utf-8')
    parts = re.split(r'\n## Q(\d+)\n', proposal_md)
    proposals = []
    for offset in range(1, len(parts), 2):
        number, block = int(parts[offset]), parts[offset + 1]
        old = questions[number - 1]
        proposed = copy.deepcopy(old)
        proposed['explanation'] = re.search(r'- Explanation đề xuất: “([^”]+)”', block)[1]
        assert all(old[k] == proposed[k] for k in old if k != 'explanation')
        proposals.append(dict(number=number, old_id=qid(old['stem']), proposed_id=qid(proposed['stem']),
            old=old, proposed=proposed, changed_fields=['explanation'], id_change_required=False, approval_received=False, applied=False))
    assert {x['number'] for x in proposals} == {1, 2, 4, 5, 6, 7, 8, 9}
    write(E / 'technical-question-proposals.json', dict(scope='Eight explanation-only proposals;no source changes',
        source_sha256={'questions/foundations.yaml': hashes['questions/foundations.yaml']}, rows=proposals,
        proposed_stem_changes=0, source_edits=0, ids_changed=0, seeded=False, deployed=False))
    learn_rows = []
    for path in sorted((R / 'learn').glob('*.yaml')):
        doc = yaml.safe_load(path.read_text(encoding='utf-8'))
        learn_rows.append(dict(slug=doc['id'], steps=len(doc['steps']), checks=len(doc['check']),
            source_sha256=sha(path), review_report='technical-review-findings.md', accepted_complete=False))
    assert len(learn_rows) == 2 and sum(x['steps'] for x in learn_rows) == 10 and sum(x['checks'] for x in learn_rows) == 3
    path_doc = yaml.safe_load((R / 'path.yaml').read_text(encoding='utf-8'))
    path_rows = [dict(chapter=c['id'], id=l['id'], domain=l.get('domain'), source_row=l)
        for c in path_doc['chapters'] for l in c['lessons']]
    assert len(path_rows) == 11
    # Exact content equality proves source card/question identity is preserved as well.
    for path in ['decks/kafka-data-engineering-foundations.yaml', 'questions/foundations.yaml', 'path.yaml']:
        assert yaml.safe_load(original[path]['text']) == yaml.safe_load((R / path).read_text(encoding='utf-8'))
    report = dict(scope='All current Kafka source content read with pending findings;not six-stage or project acceptance',
        source_sha256=hashes, learn_rows=learn_rows, cards=card_rows,
        questions=[dict(number=n, id=qid(q['stem']), source_row=q, review_report='technical-review-findings.md', changed=False)
            for n, q in enumerate(questions, 1)], path_lessons=path_rows,
        library=['kafka-delivery-semantics.md', 'kafka-roadmap-for-data-engineers.md'],
        cards_reviewed=25, questions_reviewed=12, learn_reviewed=2, steps_reviewed=10, checks_reviewed=3,
        library_reviewed=2, path_guides_reviewed=11, pending_question_proposals=8, proposed_stem_changes=0,
        card_id_changes=0, question_id_changes=0, path_id_changes=0, technical_source_edits=0,
        actual_kafka_broker_verified=True, actual_avro_resolution_verified=True, entire_path_runtime_verified=False,
        runtime_helper_sha256={p: sha(R / p) for p in ['practice/check_kafka_broker.py', 'practice/check_avro_resolution.py', 'practice/requirements-review.txt']},
        validation=checks, full_track_review_complete=False, seeded=False, deployed=False)
    write(E / 'technical-review-ledger.json', report)
    status_path = R / 'lecture-review-validation.json'
    status = json.loads(status_path.read_text(encoding='utf-8'))
    status.update(status='current-source-first-pass-reviewed-broker-and-avro-verified-blueprint-and-corrections-pending',
        technical_review=dict(learn=2, steps=10, lesson_checks=3, cards=25, questions=12, library=2, path_guides=11,
            pending_question_proposals=8, proposed_stem_changes=0, source_changed=False, ids_changed=0,
            actual_kafka_broker_verified=True, actual_avro_resolution_verified=True, entire_path_runtime_verified=False,
            kafka_version=broker['kafka_version'], avro_version=avro['avro_version'], validation=checks,
            seeded=False, deployed=False), full_track_review_complete=False)
    write(status_path, status)
    print(json.dumps(dict(learn=2, steps=10, lesson_checks=3, library=2, cards=25, questions=12, path_guides=11,
        pending_explanation_proposals=8, source_edits=0, id_changes=0, broker_verified=True,
        avro_verified=True, entire_path_runtime_verified=False, full_track_complete=False)))


if __name__ == '__main__':
    main()
