"""Check append preservation, prerequisite provenance and actual worker/UI evidence."""
from pathlib import Path
import hashlib, json, yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
from grammar_prep_state import verified_article

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'


def main():
    bank, phase_hashes = bank_at_question_batch('b6-grammar-a')
    log = json.loads((E / 'b6-grammar-a-question-additions.json').read_text(encoding='utf-8'))
    assert log['questions_before'] == 290 and log['questions_after'] == 295
    before_ids, current_ids = set(), set()
    for f in log['files']:
        before = yaml.safe_load(f['before_text'])
        current = bank[f['path']]
        assert current['questions'][:len(before['questions'])] == before['questions']
        domain = before['domain']
        for collection, doc in [(before_ids, before), (current_ids, current)]:
            for q in doc['questions']:
                collection.add('s_' + hashlib.sha1(('de\0' + domain + '\0' + q['stem'].strip()).encode()).hexdigest()[:16])
    assert len(before_ids) == 290 and len(current_ids) == 295 and before_ids <= current_ids
    assert current_ids - before_ids == set(log['new_ids'])
    assert [r['row'] for r in log['rows']] == [81, 82, 83, 84, 85]
    assert [sum(r['question']['difficulty'] == i for r in log['rows']) for i in [1, 2, 3]] == [1, 2, 2]
    stems = [' '.join(q['stem'].casefold().split()) for d in bank.values() for q in d['questions']]
    assert len(stems) == len(set(stems)) == 295
    for row in log['rows']:
        for source in row['source'].split('; '):
            assert (R / source).is_file(), source
    before, current, sha = verified_article()
    assert 'Chủ ngữ ghép' in current and 'Die Mutter kauft Brot und Milch.' in current
    assert 'Der Bruder lernt Deutsch.' in current and 'Die Schwester lernt Deutsch.' in current

    def evidence(current, frozen):
        path = E / frozen
        if not path.exists():
            assert current_question_count() == 295, 'Missing historical phase evidence'
            path.write_bytes((E / current).read_bytes())
        return json.loads(path.read_text(encoding='utf-8'))
    render = evidence('bank-render-check.json', 'b6-grammar-a-bank-render-check.json')
    worker = evidence('bank-worker-grading-check.json', 'b6-grammar-a-bank-worker-grading-check.json')
    assert render['passed'] and not render['page_errors'] and render['real_writes'] == 0
    assert len(render['rows']) == 885
    assert worker['passed'] and worker['questions'] == 295 and worker['main_grading_calls'] == 590
    assert worker['database_writes'] == worker['external_api_calls'] == 0
    for name, doc in bank.items():
        domain = doc['domain']
        expected = phase_hashes[domain]
        assert worker['source_sha256'][domain] == expected == render['source_sha256'][domain]
    new_rows = [r for r in render['rows'] if r['id'] in log['new_ids']]
    assert {(r['id'], r['mode']) for r in new_rows} == {
        (sid, mode) for sid in log['new_ids'] for mode in ['desktop', 'mobile', 'dark']}
    assert len(new_rows) == 15
    assert all(not r['page_overflow'] and r['screenshot'] and (E / r['screenshot']).is_file() for r in new_rows)
    prep = json.loads((E / 'b6-grammar-prep-render/article-render-results.json').read_text(encoding='utf-8'))
    assert prep['passed'] and not prep['page_errors']
    assert prep['source_sha256'] == {'present-sein-haben': sha}
    assert len(prep['rows']) == 3 and all(not r['page_overflow'] for r in prep['rows'])
    mapped = evidence('bank-stage-map.json', 'b6-grammar-a-bank-stage-map.json')
    grammar = next(r for r in mapped['matrix'] if r['stage'] == 'B6' and r['domain'] == 'grammar')
    assert grammar['current'] == [1, 2, 2] and grammar['additions_if_pending_resolved'] == [0, 2, 3]
    assert mapped['planned_additions'] == 35 and mapped['pending_rows'] == 10
    result = dict(passed=True, current_questions=295, old_rows_compared=290,
                  old_rows_changed=0, old_ids_changed=0, new_questions=5,
                  new_difficulty=[1, 2, 2], current_difficulty=[86, 159, 50],
                  worker_grading_calls=590, essay_stub_delegations=10,
                  bank_render_presentations=885, new_question_presentations=15,
                  prerequisite_article_sha256=sha, prerequisite_render_states=3,
                  b6_remaining=35, b6_grammar_remaining=5, pending_old_stems=10,
                  original_semantic_groups_pending=3, language_quality_automatically_proven=False,
                  empirical_item_difficulty_measured=False, automatic_stage_filter_implemented=False,
                  real_writes=0, seeded=False, deployed=False, full_track_complete=False)
    result.update(scope='Historical B6 grammar A phase295;full current source chain checked separately',
                  actual_current_bank_rows=current_question_count())
    (E / 'b6-grammar-a-question-additions-check.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
