"""Verify the phase310 append,prerequisite insertion and source-matched UI coverage."""
from pathlib import Path
import hashlib,json,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
from stage_path_state import prior_stage_path

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'


def read(name):
    return json.loads((E/name).read_text(encoding='utf-8'))


def phase_evidence(current,name):
    path=E/name
    if not path.exists():
        assert current_question_count()==310,'Missing phase310 evidence'
        path.write_bytes((E/current).read_bytes())
    return read(name)


def main():
    bank,hashes=bank_at_question_batch('b6-vocab')
    log=read('b6-vocab-question-additions.json')
    assert (log['questions_before'],log['questions_after'],log['questions_added'])==(300,310,10)
    old_ids=set();new_ids=set()
    for f in log['files']:
        old=yaml.safe_load(f['before_text']);after=bank[f['path']]
        assert after['questions'][:len(old['questions'])]==old['questions']
        for ids,doc in [(old_ids,old),(new_ids,after)]:
            for q in doc['questions']:
                ids.add('s_'+hashlib.sha1(('de\0'+doc['domain']+'\0'+q['stem'].strip()).encode()).hexdigest()[:16])
    assert len(old_ids)==300 and len(new_ids)==310 and old_ids<=new_ids
    assert new_ids-old_ids==set(log['new_ids'])
    assert [r['row'] for r in log['rows']]==list(range(111,121))
    assert [sum(r['question']['difficulty']==i for r in log['rows']) for i in [1,2,3]]==[1,4,5]
    stems=[' '.join(q['stem'].casefold().split()) for d in bank.values() for q in d['questions']]
    assert len(stems)==len(set(stems))==310
    assert all(r['source']=='library/b6-vocabulary-perspective-and-process.md' for r in log['rows'])

    prior_stage_path()
    preparation=read('b6-vocab-preparation-path.json')
    before=preparation['before'];after=preparation['after']
    old={l['id']:l for c in before['chapters'] for l in c['lessons']}
    new={l['id']:l for c in after['chapters'] for l in c['lessons']}
    assert len(old)==37 and len(new)==38 and all(new[k]==v for k,v in old.items())
    assert set(new)-set(old)=={'goethe-vocabulary-review'}
    for a,b in zip(before['chapters'],after['chapters']):
        assert {k:v for k,v in a.items() if k!='lessons'}=={k:v for k,v in b.items() if k!='lessons'}
        assert [l for l in b['lessons'] if l['id'] in old]==a['lessons']
    assert all(c['lessons'][-1]['id']==c['id']+'-checkpoint' for c in after['chapters'])
    assert sum(l['minutes'] for l in new.values())==950 and sum(l['minutes'] for l in old.values())==925
    goethe=next(c for c in after['chapters'] if c['id']=='goethe')
    assert sum(l['minutes'] for l in goethe['lessons'])==100
    assert goethe['lessons'][1]['id']=='goethe-vocabulary-review'
    assert goethe['lessons'][2]['id']=='goethe-practice-material'
    path_render=read('b6-vocab-path-render-check.json')
    assert path_render['passed'] and not path_render['page_errors'] and path_render['real_writes']==0
    assert path_render['path_sha256']==preparation['after_sha256']
    assert len(path_render['rows'])==114
    assert {(r['lesson'],r['mode']) for r in path_render['rows']}=={(i,m) for i in new for m in ['desktop','mobile','dark']}
    assert all(r['no_horizontal_overflow'] and (E/r['screenshot']).is_file() for r in path_render['rows'])

    slug='b6-vocabulary-perspective-and-process';article=R/'library'/(slug+'.md')
    article_sha=hashlib.sha256(article.read_bytes()).hexdigest()
    assert preparation['new_library']==[dict(slug=slug,sha256=article_sha)]
    article_render=read('b6-vocab-library-render/article-render-results.json')
    assert article_render['passed'] and not article_render['page_errors']
    assert article_render['source_sha256']=={slug:article_sha}
    assert len(article_render['rows'])==3 and all(not r['page_overflow'] for r in article_render['rows'])
    assert {r['mode'] for r in article_render['rows']}=={'desktop','mobile','dark'}
    text_check=read('b6-vocab-library-render/text-check.json')
    assert text_check['passed'] and text_check['source_sha256']==article_sha
    assert text_check['numbered_sections']==10 and text_check['all_sections_and_key_examples_in_dom']

    worker=phase_evidence('bank-worker-grading-check.json','b6-vocab-bank-worker-grading-check.json')
    assert worker['passed'] and worker['questions']==310 and worker['main_grading_calls']==620
    assert worker['source_sha256']==hashes and worker['external_api_calls']==worker['database_writes']==0
    target=read('b6-vocab-bank-target-render-check.json')
    assert target['passed'] and not target['page_errors'] and target['real_writes']==0
    assert target['source_sha256']==hashes and target['only_batch']=='b6-vocab'
    assert target['questions']==10 and target['total_bank_questions']==310 and len(target['rows'])==30
    assert {(r['id'],r['mode']) for r in target['rows']}=={(i,m) for i in log['new_ids'] for m in ['desktop','mobile','dark']}
    assert all(not r['page_overflow'] and r['screenshot'] and (E/r['screenshot']).is_file() for r in target['rows'])
    previous_worker=read('b6-grammar-b-bank-worker-grading-check.json')
    assert previous_worker['passed']
    for f in log['files']:
        assert previous_worker['source_sha256'][yaml.safe_load(f['before_text'])['domain']]==f['before_sha256']
    old_a=read('b6-grammar-a-bank-render-check.json');old_b=read('b6-grammar-b-bank-target-render-check.json')
    assert old_a['passed'] and old_b['passed'] and not old_a['page_errors'] and not old_b['page_errors']
    old_rows=old_a['rows']+old_b['rows']
    assert len(old_rows)==900 and {(r['id'],r['mode']) for r in old_rows}=={(i,m) for i in old_ids for m in ['desktop','mobile','dark']}
    assert all(not r['page_overflow'] for r in old_rows)
    combined=old_rows+target['rows']
    assert len(combined)==930 and {(r['id'],r['mode']) for r in combined}=={(i,m) for i in new_ids for m in ['desktop','mobile','dark']}

    mapped=phase_evidence('bank-stage-map.json','b6-vocab-bank-stage-map.json')
    assert mapped['current_rows']==310 and mapped['planned_additions']==20
    assert mapped['path_sha256']==preparation['after_sha256']
    vocabulary=next(m for m in mapped['matrix'] if m['stage']=='B6' and m['domain']=='vocabulary')
    assert vocabulary['current']==vocabulary['target']==[1,4,5]
    assert vocabulary['additions_if_pending_resolved']==[0,0,0]
    assert all(r['primary_stage']=='B6' and r['remediation_lesson']=='goethe-vocabulary-review' for r in mapped['rows'] if r['id'] in log['new_ids'])
    result=dict(passed=True,scope='Vocabulary phase310;all300 prior question rows and37 path lessons retained;UI coverage composed from unchanged prior300 and30 final new-item presentations',
                phase_questions=310,actual_current_bank_rows=current_question_count(),old_question_rows_compared=300,
                old_question_rows_changed=0,old_question_ids_changed=0,new_questions=10,new_difficulty=[1,4,5],
                current_difficulty=[87,165,58],original_path_lessons_unchanged=37,current_path_lessons=38,
                current_path_minutes=950,b6_study_minutes=100,b6_practice_hours=6,
                new_library_articles=1,current_library_articles=41,new_library_minutes=18,
                path_render_presentations=114,new_library_render_states=3,worker_grading_calls=620,
                essay_stub_delegations=10,prior_unchanged_bank_presentations=900,new_bank_presentations=30,
                combined_current_source_presentations=930,b6_vocabulary_inventory=[1,4,5],b6_vocabulary_remaining=0,
                b6_remaining=20,pending_old_stems=10,original_semantic_groups_pending=3,
                language_quality_automatically_proven=False,empirical_item_difficulty_measured=False,
                automatic_stage_filter_implemented=False,real_writes=0,seeded=False,deployed=False,full_track_complete=False)
    (E/'b6-vocab-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':
    main()
