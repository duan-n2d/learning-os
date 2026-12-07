"""Verify vocabulary append scope and independently check the fictional constraints."""
from pathlib import Path
from collections import Counter
from datetime import date
import hashlib,json,re,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    bank,phase_hashes=bank_at_question_batch('b3-vocab-a');log=json.loads((E/'b3-vocab-a-question-additions.json').read_text(encoding='utf-8'))
    sid=lambda d,q:'s_'+hashlib.sha1(('de\0'+d+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
    oldids=set();ids=set();new=[];nold=0
    for f in log['files']:
        before=yaml.safe_load(f['before_text']);after=bank[f['path']];d=before['domain'];n=len(before['questions'])
        assert set(before)==set(after) and {k:v for k,v in before.items() if k!='questions'}=={k:v for k,v in after.items() if k!='questions'}
        assert before['questions']==after['questions'][:n];nold+=n
        oldids|={sid(d,q) for q in before['questions']};ids|={sid(d,q) for q in after['questions']}
        new += [(d,i+1,q) for i,q in enumerate(after['questions']) if i>=n]
    assert nold==len(oldids)==175 and len(ids)==199 and len(new)==24
    assert oldids<=ids and ids-oldids==set(log['new_ids']) and not oldids&set(log['new_ids'])
    assert {d for d,i,q in new}=={'vocabulary'} and Counter(q['difficulty'] for d,i,q in new)=={2:17,3:7}
    assert Counter(q['answer'] for d,i,q in new)=={0:6,1:6,2:6,3:6}
    assert {(r['domain'],r['row']) for r in log['rows']}=={(d,i) for d,i,q in new}
    for r in log['rows']:
        assert r['primary_stage']=='B3' and r['remediation_lesson'].startswith('vocab-') and (R/r['source']).is_file()
        assert r['target'] and r['novelty'];q=r['question']
        assert q['type']=='single' and len(q['options'])==len(set(q['options']))==4 and q['explanation']
    bindings={
      'decks/de-food.yaml':['die Gläser','die Flaschen'],
      'library/food-shopping-dialogues.md':['ohne Zwiebeln','Umkleidekabine','eine Nummer größer','mit Karte bezahlen'],
      'library/home-and-service-requests.md':['Strom nicht enthalten','der Vermieter','Schlafzimmer'],
      'library/city-transport-and-directions.md':['umsteigen','aussteigen','Bahnsteig','Ankunft'],
      'library/hotel-booking-and-confirmation.md':['Doppelzimmer für zwei Personen','insgesamt','Anreise','Abreise'],
      'library/work-health-and-appointments.md':['thời lượng','đi lại'],
    }
    for name,parts in bindings.items():
        text=(R/name).read_text(encoding='utf-8');assert all(p in text for p in parts),(name,parts)
    qs={r['row']:r['question'] for r in log['rows']}
    # These models test stated quantities/conditions;they do not judge German usage.
    charges={name:int(re.search(name+r'\s*(\d+)',qs[74]['stem']).group(1)) for name in ['Miete','Wasser','Heizung']}
    budget=int(re.search(r'ngân sách\s*(\d+)',qs[74]['stem']).group(1))
    subtotal=sum(charges.values());assert subtotal==575 and budget>=subtotal
    unknown_cost_witnesses=[max(0,(budget-subtotal)//2),budget-subtotal+1]
    assert subtotal+unknown_cost_witnesses[0]<=budget<subtotal+unknown_cost_witnesses[1]
    assert str(subtotal) in qs[74]['options'][qs[74]['answer']]
    hotel=qs[76]['stem'];a=int(re.search(r'A\s*(\d+)\s*euro',hotel).group(1));b=int(re.search(r'B\s*(\d+)\s*euro',hotel).group(1));breakfast=int(re.search(r'cộng\s*(\d+)\s*euro',hotel).group(1))
    assert 'hai đêm' in hotel and 'hai bữa sáng' in hotel
    total_a=2*a;total_b=2*b+2*breakfast;assert (total_a,total_b,total_b-total_a)==(170,176,6) and b<a and total_b>total_a
    clock=lambda h,m=0:h*60+m
    times=[clock(int(h),int(m)) for h,m in re.findall(r'(\d{1,2}):(\d{2})',qs[77]['stem'])];assert len(times)==4
    free=tuple(times[:2]);starts=times[2:]
    trip=int(re.search(r'đi/về\s*(\d+)\s*phút',qs[77]['stem']).group(1));duration=int(re.search(r'hẹn\s*(\d+)\s*phút',qs[77]['stem']).group(1))
    complete=[(t-trip,t+duration+trip) for t in starts];valid=[t for t,(lo,hi) in zip(starts,complete) if free[0]<=lo and hi<=free[1]]
    assert valid==[clock(14)] and complete[1][1]-free[1]==15
    weather={label:body for label,body in re.findall(r'([ABCD]):\s*([^.]*)',qs[78]['stem'])}
    assert len(weather)==4
    matching=[label for label,body in weather.items() if 'kein Regen' in body and 'wenig Wind' in body and 'hat Zeit' in body]
    assert matching==['D'] and qs[78]['options'][qs[78]['answer']]=='D'
    arrival_day,arrival_month,departure_day,departure_month=map(int,re.search(r'Anreise\s*(\d+)/(\d+);\s*Abreise\s*(\d+)/(\d+)',qs[71]['stem']).groups())
    nights=(date(2000,departure_month,departure_day)-date(2000,arrival_month,arrival_day)).days
    assert nights==3 and qs[71]['options'][qs[71]['answer']].startswith(str(nights))
    phase_map=E/'b3-vocab-a-bank-stage-map.json'
    if not phase_map.exists():
        current=E/'bank-stage-map.json';m=json.loads(current.read_text(encoding='utf-8'));assert m['current_rows']==199
        assert {Path(name).stem:sha for name,sha in m['source_sha256'].items()}==phase_hashes
        phase_map.write_bytes(current.read_bytes())
    m=json.loads(phase_map.read_text(encoding='utf-8'));assert m['current_rows']==199
    vocab=next(x for x in m['matrix'] if x['stage']=='B3' and x['domain']=='vocabulary')
    assert vocab['current']==[14,26,7] and vocab['current_gate_eligible']==[12,25,7] and vocab['additions_if_pending_resolved']==[0,16,7]
    rf=E/'b3-vocab-a-bank-render-check.json';pf=E/'b3-vocab-a-bank-worker-grading-check.json'
    render=json.loads((rf if rf.exists() else E/'bank-render-check.json').read_text(encoding='utf-8'));probe=json.loads((pf if pf.exists() else E/'bank-worker-grading-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and len(render['rows'])==597 and not render['page_errors'] and render['real_writes']==0
    assert probe['passed'] and probe['questions']==199 and probe['main_grading_calls']==398 and probe['database_writes']==0
    for domain,sha in probe['source_sha256'].items():assert phase_hashes[domain]==sha==render['source_sha256'][domain]
    shown=[r for r in render['rows'] if r['id'] in set(log['new_ids'])]
    assert len(shown)==72 and {(r['id'],r['mode']) for r in shown}=={(id,mode) for id in log['new_ids'] for mode in ['desktop','mobile','dark']}
    assert all(r['screenshot'] and (E/r['screenshot']).is_file() and not r['page_overflow'] for r in shown)
    stems=[' '.join(q['stem'].casefold().split()) for d in bank.values() for q in d['questions']];assert len(stems)==len(set(stems))==199
    result=dict(passed=True,old_rows_compared=175,old_rows_changed=0,old_ids_preserved=175,old_ids_changed=0,new_ids=24,current_questions=199,new_vocabulary=24,new_difficulty=[0,17,7],current_difficulty=[79,105,15],b3_vocabulary_inventory=47,b3_vocabulary_not_held=44,b3_vocabulary_remaining_projection=23,reference_housing_subtotal=575,reference_hotel_totals=[170,176],reference_hotel_difference=6,reference_valid_appointment='14:00',reference_weather_choice='D',reference_nights=3,actual_worker_grading_calls=398,actual_bank_render_presentations=597,new_question_render_presentations=72,exact_stem_duplicates=0,existing_semantic_groups_pending=3,empirical_item_difficulty_measured=False,automatic_stage_filter_implemented=False,b3_complete=False,full_track_complete=False,seeded=False,deployed=False)
    result.update(scope=f'B3-vocab-a phase199;current{current_question_count()}-row source chain verified',actual_current_bank_rows=current_question_count())
    if not rf.exists():rf.write_bytes((E/'bank-render-check.json').read_bytes())
    if not pf.exists():pf.write_bytes((E/'bank-worker-grading-check.json').read_bytes())
    (E/'b3-vocab-a-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
