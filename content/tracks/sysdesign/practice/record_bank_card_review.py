"""Record manual first-pass coverage without treating pending findings as acceptance."""
from pathlib import Path
import copy
import hashlib
import json
import re
import yaml

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'


def read(name):
    return json.loads((E / name).read_text(encoding='utf-8'))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def card_id(deck, front):
    return 's_' + hashlib.sha1((deck + '\0' + front.strip()).encode()).hexdigest()[:16]


def question_id(domain, stem):
    return 's_' + hashlib.sha1(('sysdesign\0' + domain + '\0' + stem.strip()).encode()).hexdigest()[:16]


def main():
    initial = {x['path']: x for x in read('initial-inventory.json')['source_files']}
    cards = {}
    questions = {}
    hashes = {}
    by_deck = {}
    for directory, key in [('decks', 'cards'), ('questions', 'questions')]:
        for path in sorted((R / directory).glob('*.yaml')):
            relative = path.relative_to(R).as_posix()
            digest = sha(path)
            assert digest == initial[relative]['sha256'], relative
            hashes[relative] = digest
            doc = yaml.safe_load(path.read_text(encoding='utf-8'))
            old_doc = yaml.safe_load(initial[relative]['text'])
            assert old_doc == doc
            for number, row in enumerate(doc[key], 1):
                if key == 'cards':
                    identity = card_id(doc['id'], row['front'])
                    cards[identity] = dict(deck=doc['id'], number=number, path=relative, id=identity, source_row=row)
                    by_deck.setdefault(doc['id'], []).append(cards[identity])
                else:
                    domain = row.get('domain', doc['domain'])
                    identity = question_id(domain, row['stem'])
                    assert identity not in questions
                    questions[identity] = dict(domain=domain, number=number, path=relative, id=identity, source_row=row)
    assert len(cards) == 211 and len(questions) == 106

    receipts = ['api-auth-rate-card-review.json', 'consistency-card-review.json', 'messaging-card-review.json',
        'operations-card-review.json', 'replication-card-review.json', 'system-design-card-review.json']
    prior = set()
    for name in receipts:
        proof = read(name)
        bound = proof['source_sha256']
        if isinstance(bound, str):
            paths = {cards[row['id']]['path'] for row in proof['rows']}
            assert len(paths) == 1
            bound = {next(iter(paths)): bound}
        for path, digest in bound.items():
            assert sha(R / path) == digest
        for row in proof['rows']:
            assert cards[row['id']]['source_row'] == row['source_row']
            prior.add(row['id'])
    assert len(prior) == 136
    md = (R / 'remaining-card-review.md').read_text(encoding='utf-8')
    blocks = re.split(r'\n## (sd-foundations-scaling|sd-data-storage)[^\n]*\n', md)
    reviewed = []
    for offset in range(1, len(blocks), 2):
        deck, section = blocks[offset], blocks[offset + 1]
        for line in section.splitlines():
            match = re.match(r'\| (\d+) \| ([^|]+) \| (.+) \|$', line)
            if not match:
                continue
            number, front, note = int(match[1]), match[2].strip(), match[3].strip()
            row = by_deck[deck][number - 1]
            assert row['source_row']['front'] == front and row['id'] not in prior
            reviewed.append(dict(**row, front=front, review_note=note, changed=False, accepted_complete=False))
    assert len(reviewed) == len({x['id'] for x in reviewed}) == 75
    assert prior | {x['id'] for x in reviewed} == set(cards)
    write(E / 'remaining-card-review.json', dict(scope='75 remaining source cards read with individual notes;not applied corrections',
        source_sha256={p: d for p, d in hashes.items() if p.startswith('decks/')}, reviewed=75,
        rows=reviewed, source_edits=0, ids_changed=0, accepted_complete=False))

    md = (R / 'bank-completion-question-proposals.md').read_text(encoding='utf-8')
    parts = re.split(r'\n## (foundations|scaling|architecture|reliability) Q(\d+)\n', md)
    proposals = []
    for offset in range(1, len(parts), 3):
        domain, number, block = parts[offset], int(parts[offset + 1]), parts[offset + 2]
        row = next(x for x in questions.values() if x['domain'] == domain and x['number'] == number)
        old = row['source_row']
        proposed = copy.deepcopy(old)
        proposed['explanation'] = re.search(r'- Explanation đề xuất: “([^”]+)”', block)[1]
        stem = re.search(r'- Stem đề xuất: “([^”]+)”', block)
        if stem:
            proposed['stem'] = stem[1]
        options = re.search(r'- Options đề xuất: (\[[^\n]+\])', block)
        if options:
            proposed['options'] = json.loads(options[1])
        assert all(old[k] == proposed[k] for k in old if k not in ['stem', 'options', 'explanation'])
        proposals.append(dict(domain=domain, number=number, old_id=row['id'], proposed_id=question_id(domain, proposed['stem']),
            old=old, proposed=proposed, changed_fields=[k for k in old if old[k] != proposed[k]],
            id_change_required=old['stem'] != proposed['stem'], approval_received=False, applied=False))
    assert len(proposals) == 15 and sum(x['id_change_required'] for x in proposals) == 5
    write(E / 'bank-completion-question-proposals.json', dict(scope='15 pending original question proposals,including five stem changes',
        source_sha256={p: d for p, d in hashes.items() if p.startswith('questions/')}, rows=proposals,
        proposed_stem_changes=5, applied_source_edits=0, ids_changed=0, seeded=False, deployed=False))

    proposal_files = ['data-question-review-proposals.json', 'replication-question-proposals.json',
        'consistency-question-proposals.json', 'messaging-question-proposals.json', 'api-auth-rate-question-proposals.json',
        'operations-question-proposals.json', 'system-design-question-proposals.json', 'bank-completion-question-proposals.json']
    all_proposals = {}
    for name in proposal_files:
        proof = read(name)
        bound = proof['source_sha256']
        if isinstance(bound, str):
            bound = {proof['source']: bound}
        for path, digest in bound.items():
            assert sha(R / path) == digest
        for row in proof['rows']:
            identity = row['old_id']
            assert identity not in all_proposals and not row['applied']
            assert row['old'] == questions[identity]['source_row']
            all_proposals[identity] = (name, row)
    assert len(all_proposals) == 51 and sum(x[1]['id_change_required'] for x in all_proposals.values()) == 10

    def find(domain, number):
        return next(x for x in questions.values() if x['domain'] == domain and x['number'] == number)

    duplicate_pairs = []
    for keep, replace, reason in [(('foundations', 4), ('reliability', 14), 'Same p99-vs-mean diagnosis;replace with percentile aggregation'),
            (('scaling', 3), ('architecture', 2), 'Same local-session-after-LB scenario;replace with stale-session conditional cleanup')]:
        kept, replaced = find(*keep), find(*replace)
        replacement = all_proposals[replaced['id']][1]
        duplicate_pairs.append(dict(keep_id=kept['id'], replace_id=replaced['id'], proposed_id=replacement['proposed_id'],
            reason=reason, applied=False, approval_received=False))
    write(E / 'question-bank-first-pass-review.json', dict(scope='106 question rows read;pending corrections and semantic replacements,not acceptance',
        source_sha256={p: d for p, d in hashes.items() if p.startswith('questions/')}, reviewed=106,
        rows=[dict(**x, review_report='question-bank-review.md', changed=False, accepted_complete=False,
            pending_proposal_receipt=all_proposals[x['id']][0] if x['id'] in all_proposals else None) for x in questions.values()],
        semantic_duplicate_pairs=duplicate_pairs, fully_duplicate_free=False, source_edits=0, ids_changed=0))

    checks = read('bank-card-review-validation.json')
    assert checks['passed']
    for row in checks['commands']:
        assert row['exit_code'] == 0 and sha(R / row['log']) == row['log_sha256']
    ledger = read('technical-lecture-review-ledger.json')
    assert len(ledger['rows']) == 30 and sum(x['steps'] for x in ledger['rows']) == 233
    assert sum(x['checks'] for x in ledger['rows']) == 92
    for row in ledger['rows']:
        assert sha(R / 'learn' / (row['slug'] + '.yaml')) == row['source_sha256']
    coverage = dict(scope='Manual first-pass coverage only;all technical corrections,blueprint and duplicate changes remain pending',
        source_sha256=hashes, prior_distinct_card_receipt_ids=136, additional_card_ids=75, current_cards=211,
        distinct_card_ids_with_first_pass_review=211, current_questions=106, questions_with_first_pass_review=106,
        lessons_with_pending_findings=30, steps_with_pending_findings=233, checks_read=92,
        pending_distinct_question_proposals=51, pending_proposed_stem_changes=10,
        card_question_source_files_compared=len(hashes), card_question_source_edits=0, card_id_changes=0, question_id_changes=0,
        semantic_question_pairs_flagged=2, exact_front_pairs_remaining=4, fully_duplicate_free=False,
        full_track_review_complete=False, validation=checks, seeded=False, deployed=False)
    write(E / 'bank-card-review-coverage.json', coverage)
    path = R / 'lecture-review-validation.json'
    status = json.loads(path.read_text(encoding='utf-8'))
    status.update(bank_card_first_pass_review=coverage, pending_question_proposal_count=51,
        pending_question_stem_change_count=10, full_track_review_complete=False, fully_duplicate_free=False)
    write(path, status)
    mapping = ['# Old→new đề xuất của năm stem bổ sung', '', 'Chưa áp dụng; nội dung nguồn và ID hiện tại vẫn giữ nguyên.', '',
        '| Câu | ID cũ | ID đề xuất |', '|---|---|---|']
    for x in proposals:
        if x['id_change_required']:
            mapping.append(f"| {x['domain']} Q{x['number']} | `{x['old_id']}` | `{x['proposed_id']}` |")
    (R / 'bank-completion-id-map.md').write_text('\n'.join(mapping) + '\n', encoding='utf-8')
    print(json.dumps(dict(cards_read=211, questions_read=106, current_question_proposals=51, pending_stem_changes=10,
        new_stem_map=[dict(domain=x['domain'], number=x['number'], old=x['old_id'], new=x['proposed_id'])
            for x in proposals if x['id_change_required']], source_edits=0, ids_changed=0, full_track_complete=False)))


if __name__ == '__main__':
    main()
