"""Run final draft references: OTel SDK, arithmetic, real Cypher and RDF parsing."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import site
import uuid

site.addsitedir(str(Path(os.environ['TEMP']) / 'ai-b6-otel'))
site.addsitedir(str(Path(os.environ['TEMP']) / 'ai-optional-rdf'))
from neo4j import GraphDatabase
from rdflib import Graph, BNode, Namespace
from opentelemetry.trace import set_span_in_context
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.id_generator import IdGenerator
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/question-semantic-review'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def qid(domain, stem):
    return 's_' + hashlib.sha1(('ai-eng\0' + domain + '\0' + stem.strip()).encode()).hexdigest()[:16]

def latency_reference():
    class FixedIds(IdGenerator):
        def __init__(self):
            self.next_span = 0
        def generate_span_id(self):
            self.next_span += 1
            return self.next_span
        def generate_trace_id(self):
            return 1
    exporter = InMemorySpanExporter()
    provider = TracerProvider(id_generator=FixedIds())
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    tracer = provider.get_tracer('question-draft-04')
    base = 1_700_000_000_000_000_000
    root = tracer.start_span('task', start_time=base)
    context = set_span_in_context(root)
    intervals = dict(retrieval=[0, 40], tool_A=[40, 110], tool_B=[40, 100], generation=[110, 150])
    for name, (start, end) in intervals.items():
        span = tracer.start_span(name, context=context, start_time=base + start * 1_000_000)
        span.end(end_time=base + end * 1_000_000)
    root.end(end_time=base + 150_000_000)
    provider.force_flush()
    spans = exporter.get_finished_spans()
    children = [span for span in spans if span.parent is not None]
    assert len(spans) == 5 and len(children) == 4
    assert all(span.parent.span_id == root.get_span_context().span_id for span in children)
    assert all(span.context.trace_id == root.get_span_context().trace_id for span in spans)
    root_ms = next((span.end_time - span.start_time) // 1_000_000 for span in spans if span.name == 'task')
    child_sum = sum((span.end_time - span.start_time) // 1_000_000 for span in children)
    critical_path = 40 + max(70, 60) + 40
    assert root_ms == critical_path == 150 and child_sum == 210
    serialized = [dict(name=span.name, start_ms=(span.start_time - base) // 1_000_000,
        end_ms=(span.end_time - base) // 1_000_000,
        span_id=span.context.span_id, parent_span_id=None if span.parent is None else span.parent.span_id)
        for span in sorted(spans, key=lambda span: span.name)]
    provider.shutdown()
    return dict(sdk=importlib.metadata.version('opentelemetry-sdk'), exported_spans=serialized,
        root_ms=root_ms, sum_child_ms=child_sum, critical_path_ms=critical_path,
        synthetic_timestamps=True, real_collector_or_benchmark=False)

def cache_reference():
    rows = [dict(requests=n, cache_cost=4 + (n - 1), plain_cost=2 * n) for n in range(1, 6)]
    break_even = next(row['requests'] for row in rows if row['cache_cost'] <= row['plain_cost'])
    strictly_cheaper = next(row['requests'] for row in rows if row['cache_cost'] < row['plain_cost'])
    assert break_even == 3 and strictly_cheaper == 4
    return dict(prices_are_synthetic=True, rows=rows, minimum_not_more_expensive=break_even,
        minimum_strictly_cheaper=strictly_cheaper, real_provider_usage=False)

def sampling_reference():
    success = [dict(task_id=f'S{n}', status='success') for n in range(1, 7)]
    first = success
    second = success + [dict(task_id=f'F{n}', status='failed') for n in range(1, 95)]
    export = lambda rows: [row for row in rows if row['status'] == 'success']
    assert export(first) == export(second) == success
    true_rates = [Fraction(len(export(rows)), len(rows)) for rows in [first, second]]
    assert true_rates == [Fraction(1), Fraction(3, 50)]
    return dict(exported_task_ids=[row['task_id'] for row in success],
        both_exported_success_rates='1', possible_total_task_counts=[6, 100],
        possible_population_success_rates=list(map(str, true_rates)),
        outcome_conditioned_fixture=True, real_sampler_configuration_tested=False)

def paired_reference():
    # (old_A_correct, new_B_correct): two wins, one loss, three ties for B.
    pairs = [(False, True), (False, True), (True, False), (True, True), (True, True), (False, False)]
    wins = sum(new and not old for old, new in pairs)
    losses = sum(old and not new for old, new in pairs)
    ties = sum(old == new for old, new in pairs)
    score = (Fraction(wins) + Fraction(ties, 2)) / len(pairs)
    new_accuracy = Fraction(sum(new for _old, new in pairs), len(pairs))
    assert (wins, losses, ties) == (2, 1, 3) and score == Fraction(7, 12)
    assert new_accuracy == Fraction(2, 3) and new_accuracy != score
    return dict(pairs=pairs, wins=wins, losses=losses, ties=ties,
        half_credit_score=str(score), new_absolute_accuracy=str(new_accuracy),
        statistical_significance_tested=False, live_judge_used=False)

def cypher_reference(drafts):
    run = str(uuid.uuid4())
    by_pair = {draft['semantic_pair']: draft for draft in drafts}
    path_query = "MATCH (:Person {id:'A'})-[:KNOWS*2]->(b:Person) RETURN b.id"
    static_query = "MATCH (p:Person {id:'P'}) RETURN p.field"
    dynamic_query = "MATCH (p:Person {id:'P'}) RETURN p[$field]"
    assert path_query in by_pair[27]['question']['stem']
    assert static_query in by_pair[28]['question']['stem'] and dynamic_query in by_pair[28]['question']['stem']
    with GraphDatabase.driver('bolt://127.0.0.1:17687', auth=None, connection_timeout=10) as driver:
        driver.verify_connectivity()
        with driver.session(database='neo4j') as session:
            def rows(query, **params):
                return session.run(query, params).values()
            assert rows('MATCH(n) RETURN count(n)') == [[0]], 'Require the dedicated empty test database'
            assert rows('SHOW CONSTRAINTS YIELD name RETURN name') == [], 'Do not touch preexisting constraints'
            engine = rows('CALL dbms.components() YIELD name,versions,edition RETURN name,versions,edition')
            try:
                rows('''CREATE
                    (a:Person:Draft04Graph {id:'A',run:$run}),
                    (b:Person:Draft04Graph {id:'B',run:$run}),
                    (c:Person:Draft04Graph {id:'C',run:$run}),
                    (d:Person:Draft04Graph {id:'D',run:$run}),
                    (p:Person:Draft04Graph {id:'P',name:'Lan',field:'legacy',run:$run}),
                    (a)-[:KNOWS]->(b),(a)-[:KNOWS]->(c),(b)-[:KNOWS]->(d),(c)-[:KNOWS]->(d)''', run=run)
                bag = sorted(row[0] for row in rows(path_query))
                distinct_query = path_query.replace('RETURN b.id', 'RETURN DISTINCT b.id')
                distinct = sorted(row[0] for row in rows(distinct_query))
                assert bag == ['D', 'D'] and distinct == ['D']
                # Cross-check explicit paths, not just an expected duplicate count.
                paths = sorted(row[0] for row in rows("MATCH p=(:Person {id:'A'})-[:KNOWS*2]->(:Person) RETURN [n IN nodes(p)|n.id]"))
                assert paths == [['A', 'B', 'D'], ['A', 'C', 'D']]
                static_value = rows(static_query)
                dynamic_value = rows(dynamic_query, field='name')
                missing = rows(dynamic_query, field='absent')
                assert static_value == [['legacy']] and dynamic_value == [['Lan']] and missing == [[None]]
                result = dict(engine=engine,
                    path_case=dict(query=path_query, rows=bag, distinct_query=distinct_query,
                        distinct_rows=distinct, explicit_paths=paths),
                    property_case=dict(static_query=static_query, static_rows=static_value,
                        dynamic_query=dynamic_query, field_parameter='name', dynamic_rows=dynamic_value,
                        absent_property_rows=missing), run_scoped_nodes=True)
            finally:
                rows('MATCH(n:Draft04Graph {run:$run}) DETACH DELETE n', run=run)
                assert rows('MATCH(n) RETURN count(n)') == [[0]]
                assert rows('SHOW CONSTRAINTS YIELD name RETURN name') == []
    result['cleanup_remaining_nodes'] = 0
    return result

def rdf_reference():
    prefix = '@prefix ex: <urn:example:> .\n'
    first = Graph().parse(data=prefix + '_:b0 ex:name "Lan" .', format='turtle')
    second = Graph().parse(data=prefix + '_:b0 ex:name "Binh" .', format='turtle')
    first_subjects, second_subjects = set(first.subjects()), set(second.subjects())
    assert len(first_subjects) == len(second_subjects) == 1
    assert all(isinstance(subject, BNode) for subject in first_subjects | second_subjects)
    assert first_subjects.isdisjoint(second_subjects)
    merged = first + second
    assert len(merged) == 2 and len(set(merged.subjects())) == 2
    names = sorted(str(row.name) for row in merged.query('SELECT ?name WHERE { ?s <urn:example:name> ?name }'))
    assert names == ['Binh', 'Lan']
    unsafe = Graph()
    for _subject, predicate, value in merged:
        unsafe.add((BNode('b0'), predicate, value))
    assert len(set(unsafe.subjects())) == 1
    iri_first = Graph().parse(data=prefix + 'ex:p1 ex:name "Lan" .', format='turtle')
    iri_second = Graph().parse(data=prefix + 'ex:p1 ex:name "Binh" .', format='turtle')
    iri_union = iri_first + iri_second
    assert len(set(iri_union.subjects())) == 1 and len(iri_union) == 2
    return dict(rdflib=importlib.metadata.version('rdflib'),
        independent_turtle_documents_have_same_local_label=True,
        parser_subject_scopes_disjoint=True, merged_subjects=2, merged_triples=2,
        sparql_names=names, unsafe_manual_relabel_subjects=1,
        same_explicit_iri_subjects=1, same_explicit_iri_triples=2,
        business_entity_identity_proven=False, reasoner_run=False)

def verify():
    path = ROOT / 'question-replacement-drafts-04.json'
    draft_doc = read(path)
    assert not draft_doc['approval_received'] and not draft_doc['applied']
    ledger_path = OUT / 'ledger-01.json'
    ledger = read(ledger_path)
    assert all(sha(ROOT / name) == digest for name, digest in ledger['source_sha256'].items())
    current = {row['id']: row for row in ledger['questions']}
    used_old, used_new = set(), set(current)
    previous = {}
    all_pairs = set()
    for number, receipt_name in [(1, 'replacement-drafts-01-v2.json'), (2, 'replacement-drafts-02.json'), (3, 'replacement-drafts-03-final.json')]:
        prior_path = ROOT / f'question-replacement-drafts-{number:02d}.json'
        prior = read(prior_path)
        receipt_path = OUT / receipt_name
        proof = read(receipt_path)
        assert proof['passed'] and proof.get('draft_sha256', proof.get('drafts_sha256')) == sha(prior_path)
        previous[prior_path.name] = dict(draft_sha256=sha(prior_path), receipt=receipt_name, receipt_sha256=sha(receipt_path))
        for draft in prior['drafts']:
            old = current[draft['old_id']]
            used_old.add(draft['old_id'])
            new_id = qid(old['id_domain'], draft['question']['stem'])
            assert new_id not in used_new
            used_new.add(new_id)
            assert proof['mappings'][prior['drafts'].index(draft)]['proposed_new_id'] == new_id
            all_pairs.add(draft['semantic_pair'])
    assert len(used_old) == 22 and len(all_pairs) == 22
    mappings = []
    for draft in draft_doc['drafts']:
        old = current[draft['old_id']]
        question = draft['question']
        assert old['bank'] == draft['bank'] and old['number'] == draft['number']
        assert question['type'] == old['question']['type'] == 'single'
        assert question['difficulty'] == old['question']['difficulty']
        assert len(question['options']) == len(set(question['options'])) == 4 and 0 <= question['answer'] < 4
        assert all((ROOT / target).exists() for target in draft['prerequisite_targets'])
        assert draft['old_id'] not in used_old and draft['semantic_pair'] not in all_pairs
        assert ledger['pair_rows'][draft['semantic_pair'] - 1]['candidate_replace']['id'] == draft['old_id']
        used_old.add(draft['old_id'])
        all_pairs.add(draft['semantic_pair'])
        new_id = qid(old['id_domain'], question['stem'])
        assert new_id not in used_new
        used_new.add(new_id)
        mappings.append(dict(bank=draft['bank'], number=draft['number'], old_id=draft['old_id'],
            proposed_new_id=new_id, new_question=question, prerequisite_status=draft['prerequisite_status']))
    assert len(mappings) == 7 and len(used_old) == 29 and all_pairs == set(range(1, 30))
    observations = {'23': latency_reference(), '24': cache_reference(), '25': sampling_reference(),
        '26': paired_reference(), 'cypher': cypher_reference(draft_doc['drafts']), '29': rdf_reference()}
    assert all(sha(ROOT / name) == digest for name, digest in ledger['source_sha256'].items())
    result = dict(passed=True, python=platform.python_version(), source_sha256=ledger['source_sha256'],
        draft_sha256=sha(path), helper_sha256=sha(Path(__file__)), semantic_ledger_sha256=sha(ledger_path),
        previous_batches=previous, mappings=mappings, observations=observations,
        draft_oracles_covered=7, runtime_groups=6, full_previous_pair_drafts_written=29,
        remaining_unwritten_drafts_in_previous_pairs=0, current_question_ids_changed=0,
        study_file_changes=0, approval_received=False, applied=False, prerequisites_applied=False,
        semantic_replacement_acceptance_complete=False, cross_bank_semantic_audit_complete=False,
        seeded=False, deployed=False,
        limits=['OTel SDK/exporter is real; timestamps, prices, labels and task ledgers are synthetic, not production telemetry or current provider prices.',
            'Real Neo4j Cypher and RDFLib/SPARQL parsing on tiny synthetic fixtures; no GraphRAG extraction, LLM call or benchmark.',
            'Cypher cleanup is scoped to this run; process shutdown is a separate post-run check.',
            'No UI/worker grading for unapplied drafts; distinct IDs/stems do not prove full semantic uniqueness.'])
    return json.loads(json.dumps(result, ensure_ascii=False))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = verify()
    target = OUT / 'replacement-drafts-04.json'
    if args.check:
        assert read(target) == result
    else:
        assert not target.exists(), 'Preserve previous receipts'
        target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, drafts=7, draft_oracles=7, runtime_groups=6,
        total_drafts=29, current_question_ids_changed=0, applied=False)))
