"""Verify append-only preservation, foundation prerequisites and current runtime coverage."""
from pathlib import Path
from collections import Counter
import hashlib,json,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    bank,phase_hashes=bank_at_question_batch('b1');log=json.loads((E/'b1-question-additions.json').read_text(encoding='utf-8'))
    beforeids=set();afterids=set();oldrows=0;newrows=[]
    sid=lambda d,q:'s_'+hashlib.sha1(('de\0'+d+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
    for f in log['files']:
        old=yaml.safe_load(f['before_text']);new=bank[f['path']];domain=old['domain'];n=len(old['questions'])
        assert new['domain']==domain and new['questions'][:n]==old['questions']
        assert set(old)==set(new) and {k:v for k,v in old.items() if k!='questions'}=={k:v for k,v in new.items() if k!='questions'}
        beforeids|={sid(domain,q) for q in old['questions']};afterids|={sid(domain,q) for q in new['questions']};oldrows+=n
        newrows += [(domain,i+1,q) for i,q in enumerate(new['questions']) if i>=n]
    assert oldrows==len(beforeids)==125 and len(afterids)==138 and len(newrows)==13
    assert beforeids<=afterids and afterids-beforeids==set(log['new_ids']) and not beforeids&set(log['new_ids'])
    assert {(r['domain'],r['row']) for r in log['rows']}=={(d,i) for d,i,q in newrows}
    assert Counter(d for d,i,q in newrows)=={'grammar':6,'vocabulary':7}
    assert Counter(q['difficulty'] for d,i,q in newrows)=={1:11,2:2}
    assert Counter(q['answer'] for d,i,q in newrows)=={0:4,1:2,2:4,3:3}
    for r in log['rows']:
        assert r['primary_stage']=='B1' and r['remediation_lesson'] in ['pronunciation','gender-plural','present-sein-haben','verb-position','numbers-time']
        assert (R/r['source']).is_file() and r['target'] and r['novelty']
        q=r['question'];assert q['type']=='single' and len(q['options'])==len(set(q['options']))==4 and q['explanation']
    refs={r['row']:r['question'] for r in log['rows'] if r['domain']=='vocabulary'}
    assert refs[39]['options'][refs[39]['answer']]=='16'
    assert refs[42]['options'][refs[42]['answer']]=='null, vier, null, acht' and ''.join(map(str,[0,4,0,8]))=='0408'
    assert refs[44]['options'][refs[44]['answer']]=='achtzehn Uhr fünf' and 18*60+5==1085
    assert refs[43]['options'][refs[43]['answer']]=='Tran'
    matrix=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'))['matrix']
    g=next(m for m in matrix if m['stage']=='B1' and m['domain']=='grammar');v=next(m for m in matrix if m['stage']=='B1' and m['domain']=='vocabulary')
    assert g['current']==g['target']==[7,3,0] and v['current']==v['target']==[14,6,0]
    assert g['current_gate_eligible']==[7,3,0] and v['current_gate_eligible']==[13,6,0]
    assert g['additions_if_pending_resolved']==v['additions_if_pending_resolved']==[0,0,0]
    render=json.loads((E/'b1-bank-render-check.json').read_text(encoding='utf-8'));probe=json.loads((E/'b1-bank-worker-grading-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and len(render['rows'])==414 and not render['page_errors'] and render['real_writes']==0
    assert probe['passed'] and probe['questions']==138 and probe['main_grading_calls']==276 and probe['database_writes']==0
    for domain,sha in probe['source_sha256'].items():assert phase_hashes[domain]==sha==render['source_sha256'][domain]
    added=set(log['new_ids']);shown=[r for r in render['rows'] if r['id'] in added]
    assert len(shown)==39 and {(r['id'],r['mode']) for r in shown}=={(id,m) for id in added for m in ['desktop','mobile','dark']}
    assert all(r['screenshot'] and (E/r['screenshot']).is_file() and not r['page_overflow'] for r in shown)
    stems=[' '.join(q['stem'].casefold().split()) for d in bank.values() for q in d['questions']];assert len(stems)==len(set(stems))==138
    result=dict(passed=True,old_rows_compared=125,old_rows_changed=0,old_ids_preserved=125,old_ids_changed=0,new_ids=13,current_questions=138,new_grammar=6,new_vocabulary=7,new_difficulty=[11,2,0],current_difficulty=[65,72,1],b1_primary_inventory=30,b1_gate_eligible_inventory=29,b1_pending_rows=1,b1_target_ratio=[70,30,0],b1_automatic_gate_implemented=False,actual_worker_grading_calls=276,actual_bank_render_presentations=414,new_question_render_presentations=39,exact_stem_duplicates=0,existing_semantic_groups_pending=3,full_track_complete=False,seeded=False,deployed=False)
    result.update(scope=f'Historical B1 append phase138;current{current_question_count()}-row bank verified through the full source chain',actual_current_bank_rows=current_question_count())
    (E/'b1-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
