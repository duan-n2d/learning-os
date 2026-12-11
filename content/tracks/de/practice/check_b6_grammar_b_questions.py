"""Verify phase300, combining unchanged phase295 UI evidence with the five final new items."""
from pathlib import Path
import hashlib, json, yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
from question_word_prep_state import verified_article

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'


def read(name):
    return json.loads((E / name).read_text(encoding='utf-8'))


def frozen(current, name):
    path = E / name
    if not path.exists():
        assert current_question_count() == 300, 'Missing phase300 evidence'
        path.write_bytes((E / current).read_bytes())
    return read(name)


def main():
    bank, hashes = bank_at_question_batch('b6-grammar-b')
    log = read('b6-grammar-b-question-additions.json')
    assert log['questions_before'] == 295 and log['questions_after'] == 300
    before_ids, current_ids = set(), set()
    for f in log['files']:
        before = yaml.safe_load(f['before_text'])
        after = bank[f['path']]
        assert after['questions'][:len(before['questions'])] == before['questions']
        for ids, doc in [(before_ids, before), (current_ids, after)]:
            for q in doc['questions']:
                ids.add('s_' + hashlib.sha1(('de\0'+doc['domain']+'\0'+q['stem'].strip()).encode()).hexdigest()[:16])
    assert len(before_ids) == 295 and len(current_ids) == 300
    assert before_ids <= current_ids and current_ids-before_ids == set(log['new_ids'])
    assert [r['row'] for r in log['rows']] == [86, 87, 88, 89, 90]
    assert [sum(r['question']['difficulty'] == i for r in log['rows']) for i in [1, 2, 3]] == [0, 2, 3]
    stems = [' '.join(q['stem'].casefold().split()) for d in bank.values() for q in d['questions']]
    assert len(stems) == len(set(stems)) == 300
    for row in log['rows']:
        assert all((R/source).is_file() for source in row['source'].split('; '))

    draft = read('b6-grammar-b-question-additions-before-wording-fix.json')
    correction = log['unpublished_wording_correction']
    assert correction['old_id'] == draft['rows'][-1]['id']
    assert correction['new_id'] == log['rows'][-1]['id']
    assert correction['old_id'] not in before_ids and correction['new_id'] not in before_ids
    assert draft['rows'][:-1] == log['rows'][:-1]
    assert {k:v for k,v in correction['old_question'].items() if k!='stem'} == {
        k:v for k,v in correction['new_question'].items() if k!='stem'}

    worker = frozen('bank-worker-grading-check.json', 'b6-grammar-b-bank-worker-grading-check.json')
    assert worker['passed'] and worker['questions'] == 300 and worker['main_grading_calls'] == 600
    assert worker['database_writes'] == worker['external_api_calls'] == 0
    assert worker['source_sha256'] == hashes
    earlier = read('b6-grammar-a-bank-render-check.json')
    target = read('b6-grammar-b-bank-target-render-check.json')
    assert earlier['passed'] and not earlier['page_errors'] and earlier['real_writes'] == 0
    assert len(earlier['rows']) == 885 and {r['id'] for r in earlier['rows']} == before_ids
    for f in log['files']:
        assert earlier['source_sha256'][yaml.safe_load(f['before_text'])['domain']] == f['before_sha256']
    assert target['passed'] and not target['page_errors'] and target['real_writes'] == 0
    assert target['only_batch'] == 'b6-grammar-b' and target['questions'] == 5 and target['total_bank_questions'] == 300
    assert target['source_sha256'] == hashes and len(target['rows']) == 15
    assert {(r['id'],r['mode']) for r in target['rows']} == {
        (sid,mode) for sid in log['new_ids'] for mode in ['desktop','mobile','dark']}
    assert all(not r['page_overflow'] and r['screenshot'] and (E/r['screenshot']).is_file() for r in target['rows'])
    covered = earlier['rows'] + target['rows']
    assert len(covered) == 900 and {(r['id'],r['mode']) for r in covered} == {
        (sid,mode) for sid in current_ids for mode in ['desktop','mobile','dark']}
    assert all(not r['page_overflow'] for r in covered)

    _, article, sha = verified_article()
    assert 'wer die E-Mail geschrieben hat' in article and 'wem Lan die Nachricht geschickt hat' in article
    prep = read('b6-grammar-b-prep-render/article-render-results.json')
    assert prep['passed'] and not prep['page_errors'] and prep['source_sha256'] == {'clause-meaning-and-practice':sha}
    assert len(prep['rows']) == 3 and all(not r['page_overflow'] for r in prep['rows'])
    mapped = frozen('bank-stage-map.json', 'b6-grammar-b-bank-stage-map.json')
    assert mapped['current_rows'] == 300
    grammar = next(m for m in mapped['matrix'] if m['stage']=='B6' and m['domain']=='grammar')
    assert grammar['current'] == grammar['target'] == [1,4,5]
    assert grammar['additions_if_pending_resolved'] == [0,0,0] and mapped['planned_additions'] == 30
    result = dict(passed=True, scope='B6 grammar B phase300;all295 earlier rows unchanged;UI coverage combines phase295 with15 final new-item presentations,not a continuous new300-question run',
                  actual_current_bank_rows=current_question_count(), phase_questions=300,
                  old_rows_compared=295, old_rows_changed=0, old_ids_changed=0,
                  new_questions=5, new_difficulty=[0,2,3], current_difficulty=[86,161,53],
                  worker_grading_calls=600, essay_stub_delegations=10,
                  earlier_unchanged_presentations=885, final_new_item_presentations=15,
                  combined_current_source_presentations=900,
                  b6_grammar_inventory=[1,4,5], b6_grammar_remaining=0, b6_remaining=30,
                  prerequisite_article_sha256=sha, prerequisite_render_states=3,
                  pending_old_stems=10, original_semantic_groups_pending=3,
                  language_quality_automatically_proven=False, empirical_item_difficulty_measured=False,
                  automatic_stage_filter_implemented=False, real_writes=0,
                  seeded=False, deployed=False, full_track_complete=False)
    (E/'b6-grammar-b-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
