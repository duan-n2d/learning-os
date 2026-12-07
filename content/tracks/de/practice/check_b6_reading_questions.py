"""Verify phase320 source scope,prefix preservation and real worker/UI coverage."""
from pathlib import Path
from collections import Counter
import hashlib,json,subprocess,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
from add_b6_reading_questions import PACKETS,META,GLOSSES
from apply_b5_path import clean

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'


def read(name):
    return json.loads((E/name).read_text(encoding='utf-8'))


def frozen(current,name):
    path=E/name
    if not path.exists():
        assert current_question_count()==320,'Missing phase320 evidence'
        path.write_bytes((E/current).read_bytes())
    return read(name)


def question_id(domain,q):
    return 's_'+hashlib.sha1(('de\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]


def main():
    bank,hashes=bank_at_question_batch('b6-reading')
    log=read('b6-reading-question-additions.json')
    assert (log['questions_before'],log['questions_after'],log['questions_added'])==(310,320,10)
    before_ids=set();after_ids=set()
    for f in log['files']:
        old=yaml.safe_load(f['before_text']);new=bank[f['path']]
        assert new['questions'][:len(old['questions'])]==old['questions']
        for ids,doc in [(before_ids,old),(after_ids,new)]:
            ids.update(question_id(doc['domain'],q) for q in doc['questions'])
    assert len(before_ids)==310 and len(after_ids)==320 and before_ids<=after_ids
    assert after_ids-before_ids==set(log['new_ids'])
    assert [r['row'] for r in log['rows']]==list(range(91,101))
    assert [sum(r['question']['difficulty']==i for r in log['rows']) for i in [1,2,3]]==[1,4,5]
    assert Counter(r['passage_group'] for r in log['rows'])==Counter({g:2 for g in PACKETS})
    assert len(PACKETS)==5 and sum(len(texts) for texts in PACKETS.values())==10
    for row in log['rows']:
        group=row['passage_group'];q=row['question']
        assert row['source_text_ids']==[label for label,_ in PACKETS[group]]
        assert set(row['assessed_source_ids'])<=set(row['source_text_ids'])
        assert clean(META[group]) in q['stem'] and clean(GLOSSES[group]) in q['stem']
        for label,text in PACKETS[group]:
            assert clean(label+': '+text) in q['stem']
        assert all((R/source).is_file() for source in row['source'].split('; '))
        assert row['primary_stage']=='B6' and row['remediation_lesson']=='reading-practice'
    assert log['rows'][0]['assessed_source_ids']==['O-1']
    assert log['rows'][8]['assessed_source_ids']==['S-1']
    assert log['rows'][9]['assessed_source_ids']==['S-1','S-2']
    stems=[' '.join(q['stem'].casefold().split()) for d in bank.values() for q in d['questions']]
    assert len(stems)==len(set(stems))==320

    reading=bank['questions/reading.yaml']['questions']
    assert len(reading)==100
    groups={}
    for n,q in enumerate(reading,1):
        parts=q['stem'].rsplit('\n\n',1);assert len(parts)==2
        prefix=' '.join(parts[0].split());groups.setdefault(prefix,[]).append(n)
    before_groups={prefix:rows for prefix,rows in groups.items() if rows[0]<=90}
    assert len(before_groups)==27 and sum(len(rows) for rows in before_groups.values())==90
    assert len(groups)==32
    new_groups={prefix:rows for prefix,rows in groups.items() if rows[0]>=91}
    assert sorted(new_groups.values())==[[91,92],[93,94],[95,96],[97,98],[99,100]]
    catalog=dict(scope='Reading phase100:exact source-prefix grouping;not a semantic duplicate verdict',
                 reading_questions=100,source_prefix_groups=32,prior_groups=27,new_dossiers=5,
                 new_source_blocks=10,source_sha256=hashes['reading'],
                 groups=[dict(rows=rows,prefix_sha256=hashlib.sha256(prefix.encode()).hexdigest()) for prefix,rows in groups.items()],
                 new_dossier_words={g:sum(len(text.split()) for _,text in texts) for g,texts in PACKETS.items()},
                 seeded=False,deployed=False)
    (E/'b6-reading-source-catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

    # Reuse existing question UI evidence only while the app and dependencies match that baseline.
    changes=subprocess.check_output(['git','diff','--name-only','b74da4c','--','src','shared','public','package.json','package-lock.json'],cwd=R.parents[2],text=True)
    assert not changes.strip(),'Product UI or dependencies changed;render the full current bank before reusing old UI evidence'
    worker=frozen('bank-worker-grading-check.json','b6-reading-bank-worker-grading-check.json')
    assert worker['passed'] and worker['questions']==320 and worker['main_grading_calls']==640
    assert worker['source_sha256']==hashes and worker['external_api_calls']==worker['database_writes']==0
    previous_worker=read('b6-vocab-bank-worker-grading-check.json')
    for f in log['files']:
        assert previous_worker['source_sha256'][yaml.safe_load(f['before_text'])['domain']]==f['before_sha256']
    previous_reports=[read(name) for name in ['b6-grammar-a-bank-render-check.json',
                      'b6-grammar-b-bank-target-render-check.json','b6-vocab-bank-target-render-check.json']]
    assert all(p['passed'] and not p['page_errors'] and p['real_writes']==0 for p in previous_reports)
    old_rows=[row for proof in previous_reports for row in proof['rows']]
    assert len(old_rows)==930 and {(r['id'],r['mode']) for r in old_rows}=={
        (sid,mode) for sid in before_ids for mode in ['desktop','mobile','dark']}
    target=read('b6-reading-bank-target-render-check.json')
    assert target['passed'] and not target['page_errors'] and target['real_writes']==0
    assert target['only_batch']=='b6-reading' and target['questions']==10 and target['total_bank_questions']==320
    assert target['source_sha256']==hashes and len(target['rows'])==30
    assert {(r['id'],r['mode']) for r in target['rows']}=={
        (sid,mode) for sid in log['new_ids'] for mode in ['desktop','mobile','dark']}
    assert all(r['screenshot'] and (E/r['screenshot']).is_file() for r in target['rows'])
    covered=old_rows+target['rows']
    assert len(covered)==960 and all(not r['page_overflow'] for r in covered)
    assert {(r['id'],r['mode']) for r in covered}=={
        (sid,mode) for sid in after_ids for mode in ['desktop','mobile','dark']}

    mapped=frozen('bank-stage-map.json','b6-reading-bank-stage-map.json')
    assert mapped['current_rows']==320 and mapped['planned_additions']==10
    row=next(m for m in mapped['matrix'] if m['stage']=='B6' and m['domain']=='reading')
    assert row['current']==row['target']==[1,4,5] and row['additions_if_pending_resolved']==[0,0,0]
    result=dict(passed=True,scope='Reading phase320;310 prior rows unchanged;source-scoped dossiers and source-matched UI coverage',
                phase_questions=320,actual_current_bank_rows=current_question_count(),old_rows_compared=310,
                old_rows_changed=0,old_ids_changed=0,new_questions=10,new_difficulty=[1,4,5],
                current_difficulty=[88,169,63],reading_questions=100,new_dossiers=5,new_source_blocks=10,
                reading_source_prefix_groups=32,prior_source_prefix_groups=27,
                worker_grading_calls=640,essay_stub_delegations=10,prior_unchanged_presentations=930,
                final_new_item_presentations=30,combined_current_source_presentations=960,
                ui_baseline='b74da4c',continuous_full_bank_run_claimed=False,
                b6_reading_inventory=[1,4,5],b6_reading_remaining=0,b6_remaining=10,
                new_library=0,new_learn=0,new_decks=0,new_path_lessons=0,
                pending_old_stems=10,original_semantic_groups_pending=3,
                language_quality_automatically_proven=False,empirical_item_difficulty_measured=False,
                automatic_stage_filter_implemented=False,real_writes=0,seeded=False,deployed=False,full_track_complete=False)
    (E/'b6-reading-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':
    main()
