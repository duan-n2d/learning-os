"""Bind the final four design reviews to current sources and real lab receipts."""
from pathlib import Path
import copy
import hashlib
import json
import re
import yaml

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'
REPO = R.parents[2]


def read(name):
    return json.loads((E / name).read_text(encoding='utf-8'))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def qid(domain, stem):
    return 's_' + hashlib.sha1(('sysdesign\0' + domain + '\0' + stem.strip()).encode()).hexdigest()[:16]


def main():
    # Only the previously recorded/released presentation amendments may differ.
    initial = read('initial-inventory.json')
    allowed = {x['path']: x['after_sha256'] for x in read('diagram-geometry-amendments.json')['rows']}
    for row in initial['source_files']:
        assert sha(R / row['path']) == allowed.get(row['path'], row['sha256']), row['path']

    redirect = read('shortener-redirect-check.json')
    feed = read('feed-permission-check.json')
    chat = read('chat-replay-check.json')
    for proof in [redirect, feed, chat]:
        assert proof['passed'] and proof['source_edits'] == proof['ids_changed'] == proof['project_database_writes'] == 0
        for path, digest in proof['source_sha256'].items():
            assert sha(R / path) == digest, path
        assert not proof['seeded'] and not proof['deployed']
    assert redirect['redirect']['origin_counts'] == {'cache_redirect': 1, 'no_store_redirect': 2, 'target': 4}
    assert redirect['http_server_closed'] and redirect['sqlite_closed']
    assert feed['replayed_fanout']['naive_entries'] == 2 and feed['replayed_fanout']['unique_inbox_entries'] == 1
    assert feed['unfollow']['read_policy_filtered_it'] and feed['deletion']['late_replay_did_not_restore_visibility']
    assert feed['hybrid_merge']['deduplicated_authorized_ids'] == ['P3', 'P2'] and feed['fixture_sqlite_closed']
    assert chat['wire']['all_delivery_sequences'] == [1, 3, 2, 3] and chat['wire']['naive_replayed'] == []
    assert chat['wire']['recovered_sequences'] == [2, 3] and chat['client']['final_display_order'] == [1, 2, 3]
    assert chat['presence']['newer_gateway_preserved'] and chat['websocket_server_closed'] and chat['fixture_sqlite_closed']

    cdc = read('system-design-cdc-reuse.json')
    assert cdc['passed'] and cdc['exit_code'] == 0 and sha(R / cdc['log']) == cdc['log_sha256']
    assert 'Ran 8 tests' in (R / cdc['log']).read_text(encoding='utf-8')
    for path, digest in cdc['shared_source_sha256'].items():
        assert sha(REPO / path) == digest, path
    checks = read('system-design-review-validation.json')
    assert checks['passed'] and len(checks['commands']) == 2
    for row in checks['commands']:
        assert row['exit_code'] == 0 and sha(R / row['log']) == row['log_sha256']

    source_path = R / 'questions/architecture.yaml'
    questions = yaml.safe_load(source_path.read_text(encoding='utf-8'))['questions']
    write(E / 'system-design-question-review.json', dict(scope='Architecture Q5 through Q18 read with pending findings',
        source_sha256={'questions/architecture.yaml': sha(source_path)}, reviewed=14,
        rows=[dict(number=n, id=qid('architecture', questions[n - 1]['stem']), source_row=questions[n - 1], changed=False)
            for n in range(5, 19)], source_edits=0, ids_changed=0))
    md = (R / 'system-design-question-proposals.md').read_text(encoding='utf-8')
    parts = re.split(r'\n## architecture Q(\d+)\n', md)
    blocks = {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}
    assert set(blocks) == {5, 6, 12, 13, 14, 15, 16, 17}
    proposals = []
    for number, block in blocks.items():
        old = questions[number - 1]
        proposed = copy.deepcopy(old)
        proposed['explanation'] = re.search(r'- Explanation đề xuất: “([^”]+)”', block)[1]
        stem = re.search(r'- Stem đề xuất: “([^”]+)”', block)
        if stem:
            proposed['stem'] = stem[1]
        old_id = qid('architecture', old['stem'])
        assert old_id in block
        assert all(old[k] == proposed[k] for k in old if k not in ['stem', 'explanation'])
        proposals.append(dict(domain='architecture', number=number, old_id=old_id,
            proposed_id=qid('architecture', proposed['stem']), old=old, proposed=proposed,
            changed_fields=[k for k in old if old[k] != proposed[k]],
            id_change_required=old['stem'] != proposed['stem'], approval_received=False, applied=False))
    assert sum(row['id_change_required'] for row in proposals) == 1
    write(E / 'system-design-question-proposals.json', dict(scope='Eight pending proposals;only architecture Q6 changes stem',
        source_sha256={'questions/architecture.yaml': sha(source_path)}, rows=proposals,
        proposed_stem_changes=1, applied_source_edits=0, ids_changed=0, seeded=False, deployed=False))

    deck_path = R / 'decks/sd-architecture.yaml'
    deck = yaml.safe_load(deck_path.read_text(encoding='utf-8'))
    cards = [c for c in deck['cards'] if set(c.get('tags', [])) & {'design', 'data-pipeline'}]
    assert len(cards) == 28
    write(E / 'system-design-card-review.json', dict(scope='Twenty-eight related cards read;findings pending,not full deck acceptance',
        source_sha256={'decks/sd-architecture.yaml': sha(deck_path)}, reviewed=28,
        rows=[dict(deck=deck['id'], id='s_' + hashlib.sha1((deck['id'] + '\0' + c['front'].strip()).encode()).hexdigest()[:16],
            front=c['front'], source_row=c, changed=False) for c in cards], source_edits=0, ids_changed=0))

    receipt_names = ['data-question-review-proposals.json', 'replication-question-proposals.json',
        'consistency-question-proposals.json', 'messaging-question-proposals.json',
        'api-auth-rate-question-proposals.json', 'operations-question-proposals.json', 'system-design-question-proposals.json']
    all_proposals = []
    for name in receipt_names:
        proof = read(name)
        hashes = proof['source_sha256']
        if isinstance(hashes, str):
            hashes = {proof['source']: hashes}
        for path, digest in hashes.items():
            assert sha(R / path) == digest
        all_proposals.extend(proof['rows'])
    assert len(all_proposals) == len({x['old_id'] for x in all_proposals}) == 36
    assert sum(x['id_change_required'] for x in all_proposals) == 5
    assert all(not x['applied'] for x in all_proposals)

    identity_rows = []
    for source in initial['source_files']:
        path = source['path']
        if not path.startswith(('decks/', 'questions/')):
            continue
        old = yaml.safe_load(source['text'])
        new = yaml.safe_load((R / path).read_text(encoding='utf-8'))
        if path.startswith('decks/'):
            def ids(doc):
                return ['s_' + hashlib.sha1((doc['id'] + '\0' + c['front'].strip()).encode()).hexdigest()[:16] for c in doc['cards']]
        else:
            def ids(doc):
                return [qid(q.get('domain', doc['domain']), q['stem']) for q in doc['questions']]
        before, after = ids(old), ids(new)
        assert before == after and old == new
        identity_rows.append(dict(path=path, before=before, after=after, source_content_unchanged=True))
    assert sum(len(x['before']) for x in identity_rows if x['path'].startswith('decks/')) == 211
    assert sum(len(x['before']) for x in identity_rows if x['path'].startswith('questions/')) == 106
    write(E / 'system-design-source-id-audit.json', dict(passed=True, baseline='initial-inventory.json',
        cards_compared=211, questions_compared=106, id_changes=0, card_question_source_changes=0, rows=identity_rows))

    ledger = read('technical-lecture-review-ledger.json')
    rows = {row['slug']: row for row in ledger['rows']}
    for row in rows.values():
        assert sha(R / 'learn' / (row['slug'] + '.yaml')) == row['source_sha256']
    for slug, steps, count in [('design-url-shortener', 8, 3), ('design-news-feed', 7, 3),
            ('design-chat', 9, 3), ('design-data-pipeline', 9, 4)]:
        path = R / 'learn' / (slug + '.yaml')
        doc = yaml.safe_load(path.read_text(encoding='utf-8'))
        assert len(doc['steps']) == steps and len(doc['check']) == count
        rows[slug] = dict(slug=slug, source_sha256=sha(path), steps=steps, checks=count,
            review_report='system-design-review-findings.md', findings_recorded=True,
            technical_corrections_applied=False, accepted_complete=False)
    assert set(rows) == {p.stem for p in (R / 'learn').glob('*.yaml')}
    assert len(rows) == 30 and sum(x['steps'] for x in rows.values()) == 233 and sum(x['checks'] for x in rows.values()) == 92
    assert all((R / x['review_report']).is_file() for x in rows.values())
    ledger.update(scope='All thirty current learn lessons read with pending findings;not full track or stage acceptance',
        rows=list(rows.values()), reviewed_lessons=30, reviewed_steps=233, reviewed_checks=92, full_track_complete=False)
    write(E / 'technical-lecture-review-ledger.json', ledger)

    path = R / 'lecture-review-validation.json'
    status = json.loads(path.read_text(encoding='utf-8'))
    status['system_design_review'] = dict(lessons=4, steps=33, checks=13, related_questions_read=14, related_cards_read=28,
        source_changed=False, ids_changed=0, browser_302_cache_verified=True, actual_sqlite_feed_verified=True,
        actual_websocket_replay_verified=True, websockets_version=chat['websockets_version'],
        shared_cdc_tests=8, cdc_validation=cdc, validation=checks,
        new_question_proposals=8, new_proposed_stem_changes=1,
        technical_corrections_applied=False, seeded=False, deployed=False)
    status.update(technical_review_lessons_with_pending_findings=30, technical_review_steps_with_pending_findings=233,
        technical_review_checks_with_pending_findings=92, pending_question_proposal_count=36,
        pending_question_stem_change_count=5, full_track_review_complete=False)
    write(path, status)
    print(json.dumps(dict(reviewed_lessons=30, reviewed_steps=233, reviewed_checks=92,
        pending_question_proposals=36, pending_stem_changes=5, source_edits=0, ids_changed=0,
        new_proposed_id_changes=[dict(old=x['old_id'], new=x['proposed_id']) for x in proposals if x['id_change_required']],
        full_track_complete=False)))


if __name__ == '__main__':
    main()
