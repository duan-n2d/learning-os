"""Verify B3 append-only scope, taught prerequisites, story arithmetic and React evidence."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    bank,phase_hashes=bank_at_question_batch('b3-core');log=json.loads((E/'b3-core-question-additions.json').read_text(encoding='utf-8'))
    sid=lambda d,q:'s_'+hashlib.sha1(('de\0'+d+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
    oldids=set();ids=set();oldcount=0;new=[]
    for f in log['files']:
        old=yaml.safe_load(f['before_text']);after=bank[f['path']];domain=old['domain'];n=len(old['questions'])
        assert set(old)==set(after) and {k:v for k,v in old.items() if k!='questions'}=={k:v for k,v in after.items() if k!='questions'}
        assert after['questions'][:n]==old['questions'];oldcount+=n
        oldids|={sid(domain,q) for q in old['questions']};ids|={sid(domain,q) for q in after['questions']}
        new += [(domain,i+1,q) for i,q in enumerate(after['questions']) if i>=n]
    assert oldcount==len(oldids)==155 and len(ids)==175 and len(new)==20
    assert oldids<=ids and ids-oldids==set(log['new_ids']) and not oldids&set(log['new_ids'])
    assert Counter(d for d,i,q in new)=={'grammar':10,'reading':10}
    assert Counter(q['difficulty'] for d,i,q in new)=={1:4,2:12,3:4}
    assert set(Counter(q['answer'] for d,i,q in new))=={0,1,2,3}
    assert {(r['domain'],r['row']) for r in log['rows']}=={(d,i) for d,i,q in new}
    for r in log['rows']:
        assert r['primary_stage']=='B3' and r['remediation_lesson'].startswith('vocab-')
        assert (R/r['source']).is_file() and r['target'] and r['novelty']
        q=r['question'];assert q['type']=='single' and len(q['options'])==len(set(q['options']))==4 and q['explanation']
    passages=log['new_passages'];assert set(passages)=={'A','B','C'}
    assert {g:sum(r.get('passage_group')==g for r in log['rows']) for g in passages}=={'A':4,'B':3,'C':3}
    assert len(set(passages.values()))==3
    oldreading=yaml.safe_load(next(f['before_text'] for f in log['files'] if f['path']=='questions/reading.yaml'))['questions']
    norm=lambda s:' '.join(s.casefold().split())
    assert not {norm(p) for p in passages.values()}&{norm(q['stem'].split('\n\n')[0]) for q in oldreading}
    for r in log['rows']:
        if r['domain']=='reading':assert r['passage']==passages[r['passage_group']] and r['passage'] in r['question']['stem']
    bindings={
      'library/cases-overview.md':['Wem?','Dativ'],
      'library/numbers-time-and-schedules.md':['Meine Hausnummer ist eins.','am Montag um neun Uhr'],
      'library/work-health-and-appointments.md':['Meine Beine tun seit gestern weh.','von vierzehn bis siebzehn Uhr'],
      'library/weather-hobbies-and-descriptions.md':['gern → lieber → am liebsten','Khung rảnh'],
      'library/sentence-frames-and-requests.md':['Öffnet bitte','Öffnen Sie bitte'],
      'library/pronoun-order-and-reflexives.md':['eure/euren'],
      'library/separable-verbs.md':['Rufen Sie mich an!'],
    }
    for name,fragments in bindings.items():
        text=(R/name).read_text(encoding='utf-8');assert all(s in text for s in fragments),(name,fragments)
    # Independent consistency checks for the fictional data,not a German-language grader.
    stock=re.findall(r'Jacke ([ABC]): (blau|weiß), Größe ([ML]), (\d+) Euro',passages['B'])
    assert len(stock)==3
    matches=[id for id,color,size,price in stock if color=='blau' and size=='M' and int(price)<=20];assert matches==['A']
    minute=lambda h,m=0:h*60+m
    music=(minute(17),minute(18));friday_free=(minute(18),minute(20));saturday_free=(minute(9),minute(12));guitar_old=(minute(10),minute(11));guitar_new=(minute(19,15),minute(20,15))
    fits=lambda interval,free:free[0]<=interval[0] and interval[1]<=free[1]
    overlap=max(0,min(music[1],friday_free[1])-max(music[0],friday_free[0]))
    assert overlap==0 and fits(guitar_old,saturday_free) and not fits(guitar_new,friday_free)
    overrun=guitar_new[1]-friday_free[1];assert overrun==15
    assert 'Euro' not in passages['A'] and '€' not in passages['A'] and 'kostenlos' not in passages['A']
    matrix=json.loads((E/'b3-core-bank-stage-map.json').read_text(encoding='utf-8'))['matrix']
    for domain in ['grammar','reading']:
        m=next(m for m in matrix if m['stage']=='B3' and m['domain']==domain)
        assert m['current']==m['current_gate_eligible']==m['target']==[2,6,2]
    vocab=next(m for m in matrix if m['stage']=='B3' and m['domain']=='vocabulary');assert sum(vocab['additions_if_pending_resolved'])==47
    render=json.loads((E/'b3-core-bank-render-check.json').read_text(encoding='utf-8'));probe=json.loads((E/'b3-core-bank-worker-grading-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and len(render['rows'])==525 and not render['page_errors'] and render['real_writes']==0
    assert probe['passed'] and probe['questions']==175 and probe['main_grading_calls']==350 and probe['database_writes']==0
    for domain,sha in probe['source_sha256'].items():assert phase_hashes[domain]==sha==render['source_sha256'][domain]
    shown=[r for r in render['rows'] if r['id'] in set(log['new_ids'])]
    assert len(shown)==60 and {(r['id'],r['mode']) for r in shown}=={(id,m) for id in log['new_ids'] for m in ['desktop','mobile','dark']}
    assert all(r['screenshot'] and (E/r['screenshot']).is_file() and not r['page_overflow'] for r in shown)
    stems=[norm(q['stem']) for d in bank.values() for q in d['questions']];assert len(stems)==len(set(stems))==175
    result=dict(passed=True,old_rows_compared=155,old_rows_changed=0,old_ids_preserved=155,old_ids_changed=0,new_ids=20,current_questions=175,new_grammar=10,new_reading=10,new_reading_contexts=3,new_difficulty=[4,12,4],current_difficulty=[79,88,8],b3_grammar_and_reading_target_reached=True,b3_vocabulary_remaining_projection=47,b3_complete=False,reference_stock_choice=matches,reference_music_free_overlap_minutes=overlap,reference_updated_guitar_overrun_minutes=overrun,actual_worker_grading_calls=350,actual_bank_render_presentations=525,new_question_render_presentations=60,exact_stem_duplicates=0,existing_semantic_groups_pending=3,empirical_item_difficulty_measured=False,automatic_stage_filter_implemented=False,full_track_complete=False,seeded=False,deployed=False)
    result.update(scope=f'Historical B3-core phase175;current{current_question_count()}-row source chain verified',actual_current_bank_rows=current_question_count())
    (E/'b3-core-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
