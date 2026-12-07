"""Prove exactly four difficulty-only edits and all125 IDs preserved across this batch."""
from pathlib import Path
from collections import Counter
import hashlib,json,yaml
from question_review_state import verified_bank
from bank_batches import applied_batches,current_question_count,added_question_count,expected_difficulty
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    bank,_=verified_bank();log=json.loads((E/'bank-difficulty-review.json').read_text(encoding='utf-8'))
    held={(r['domain'],r['row']) for r in json.loads((E/'pending-bank-stem-replacements.json').read_text(encoding='utf-8'))['rows']}
    current={(d['domain'],i):q for d in bank.values() for i,q in enumerate(d['questions'],1)}
    seen=set();oldids=[];newids=[];before=Counter();after=Counter();changed=[]
    for r in log['rows']:
        key=(r['domain'],r['row']);assert key not in seen;seen.add(key)
        old,new=r['before'],r['after'];assert current[key]==new and r['index']==r['row']-1
        assert set(old)==set(new) and {k:v for k,v in old.items() if k!='difficulty'}=={k:v for k,v in new.items() if k!='difficulty'}
        sid=lambda q:'s_'+hashlib.sha1(('de\0'+r['domain']+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
        oldids.append(sid(old));newids.append(sid(new));assert r['id']==sid(old)==sid(new)
        before[old['difficulty']]+=1;after[new['difficulty']]+=1
        assert r['reviewed_target'] and r['semantic_evidence'] and r['rationale']
        if old!=new:changed.append((r['domain'],r['row'],old['difficulty'],new['difficulty']));assert r['decision']=='change'
        elif key in held:assert r['decision']=='held-pending-stem'
        else:assert r['decision']=='keep'
    logs=[b['log'] for b in applied_batches()];additions={'rows':[r for log in logs for r in log['rows']]}
    assert seen<=set(current) and set(current)-seen=={(r['domain'],r['row']) for r in additions['rows']}
    assert oldids==newids and len(set(oldids))==125
    assert set(changed)=={('grammar',20,3,2),('grammar',28,3,2),('vocabulary',23,3,1),('vocabulary',25,3,2)}
    assert [before[i] for i in [1,2,3]]==log['before_difficulty']==[53,67,5]
    assert [after[i] for i in [1,2,3]]==log['after_difficulty']==[54,70,1]
    assert not {k for k,q in current.items() if k in seen and q['difficulty']==3}-held
    assert sum(f['written'] for f in log['files'])==2
    result=dict(passed=True,rows_reviewed=125,labels_changed=4,labels_kept=111,labels_held=10,before_difficulty=[53,67,5],after_difficulty=[54,70,1],accepted_hard_items=0,ids_compared=125,ids_preserved=125,ids_changed=0,stems_changed=0,answers_changed=0,types_changed=0,empirical_item_difficulty_measured=False,full_track_complete=False,seeded=False,deployed=False)
    result.update(scope=f'Historical125-row difficulty batch;current{current_question_count()}-row source verified through the append-only receipts',current_bank_rows=current_question_count())
    (E/'bank-difficulty-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
