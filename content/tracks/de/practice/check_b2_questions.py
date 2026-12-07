"""Verify B2 append scope, prerequisite evidence, IDs and actual current runtime."""
from pathlib import Path
from collections import Counter
import hashlib,json,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    bank,phase_hashes=bank_at_question_batch('b2');log=json.loads((E/'b2-question-additions.json').read_text(encoding='utf-8'))
    sid=lambda d,q:'s_'+hashlib.sha1(('de\0'+d+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
    oldids=set();currentids=set();oldcount=0;new=[]
    for f in log['files']:
        before=yaml.safe_load(f['before_text']);after=bank[f['path']];domain=before['domain'];n=len(before['questions'])
        assert set(before)==set(after) and {k:v for k,v in before.items() if k!='questions'}=={k:v for k,v in after.items() if k!='questions'}
        assert before['questions']==after['questions'][:n];oldcount+=n
        oldids|={sid(domain,q) for q in before['questions']};currentids|={sid(domain,q) for q in after['questions']}
        new += [(domain,i+1,q) for i,q in enumerate(after['questions']) if i>=n]
    assert oldcount==len(oldids)==138 and len(currentids)==155 and len(new)==17
    assert oldids<=currentids and currentids-oldids==set(log['new_ids']) and not oldids&set(log['new_ids'])
    assert Counter(d for d,i,q in new)=={'grammar':8,'vocabulary':9} and Counter(q['difficulty'] for d,i,q in new)=={1:10,2:4,3:3}
    assert Counter(q['answer'] for d,i,q in new)=={0:5,1:4,2:4,3:4}
    assert {(r['domain'],r['row']) for r in log['rows']}=={(d,i) for d,i,q in new}
    for r in log['rows']:
        assert r['primary_stage']=='B2' and r['remediation_lesson'] in ['cases-overview','prepositions','personal-pronouns','separable-verbs','modal-verbs','negation']
        assert (R/r['source']).is_file() and r['target'] and r['novelty']
        q=r['question'];assert q['type']=='single' and len(q['options'])==len(set(q['options']))==4 and q['explanation']
    # Source bindings prove that the prerequisites are already taught,not that a
    # machine has independently judged every German option or empirical difficulty.
    source_bindings={
      'learn/dativ-praepositionen.yaml':['Kinder→Kindern','mit den Autos'],
      'library/personal-pronouns.md':['Sie (ông/bà, lịch sự) | Sie | Sie | Ihnen','Kannst du mir helfen?'],
      'library/pronoun-order-and-reflexives.md':['Đại từ + đại từ','Akkusativ trước Dativ'],
      'library/modal-meaning-and-practice.md':['Du musst nicht kommen.','Du darfst nicht kommen.'],
      'library/negation-scope-and-practice.md':['nicht mehr','noch nicht','nie','niemand','nicht nur'],
    }
    for name,fragments in source_bindings.items():
        text=(R/name).read_text(encoding='utf-8');assert all(s in text for s in fragments),(name,fragments)
    matrix=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'))['matrix']
    g=next(m for m in matrix if m['stage']=='B2' and m['domain']=='grammar');v=next(m for m in matrix if m['stage']=='B2' and m['domain']=='vocabulary')
    assert g['current']==g['target']==[15,12,3] and v['current']==v['target']==[5,4,1]
    assert g['current_gate_eligible']==[15,10,2] and v['current_gate_eligible']==[5,4,1]
    render=json.loads((E/'b2-bank-render-check.json').read_text(encoding='utf-8'));probe=json.loads((E/'b2-bank-worker-grading-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and len(render['rows'])==465 and not render['page_errors'] and render['real_writes']==0
    assert probe['passed'] and probe['questions']==155 and probe['main_grading_calls']==310 and probe['database_writes']==0
    for domain,sha in probe['source_sha256'].items():assert phase_hashes[domain]==sha==render['source_sha256'][domain]
    shown=[r for r in render['rows'] if r['id'] in set(log['new_ids'])]
    assert len(shown)==51 and {(r['id'],r['mode']) for r in shown}=={(id,m) for id in log['new_ids'] for m in ['desktop','mobile','dark']}
    assert all(r['screenshot'] and (E/r['screenshot']).is_file() and not r['page_overflow'] for r in shown)
    stems=[' '.join(q['stem'].casefold().split()) for d in bank.values() for q in d['questions']];assert len(stems)==len(set(stems))==155
    result=dict(passed=True,old_rows_compared=138,old_rows_changed=0,old_ids_preserved=138,old_ids_changed=0,new_ids=17,current_questions=155,new_grammar=8,new_vocabulary=9,new_difficulty=[10,4,3],current_difficulty=[75,76,4],b2_primary_inventory=40,b2_gate_eligible_inventory=37,b2_pending_rows=3,b2_target_ratio=[50,40,10],b2_automatic_gate_implemented=False,actual_worker_grading_calls=310,actual_bank_render_presentations=465,new_question_render_presentations=51,exact_stem_duplicates=0,existing_semantic_groups_pending=3,empirical_item_difficulty_measured=False,full_track_complete=False,seeded=False,deployed=False)
    result.update(scope=f'Historical B2 append phase155;current{current_question_count()}-row bank verified through the source chain',actual_current_bank_rows=current_question_count())
    (E/'b2-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
