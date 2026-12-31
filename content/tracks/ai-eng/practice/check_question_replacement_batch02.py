"""Execute draft oracles; preserve the current question bank and earlier receipts."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import argparse
import hashlib
import json
import math
import platform
import sqlite3
import unicodedata
import pydantic
from pydantic import BaseModel, ConfigDict, ValidationError

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/question-semantic-review'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def question_id(domain, stem):
    return 's_' + hashlib.sha1(('ai-eng\0' + domain + '\0' + stem.strip()).encode()).hexdigest()[:16]

def attention_reference():
    # Scalar toy vectors illustrate different roles; no actual Transformer/encoder.
    query = [1, 0]
    keys = [[1, 0], [0, 1]]
    values = [2, 6]
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    scores = [dot(query, key) for key in keys]
    weights = [math.exp(score) / sum(math.exp(s) for s in scores) for score in scores]
    value = sum(weight * v for weight, v in zip(weights, values))
    assert scores == [1, 0] and math.isclose(sum(weights), 1)
    retrieval_query = [0, 1]
    corpus = {'D1': [1, 0], 'D2': [0, 1]}
    best = max(corpus, key=lambda key: dot(retrieval_query, corpus[key]))
    assert best == 'D2' and 2 < value < 6
    return dict(attention_scores=scores, attention_weights=weights, weighted_value=value,
        retrieval_best_id=best, toy_math_only=True, real_model_or_encoder=False)

def strict_reference():
    class StrictQty(BaseModel):
        model_config = ConfigDict(strict=True)
        qty: int
    class LaxQty(BaseModel):
        qty: int
    rejected = []
    for raw in [{'qty': '3'}, {'qty': True}]:
        try:
            StrictQty.model_validate(raw)
        except ValidationError as error:
            kinds = [item['type'] for item in error.errors()]
            assert kinds == ['int_type']
            rejected.append(dict(input=raw, errors=kinds))
        else:
            raise AssertionError('Strict int must reject the supplied string/bool')
    accepted = StrictQty.model_validate({'qty': 3}).model_dump()
    coerced = LaxQty.model_validate({'qty': '3'}).model_dump()
    assert accepted == coerced == {'qty': 3}
    return dict(pydantic=pydantic.__version__, strict_rejections=rejected,
        strict_accepted=accepted, lax_coerced=coerced, input_route='Python dict via model_validate')

def unicode_reference():
    source = 'Mã A12'
    assert unicodedata.is_normalized('NFC', source)
    character_span = source[3:6]
    byte_span = source.encode('utf-8')[3:6].decode('utf-8')
    decomposed = unicodedata.normalize('NFD', source)
    changed = 'Mã: A12'
    assert character_span == 'A12' and byte_span == ' A1'
    assert decomposed[3:6] == changed[3:6] == ' A1'
    return dict(source=source, code_points=len(source), utf8_bytes=len(source.encode('utf-8')),
        span=[3, 6], code_point_result=character_span, wrong_byte_result=byte_span,
        same_offsets_after_nfd=decomposed[3:6], same_offsets_after_source_change=changed[3:6])

def recall_reference():
    exact, approximate, relevant = set('ABC'), set('ADE'), set('DE')
    neighbor = Fraction(len(exact & approximate), 3)
    relevance = Fraction(len(relevant & approximate), 2)
    assert neighbor == Fraction(1, 3) and relevance == 1
    return dict(exact=sorted(exact), ann=sorted(approximate), relevant=sorted(relevant),
        ann_neighbor_recall=str(neighbor), relevance_recall=str(relevance), real_index=False)

def rrf_reference():
    rankings = [['A', 'B', 'C'], ['B', 'C', 'A']]
    constant = 1
    scores = defaultdict(Fraction)
    for ranking in rankings:
        assert len(ranking) == len(set(ranking))
        for rank, document_id in enumerate(ranking, 1):
            scores[document_id] += Fraction(1, constant + rank)
    assert dict(scores) == dict(A=Fraction(3, 4), B=Fraction(5, 6), C=Fraction(7, 12))
    best = max(scores, key=scores.get)
    assert best == 'B'
    return dict(rankings=rankings, constant=constant, rank_starts_at=1,
        scores={key: str(value) for key, value in sorted(scores.items())}, winner=best)

def mrr_reference():
    ranks = [1, 2, None]
    reciprocal = [Fraction(1, rank) if rank is not None else Fraction(0) for rank in ranks]
    mrr = sum(reciprocal) / len(ranks)
    conditional = sum(reciprocal) / 2
    hit_rate = Fraction(2, 3)
    assert mrr == Fraction(1, 2) and conditional == Fraction(3, 4) and mrr != hit_rate
    return dict(first_hit_ranks=ranks, cutoff=3, reciprocal_ranks=list(map(str, reciprocal)),
        mrr=str(mrr), wrong_conditional_mean=str(conditional), hit_rate=str(hit_rate))

def role_reference():
    # A recording fixture checks request construction, not encoder semantics/quality.
    requests = []
    def record(text, role):
        request = dict(encoder='E', text=text, input_type=role)
        requests.append(request)
        return request
    document = record('policy', 'document')
    wrong = record('question', 'document')
    corrected = record('question', 'query')
    assert wrong['input_type'] != 'query' and corrected['input_type'] == 'query'
    assert document['input_type'] == 'document'
    return dict(recorded_requests=requests, document_contract_changed=False,
        real_encoder_calls=0, retrieval_quality_measured=False)

def sum_reference():
    with sqlite3.connect(':memory:') as db:
        db.executescript('''
            CREATE TABLE orders(id TEXT PRIMARY KEY, amount INTEGER NOT NULL);
            CREATE TABLE events(order_id TEXT NOT NULL);
            INSERT INTO orders VALUES ('O1',100),('O2',100);
            INSERT INTO events VALUES ('O1'),('O1'),('O2');
        ''')
        queries = dict(
            naive='SELECT SUM(o.amount) FROM orders o JOIN events e ON e.order_id=o.id',
            distinct_value='SELECT SUM(DISTINCT o.amount) FROM orders o JOIN events e ON e.order_id=o.id',
            distinct_identity='SELECT SUM(o.amount) FROM orders o JOIN (SELECT DISTINCT order_id FROM events) e ON e.order_id=o.id',
            preaggregate='SELECT SUM(o.amount) FROM orders o JOIN (SELECT order_id,COUNT(*) AS n FROM events GROUP BY order_id) e ON e.order_id=o.id')
        results = {name: db.execute(query).fetchone()[0] for name, query in queries.items()}
        assert results == dict(naive=300, distinct_value=100, distinct_identity=200, preaggregate=200)
        return dict(queries=queries, results=results)

def null_reference():
    with sqlite3.connect(':memory:') as db:
        db.executescript('''
            CREATE TABLE customers(id TEXT NOT NULL PRIMARY KEY);
            CREATE TABLE orders(customer_id TEXT);
            INSERT INTO customers VALUES ('A'),('B');
            INSERT INTO orders VALUES ('A'),(NULL);
        ''')
        queries = dict(
            not_in='SELECT c.id FROM customers c WHERE c.id NOT IN (SELECT customer_id FROM orders) ORDER BY c.id',
            not_exists='SELECT c.id FROM customers c WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id=c.id) ORDER BY c.id')
        results = {name: [row[0] for row in db.execute(query)] for name, query in queries.items()}
        truth = db.execute("SELECT 'A' NOT IN ('A',NULL),'B' NOT IN ('A',NULL)").fetchone()
        assert results == dict(not_in=[], not_exists=['B']) and truth == (0, None)
        # A mutation removing NULL demonstrates which condition made Q1 different.
        db.execute('DELETE FROM orders WHERE customer_id IS NULL')
        without_null = [row[0] for row in db.execute(queries['not_in'])]
        assert without_null == ['B']
        return dict(queries=queries, results=results, predicate_values=list(truth),
            not_in_after_removing_null=without_null)

def left_join_reference():
    with sqlite3.connect(':memory:') as db:
        db.executescript('''
            CREATE TABLE tickets(id TEXT PRIMARY KEY);
            CREATE TABLE events(ticket_id TEXT,kind TEXT);
            INSERT INTO tickets VALUES ('T1'),('T2'),('T3');
            INSERT INTO events VALUES ('T1','paid'),('T2','cancelled');
        ''')
        queries = dict(
            on="SELECT t.id FROM tickets t LEFT JOIN events e ON e.ticket_id=t.id AND e.kind='paid' ORDER BY t.id",
            where="SELECT t.id FROM tickets t LEFT JOIN events e ON e.ticket_id=t.id WHERE e.kind='paid' ORDER BY t.id")
        results = {name: [row[0] for row in db.execute(query)] for name, query in queries.items()}
        assert results == dict(on=['T1', 'T2', 'T3'], where=['T1'])
        extended = [list(row) for row in db.execute("SELECT t.id,e.kind FROM tickets t LEFT JOIN events e ON e.ticket_id=t.id AND e.kind='paid' ORDER BY t.id")]
        assert extended == [['T1', 'paid'], ['T2', None], ['T3', None]]
        return dict(queries=queries, results=results, on_null_extended_rows=extended)

CASES = {4: attention_reference, 5: strict_reference, 6: unicode_reference,
    7: recall_reference, 8: rrf_reference, 9: mrr_reference, 10: role_reference,
    11: sum_reference, 12: null_reference, 13: left_join_reference}

def verify():
    draft_path = ROOT / 'question-replacement-drafts-02.json'
    drafts = read(draft_path)
    ledger_path = OUT / 'ledger-01.json'
    ledger = read(ledger_path)
    assert drafts['approval_received'] is False and drafts['applied'] is False
    assert all(sha(ROOT / name) == digest for name, digest in ledger['source_sha256'].items())
    current = {row['id']: row for row in ledger['questions']}
    prior_path = ROOT / 'question-replacement-drafts-01.json'
    prior_drafts = read(prior_path)['drafts']
    prior_ids = {question_id(current[row['old_id']]['id_domain'], row['question']['stem']) for row in prior_drafts}
    old_ids = {row['old_id'] for row in prior_drafts}
    new_ids = set()
    mappings = []
    observations = {}
    for draft in drafts['drafts']:
        old = current[draft['old_id']]
        question = draft['question']
        assert old['bank'] == draft['bank'] and old['number'] == draft['number']
        assert draft['old_id'] not in old_ids
        old_ids.add(draft['old_id'])
        assert old['question']['type'] == question['type'] == 'single'
        assert question['difficulty'] == old['question']['difficulty']
        assert len(question['options']) == len(set(question['options'])) == 4
        assert 0 <= question['answer'] < 4
        key = question_id(old['id_domain'], question['stem'])
        assert key not in current and key not in prior_ids and key not in new_ids
        new_ids.add(key)
        proposal = ledger['pair_rows'][draft['semantic_pair'] - 1]
        assert proposal['candidate_replace']['id'] == draft['old_id']
        mappings.append(dict(bank=draft['bank'], number=draft['number'], old_id=draft['old_id'],
            proposed_new_id=key, semantic_pair=draft['semantic_pair'], new_question=question,
            prerequisite_status=draft['prerequisite_status']))
        observations[str(draft['semantic_pair'])] = CASES[draft['semantic_pair']]()
    assert len(mappings) == len(observations) == 10
    assert set(map(int, observations)) == set(CASES)
    assert all(sha(ROOT / name) == digest for name, digest in ledger['source_sha256'].items())
    result = dict(passed=True, python=platform.python_version(), pydantic=pydantic.__version__,
        sqlite=sqlite3.sqlite_version, source_sha256=ledger['source_sha256'],
        draft_sha256=sha(draft_path), previous_drafts_sha256=sha(prior_path),
        semantic_ledger_sha256=sha(ledger_path), helper_sha256=sha(Path(__file__)),
        mappings=mappings, observations=observations, native_case_groups=10,
        exact_id_collisions_with_current_and_prior_drafts=0, study_file_changes=0,
        current_question_ids_changed=0, approval_received=False, applied=False,
        prerequisites_applied=False, semantic_replacement_acceptance_complete=False,
        seeded=False, deployed=False,
        limits=['Attention/retrieval vectors, rankings and oracles are explicit teaching references, not real model/encoder quality.',
            'Role adapter uses a recording fixture only; no provider contract or latency measured.',
            'Pydantic Python-dict route and local SQLite execute for real; no D1 or production database access.',
            'No UI/worker grading receipt for unapplied drafts; exact ID uniqueness is not semantic uniqueness.'])
    # JSON-native values make an immutable receipt reproducible after loading.
    return json.loads(json.dumps(result, ensure_ascii=False))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = verify()
    target = OUT / 'replacement-drafts-02.json'
    if args.check:
        assert read(target) == result
    else:
        assert not target.exists(), 'Preserve previous receipts'
        target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, drafts=10, native_case_groups=10,
        proposed_drafts_total=13, current_question_ids_changed=0, applied=False)))
