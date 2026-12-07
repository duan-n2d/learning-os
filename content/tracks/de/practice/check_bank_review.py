"""Validate original review,append coverage,passage catalog and ten unapplied proposals."""
from pathlib import Path
import copy,hashlib,json
from question_review_state import verified_bank
from bank_batches import applied_batches,current_question_count,added_question_count,expected_difficulty
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def read(n):return json.loads((E/n).read_text(encoding='utf-8'))
def main():
    bank,stable=verified_bank();manual=read('bank-manual-review.json');pending=read('pending-bank-stem-replacements.json');probe=read('bank-worker-grading-check.json');render=read('bank-render-check.json')
    assert manual['manual_rows_reviewed']==len(manual['rows'])==125 and len(stable['rows'])==40 and len(pending['rows'])==10
    current={(d['domain'],i):q for d in bank.values() for i,q in enumerate(d['questions'])};seen=set()
    difficulty=read('bank-difficulty-review.json');pre_difficulty={(r['domain'],r['index']):r['before'] for r in difficulty['rows']}
    for row in manual['rows']:
        key=(row['domain'],row['row']-1);q=pre_difficulty[key];assert key not in seen;seen.add(key)
        assert row['stem']==q['stem'] and row['question_sha256']==hashlib.sha256(json.dumps(q,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
        assert row['target'] and row['evidence']
    logs=[b['log'] for b in applied_batches()];additions={'rows':[r for log in logs for r in log['rows']]}
    for row in additions['rows']:
        key=(row['domain'],row['index']);assert key not in seen;seen.add(key)
        assert current[key]==row['question'] and row['target'] and row['source'] and row['novelty']
    assert seen==set(current) and len(seen)==current_question_count() and len(manual['reading_passage_groups'])==13 and len(manual['semantic_duplicate_groups'])==3
    simulated=copy.deepcopy(current);pendingkeys=set()
    sid=lambda domain,stem:'s_'+hashlib.sha1(('de\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
    for row in pending['rows']:
        key=(row['domain'],row['index']);assert key not in pendingkeys;pendingkeys.add(key)
        old=current[key];new=row['proposed'];assert old==row['old'] and row['status']=='pending-explicit-approval-not-applied'
        assert row['old_id']==sid(row['domain'],old['stem']) and row['new_id']==sid(row['domain'],new['stem']) and row['old_id']!=row['new_id']
        assert old['type']==new['type']=='single' and old['difficulty']==new['difficulty'] and 0<=new['answer']<len(new['options'])==4
        assert len(new['options'])==len(set(new['options'])) and new['explanation'];simulated[key]=new
    assert not pendingkeys&{('grammar',8),('grammar',9),('grammar',10)}
    ids={sid(d,q['stem']) for (d,i),q in current.items()};future={sid(d,q['stem']) for (d,i),q in simulated.items()}
    assert len(ids)==len(future)==current_question_count() and len(ids&future)==current_question_count()-10 and len(future-ids)==len(ids-future)==10
    for group in manual['semantic_duplicate_groups']:
        d=group['domain'];keep=(d,group['keep']-1);replace=(d,group['replace_proposed']-1)
        assert simulated[keep]==current[keep] and simulated[replace]['stem']!=current[replace]['stem']
    assert simulated[('vocabulary',27)]['options'][simulated[('vocabulary',27)]['answer']]=='Montag' and (4+3)%7==0
    assert 'als'==simulated[('grammar',35)]['options'][simulated[('grammar',35)]['answer']]
    assert 'als' in (R/'library/clause-meaning-and-practice.md').read_text(encoding='utf-8')
    reading=simulated[('reading',32)];assert 'Küche und Bad gemeinsam' in reading['stem'] and reading['options'][reading['answer']]=='Küche und Bad'
    essay_count=sum(q['type']=='essay' for q in current.values())
    assert probe['passed'] and probe['questions']==current_question_count() and probe['main_grading_calls']==2*current_question_count() and probe['essay_rubric_delegations']==essay_count and probe['external_api_calls']==0 and probe['database_writes']==0
    assert render['passed'] and len(render['rows'])==3*current_question_count() and not render['page_errors'] and render['real_writes']==render['external_ai_calls']==0
    previous_sha={f['path']:f['before_sha256'] for f in difficulty['files']}
    for domain,sha in probe['source_sha256'].items():
        assert hashlib.sha256((R/'questions'/(domain+'.yaml')).read_bytes()).hexdigest()==sha==render['source_sha256'][domain]
        assert previous_sha['questions/'+domain+'.yaml']==pending['source_sha256']['questions/'+domain+'.yaml']
    assert {(r['id'],r['mode']) for r in render['rows']}=={(sid(d,q['stem']),mode) for (d,i),q in current.items() for mode in ['desktop','mobile','dark']}
    assert all(r['stem_and_explanation_match_source'] and not r['page_overflow'] for r in render['rows'])
    result={'passed':True,'manual_rows_reviewed':125,'changed_nonstem_rows':40,'current_review_ids_changed':0,'current_unique_ids':125,'unapplied_stem_proposals':10,'semantic_duplicate_groups_pending':3,'reading_contexts':13,'worker_grading_calls':250,'render_presentations':375,'essay_model_quality_tested':False,'external_ai_calls':0,'database_writes':0,'bank_accepted':False,'seeded':False,'deployed':False,'limits':['Mechanical verification is not a guarantee of every linguistic judgment.','Ten pending stems and stage difficulty/coverage work remain.','Essay runtime used a recorded-rubric stub,not a real model or official exam grader.']}
    nonstem_keys={(r['domain'],r['index']) for r in stable['rows']}|{(r['domain'],r['index']) for r in difficulty['rows'] if r['decision']=='change'}
    core=read('b3-core-question-additions.json');assert set(core['new_passages'])=={'A','B','C'}
    assert {g:sum(r.get('passage_group')==g for r in core['rows']) for g in core['new_passages']}=={'A':4,'B':3,'C':3}
    norm=lambda s:' '.join(s.casefold().split())
    old_passages={norm(q['stem'].rsplit('\n\n',1)[0]) for (d,i),q in current.items() if d=='reading' and i<38}
    added_passages=set();catalog={}
    for batch in applied_batches():
        textmap=batch['log'].get('new_passages',{});reading_rows=[r for r in batch['log']['rows'] if r['domain']=='reading']
        if not reading_rows:
            assert not textmap;continue
        assert textmap and all(r.get('passage_group') in textmap for r in reading_rows)
        catalog[batch['slug']]={}
        for group,body in textmap.items():
            key=norm(body);assert key not in added_passages|old_passages
            members=[r for r in reading_rows if r['passage_group']==group]
            assert members and all(key in norm(r['question']['stem']) for r in members)
            added_passages.add(key);catalog[batch['slug']][group]=len(members)
    result.update(manual_rows_reviewed=current_question_count(),original_manual_rows_reviewed=125,new_questions_reviewed=added_question_count(),current_unique_ids=current_question_count(),reading_contexts=13+len(added_passages),original_reading_contexts=13,new_reading_contexts=len(added_passages),reading_contexts_by_append_batch=catalog,worker_grading_calls=2*current_question_count(),render_presentations=3*current_question_count(),changed_nonstem_rows=len(nonstem_keys),previous_stable_field_batch_rows=40,difficulty_labels_reviewed=125,difficulty_labels_changed=4,difficulty_source_chain_verified=True,manual_semantic_review_phase=f'Original125 before four logged difficulty-only edits;{added_question_count()} additions reviewed in separate append receipts')
    result['essay_rubric_delegations']=essay_count
    (E/'bank-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
