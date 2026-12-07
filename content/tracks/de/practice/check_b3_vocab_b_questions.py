"""Check unchanged IDs/content and the numeric/field constraints in batch B."""
from pathlib import Path
from collections import Counter
from decimal import Decimal
import hashlib,json,re,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    bank,hashes=bank_at_question_batch('b3-vocab-b')
    log=json.loads((E/'b3-vocab-b-question-additions.json').read_text(encoding='utf-8'))
    sid=lambda d,q:'s_'+hashlib.sha1(('de\0'+d+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
    oldids=set();ids=set();new=[];oldcount=0
    for f in log['files']:
        before=yaml.safe_load(f['before_text']);after=bank[f['path']];n=len(before['questions']);d=before['domain']
        assert before['questions']==after['questions'][:n]
        assert {k:v for k,v in before.items() if k!='questions'}=={k:v for k,v in after.items() if k!='questions'}
        oldcount+=n;oldids.update(sid(d,q) for q in before['questions']);ids.update(sid(d,q) for q in after['questions'])
        new.extend((d,i+1,q) for i,q in enumerate(after['questions']) if i>=n)
    assert oldcount==len(oldids)==199 and len(ids)==219 and len(new)==20
    assert oldids<=ids and ids-oldids==set(log['new_ids']) and not oldids&set(log['new_ids'])
    assert Counter(q['difficulty'] for d,i,q in new)=={2:16,3:4}
    assert Counter(q['answer'] for d,i,q in new)=={i:5 for i in range(4)}
    assert {(r['domain'],r['row']) for r in log['rows']}=={(d,i) for d,i,q in new}
    # The text of the approved path is authoritative for remediation links.
    pathtext=(R/'path.yaml').read_text(encoding='utf-8')
    for row in log['rows']:
        assert row['primary_stage']=='B3' and row['target'] and row['novelty']
        assert ('id: '+row['remediation_lesson']) in pathtext and (R/row['source']).is_file()
        q=row['question'];assert q['type']=='single' and len(q['options'])==len(set(q['options']))==4
        assert set(q)=={'type','difficulty','stem','options','answer','explanation'}
    # Source excerpts are prerequisite evidence, not a language-quality oracle.
    excerpts={
        'library/work-health-and-appointments.md':['bei einer Firma','im Büro','die Kollegin','einen Termin'],
        'library/city-transport-and-directions.md':['wiederholen','Ankunft','Verspätung'],
        'library/hotel-booking-and-confirmation.md':['auf den Namen','Die Reservierung ist bestätigt','Einzelzimmer','Doppelzimmer'],
        'library/weather-hobbies-and-descriptions.md':['am liebsten','Rad fahren','Gitarre spielen','Ich gehe schwimmen','Es regnet','bewölkt','schwere Aufgabe','schmutzig','voll','Zu'],
        'library/home-and-service-requests.md':['Aufzug','besichtigen','Strom nicht enthalten'],
        'library/food-shopping-dialogues.md':['5,20','2,00','tiền thừa'],
    }
    for name,parts in excerpts.items():
        text=(R/name).read_text(encoding='utf-8');assert all(p in text for p in parts),(name,parts)
    qs={r['row']:r['question'] for r in log['rows']}
    # V95: an arithmetically correct receipt can still record the wrong quantity.
    bill=qs[95]['stem'];dec=lambda s:Decimal(s.replace(',','.'))
    soup,water,printed=map(dec,re.findall(r'(\d+,\d+)',bill))
    paid=Decimal(re.search(r'trả\s*(\d+)\s*euro',bill).group(1))
    assert 'một súp và một chai nước' in bill and 'hai súp, một chai nước' in bill
    assert printed==2*soup+water
    total=soup+water;change=paid-total
    assert (total,change)==(Decimal('7.20'),Decimal('7.80'))
    selected=qs[95]['options'][qs[95]['answer']]
    assert '7,20' in selected and '7,80' in selected and 'hai súp thành một' in selected
    # V96: one explicit failure, one unknown, one pair of explicit satisfactions.
    clauses=dict(re.findall(r'Tin ([ABC]):\s*([^.]*)',qs[96]['stem']))
    good=[label for label,body in clauses.items() if 'Aufzug vorhanden' in body and 'Strom enthalten' in body]
    assert good==['C'] and 'Strom nicht enthalten' in clauses['A'] and 'chưa nói Aufzug' in clauses['B']
    assert qs[96]['options'][qs[96]['answer']].startswith('C: Wann')
    # V97: compare the requested fields with the fields a reply actually confirms.
    request,reply=qs[97]['stem'].split('Phản hồi:',1)
    assert 'Einzelzimmer' in request and 'một người' in request
    assert 'Doppelzimmer' in reply and 'zwei Personen' in reply and 'ist bestätigt' in reply
    dates=lambda s:re.findall(r'(Anreise|Abreise)\s*(\d+/\d+)',s)
    assert dates(request)==dates(reply)==[('Anreise','4/9'),('Abreise','6/9')]
    assert 'sai loại phòng và số người' in qs[97]['options'][qs[97]['answer']]
    # V98: only A's arrival is updated; B's departure is an independent clock.
    stem=qs[98]['stem'];times=[int(h)*60+int(m) for h,m in re.findall(r'(\d{1,2}):(\d{2})',stem)]
    assert len(times)==3 and 'Ankunft zwölf Minuten später' in stem and 'Không có cập nhật cho B' in stem
    updated=times[1]+12;miss=updated-times[2]
    assert (updated,miss)==(672,7)
    assert '11:12' in qs[98]['options'][qs[98]['answer']] and '7 phút' in qs[98]['options'][qs[98]['answer']]
    stems=[' '.join(q['stem'].casefold().split()) for d in bank.values() for q in d['questions']]
    assert len(stems)==len(set(stems))==219
    mpath=E/'b3-vocab-b-bank-stage-map.json'
    if not mpath.exists():
        data=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'));assert data['current_rows']==219
        assert {Path(name).stem:sha for name,sha in data['source_sha256'].items()}==hashes
        mpath.write_bytes((E/'bank-stage-map.json').read_bytes())
    m=json.loads(mpath.read_text(encoding='utf-8'));v=next(x for x in m['matrix'] if x['stage']=='B3' and x['domain']=='vocabulary')
    assert v['current']==[14,42,11] and v['current_gate_eligible']==[12,41,11] and v['additions_if_pending_resolved']==[0,0,3]
    rf=E/'b3-vocab-b-bank-render-check.json';pf=E/'b3-vocab-b-bank-worker-grading-check.json'
    render=json.loads((rf if rf.exists() else E/'bank-render-check.json').read_text(encoding='utf-8'))
    probe=json.loads((pf if pf.exists() else E/'bank-worker-grading-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and len(render['rows'])==657 and not render['page_errors'] and render['real_writes']==0
    assert probe['passed'] and probe['questions']==219 and probe['main_grading_calls']==438 and probe['database_writes']==0
    for domain,sha in probe['source_sha256'].items():assert hashes[domain]==sha==render['source_sha256'][domain]
    shown=[r for r in render['rows'] if r['id'] in set(log['new_ids'])]
    assert len(shown)==60 and {(r['id'],r['mode']) for r in shown}=={(i,mode) for i in log['new_ids'] for mode in ['desktop','mobile','dark']}
    assert all(r['screenshot'] and (E/r['screenshot']).is_file() and not r['page_overflow'] for r in shown)
    for frozen,current in [(rf,'bank-render-check.json'),(pf,'bank-worker-grading-check.json')]:
        if not frozen.exists():frozen.write_bytes((E/current).read_bytes())
    result=dict(passed=True,scope='B3-vocab-b phase219;current source chain verified',actual_current_bank_rows=current_question_count(),old_rows_compared=199,old_rows_changed=0,old_ids_preserved=199,old_ids_changed=0,new_ids=20,current_questions=219,new_difficulty=[0,16,4],current_difficulty=[79,121,19],b3_vocabulary_inventory=67,b3_vocabulary_not_held=64,b3_vocabulary_remaining_projection=3,reference_receipt_total=str(total),reference_change=str(change),reference_housing_candidate=good[0],reference_booking_mismatches=['room_type','people'],reference_delayed_arrival='11:12',reference_minutes_after_next_departure=miss,actual_worker_grading_calls=438,actual_bank_render_presentations=657,new_question_render_presentations=60,exact_stem_duplicates=0,existing_semantic_groups_pending=3,empirical_item_difficulty_measured=False,automatic_stage_filter_implemented=False,b3_complete=False,full_track_complete=False,seeded=False,deployed=False)
    (E/'b3-vocab-b-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
