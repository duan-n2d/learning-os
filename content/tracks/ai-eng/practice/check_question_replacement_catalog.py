"""Read-only identity/evidence audit of all 29 unapplied replacement drafts."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/question-semantic-review'
PROOFS = {
    1: ('replacement-drafts-01-v2.json', 'check_question_replacement_drafts.py'),
    2: ('replacement-drafts-02.json', 'check_question_replacement_batch02.py'),
    3: ('replacement-drafts-03-final.json', 'check_question_replacement_batch03_final.py'),
    4: ('replacement-drafts-04.json', 'check_question_replacement_batch04.py'),
}

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def qid(domain, stem):
    return 's_' + hashlib.sha1(('ai-eng\0' + domain + '\0' + stem.strip()).encode()).hexdigest()[:16]

def verify():
    ledger_path = OUT / 'ledger-01.json'
    ledger = read(ledger_path)
    assert all(sha(ROOT / name) == digest for name, digest in ledger['source_sha256'].items())
    current = {}
    for path in sorted((ROOT / 'questions').glob('*.yaml')):
        doc = yaml.safe_load(path.read_text(encoding='utf-8'))
        domain = doc.get('domain', path.stem)
        for number, question in enumerate(doc['questions'], 1):
            key = qid(domain, question['stem'])
            assert key not in current
            current[key] = dict(id=key, bank=path.stem, number=number, id_domain=domain, question=question)
    assert len(current) == 350 and current == {row['id']: row for row in ledger['questions']}
    old_ids, new_ids, pairs = set(), set(), set()
    rows = []
    per_bank = Counter()
    proof_hashes = {}
    for batch, (proof_name, helper_name) in PROOFS.items():
        path = ROOT / f'question-replacement-drafts-{batch:02d}.json'
        drafts = read(path)
        assert drafts['approval_received'] is False and drafts['applied'] is False
        proof_path = OUT / proof_name
        proof = read(proof_path)
        assert proof['passed'] is True and proof['applied'] is False
        assert proof.get('draft_sha256', proof.get('drafts_sha256')) == sha(path)
        assert proof['helper_sha256'] == sha(ROOT / 'practice' / helper_name)
        assert proof['semantic_ledger_sha256'] == sha(ledger_path)
        assert len(proof['mappings']) == len(drafts['drafts'])
        proof_hashes[proof_name] = sha(proof_path)
        for draft, mapping in zip(drafts['drafts'], proof['mappings']):
            old = current[draft['old_id']]
            assert old['bank'] == draft['bank'] and old['number'] == draft['number']
            pair = ledger['pair_rows'][draft['semantic_pair'] - 1]
            assert pair['candidate_replace']['id'] == old['id']
            assert draft['old_id'] not in old_ids and draft['semantic_pair'] not in pairs
            new_id = qid(old['id_domain'], draft['question']['stem'])
            assert new_id not in current and new_id not in new_ids
            assert mapping['old_id'] == old['id'] and mapping['proposed_new_id'] == new_id
            assert mapping['new_question'] == draft['question']
            assert draft['question']['type'] == old['question']['type']
            assert draft['question']['difficulty'] == old['question']['difficulty']
            assert all((ROOT / target.split('#', 1)[0]).exists() for target in draft['prerequisite_targets'])
            old_ids.add(old['id'])
            new_ids.add(new_id)
            pairs.add(draft['semantic_pair'])
            per_bank[draft['bank']] += 1
            rows.append(dict(pair=draft['semantic_pair'], bank=draft['bank'], number=draft['number'],
                old_id=old['id'], proposed_new_id=new_id, original_stem=old['question']['stem'],
                proposed_stem=draft['question']['stem'], batch=batch, prerequisite_status=draft['prerequisite_status']))
    assert len(old_ids) == len(new_ids) == len(rows) == 29 and pairs == set(range(1, 30))
    final = read(OUT / PROOFS[4][0])
    for filename, previous in final['previous_batches'].items():
        assert previous['draft_sha256'] == sha(ROOT / filename)
        assert previous['receipt_sha256'] == sha(OUT / previous['receipt'])
    # Keep the substantive namespace amendment bound to the original native evidence.
    amendment = read(OUT / PROOFS[3][0])
    assert amendment['previous_receipt_sha256'] == sha(OUT / 'replacement-drafts-03.json')
    assert amendment['archived_draft_sha256'] == sha(OUT / 'drafts-03-before-namespace-review.json')
    assert amendment['archived_helper_sha256'] == sha(OUT / 'checker-03-before-namespace-review.py')
    return dict(passed=True, current_questions=350, replacement_drafts=29,
        previous_candidate_pairs_covered=29, remaining_unwritten_drafts_in_previous_pairs=0,
        per_bank=dict(sorted(per_bank.items())), current_id_changes=0,
        proposed_new_ids=29, proposed_current_ids_to_replace=29,
        expected_question_count_if_one_for_one_approved=350, source_files_verified=88,
        proof_sha256=proof_hashes, rows=sorted(rows, key=lambda row: row['pair']),
        approval_received=False, applied=False, prerequisites_applied=False,
        full_bank_semantic_acceptance=False, seeded=False, deployed=False)

if __name__ == '__main__':
    result = verify()
    print(json.dumps({key: value for key, value in result.items() if key not in ['rows', 'proof_sha256']}, ensure_ascii=False))
