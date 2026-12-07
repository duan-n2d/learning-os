"""Verify capstone append integrity and source-matched worker/browser evidence."""
from pathlib import Path
import hashlib,json,subprocess,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'

def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
def sid(domain,q):return 's_'+hashlib.sha1(('de\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
def freeze(current,name):
    if not (E/name).exists():
        assert current_question_count()==330
        (E/name).write_bytes((E/current).read_bytes())
    return read(name)

def main():
    # Refactoring the task builder must not rewrite the already-reviewed B5 tasks.
    from add_b5_writing_questions import T
    from apply_b5_path import clean
    old_factory_rows=read('b5-writing-question-additions.json')['rows']
    assert len(T)==len(old_factory_rows)==7
    for authored,saved in zip(T,old_factory_rows):
        assert {k:clean(v) if isinstance(v,str) else v for k,v in authored['question'].items()}==saved['question']
    bank,hashes=bank_at_question_batch('b6-writing')
    log=read('b6-writing-question-additions.json');old_ids=set();new_ids=set()
    assert (log['questions_before'],log['questions_added'],log['questions_after'])==(320,10,330)
    for f in log['files']:
        old=yaml.safe_load(f['before_text']);new=bank[f['path']]
        assert new['questions'][:len(old['questions'])]==old['questions']
        old_ids.update(sid(old['domain'],q) for q in old['questions'])
        new_ids.update(sid(new['domain'],q) for q in new['questions'])
    assert len(old_ids)==320 and len(new_ids)==330 and old_ids<=new_ids
    assert new_ids-old_ids==set(log['new_ids'])
    assert [r['row'] for r in log['rows']]==list(range(11,21))
    assert [sum(r['question']['difficulty']==d for r in log['rows']) for d in (1,2,3)]==[1,4,5]
    response_counts=[]
    for r in log['rows']:
        q=r['question'];n=len(r['practice_response'].split())
        assert set(q)=={'type','difficulty','stem','answer','explanation'} and q['type']=='essay'
        assert r['word_min']<=n<=r['word_max'] and 5<=len(r['self_check'])<=8
        assert len(r['required_points'])>=3
        assert sum(p['points'] for p in r['required_points'])==3
        assert all(p['points']>0 for p in r['required_points'])
        assert r['primary_stage']=='B6' and r['remediation_lesson']=='writing-email'
        assert all((R/p).is_file() for p in r['source'].split('; '))
        if r.get('output_parts')==2:
            assert 'A:' in r['practice_response'] and 'B:' in r['practice_response']
        response_counts.append(dict(row=r['row'],words=n,range=[r['word_min'],r['word_max']]))
    assert log['rows'][-1]['reuses_b5_writing_row']==8
    assert len(bank['questions/writing.yaml']['questions'])==20
    changes=subprocess.check_output(['git','diff','--name-only','b74da4c','--','src','shared','public','package.json','package-lock.json'],cwd=R.parents[2],text=True)
    assert not changes.strip(),'App/dependencies changed: refresh full UI evidence'
    worker=freeze('bank-worker-grading-check.json','b6-writing-bank-worker-grading-check.json')
    assert worker['passed'] and worker['questions']==330 and worker['source_sha256']==hashes
    assert worker['main_grading_calls']==660 and worker['essay_rubric_delegations']==20
    assert worker['external_api_calls']==worker['database_writes']==0
    probe={p['id']:p for p in worker['rows']}
    for r in log['rows']:assert probe[r['id']]['good_response']==r['practice_response']
    previous_worker=read('b6-reading-bank-worker-grading-check.json')
    for f in log['files']:
        assert previous_worker['source_sha256'][yaml.safe_load(f['before_text'])['domain']]==f['before_sha256']
    reports=[read(n) for n in ['b6-grammar-a-bank-render-check.json','b6-grammar-b-bank-target-render-check.json',
                              'b6-vocab-bank-target-render-check.json','b6-reading-bank-target-render-check.json']]
    assert all(p['passed'] and not p['page_errors'] and p['real_writes']==0 for p in reports)
    prior=[r for p in reports for r in p['rows']]
    modes=['desktop','mobile','dark']
    assert len(prior)==960 and {(r['id'],r['mode']) for r in prior}=={(i,m) for i in old_ids for m in modes}
    target=read('b6-writing-bank-target-render-check.json')
    assert target['passed'] and target['only_batch']=='b6-writing' and target['questions']==10
    assert target['total_bank_questions']==330 and target['source_sha256']==hashes
    assert not target['page_errors'] and target['real_writes']==0
    assert len(target['rows'])==30
    assert {(r['id'],r['mode']) for r in target['rows']}=={(i,m) for i in log['new_ids'] for m in modes}
    assert all(r['input_type']=='essay' and r['essay_result_is_stub'] and (E/r['screenshot']).is_file() for r in target['rows'])
    covered=prior+target['rows'];assert len(covered)==990 and all(not r['page_overflow'] for r in covered)
    mapped=freeze('bank-stage-map.json','b6-writing-bank-stage-map.json')
    assert mapped['current_rows']==330 and mapped['planned_additions']==0 and mapped['unresolved_reserve']==10
    for row in mapped['matrix']:
        if row['stage']=='B6':assert row['current']==row['target']==[1,4,5]
    result=dict(passed=True,scope='B6 writing phase330;append integrity and cumulative source-matched UI evidence',
                phase_questions=330,actual_current_bank_rows=current_question_count(),old_rows_compared=320,
                old_rows_changed=0,old_ids_changed=0,new_questions=10,new_difficulty=[1,4,5],current_difficulty=[89,173,68],
                writing_questions=20,response_counts=response_counts,prior_b5_factory_questions_compared=7,
                prior_b5_factory_changes=0,worker_grading_calls=660,essay_stub_delegations=20,
                prior_unchanged_presentations=960,final_new_item_presentations=30,combined_current_source_presentations=990,
                ui_baseline='b74da4c',continuous_full_bank_run_claimed=False,b6_remaining=0,
                pending_old_stems=10,original_semantic_groups_pending=3,unresolved_reserve=10,
                language_quality_automatically_proven=False,empirical_item_difficulty_measured=False,
                automatic_stage_filter_implemented=False,real_writes=0,seeded=False,deployed=False,full_track_complete=False)
    (E/'b6-writing-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='response_counts'}))

if __name__=='__main__':main()
