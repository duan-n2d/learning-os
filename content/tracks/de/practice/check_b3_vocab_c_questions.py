"""Protect prior rows and check scope/ranking/calendar witnesses for batch C."""
from pathlib import Path
from collections import Counter
from itertools import permutations
import hashlib,json,re,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    bank,hashes=bank_at_question_batch('b3-vocab-c');log=json.loads((E/'b3-vocab-c-question-additions.json').read_text(encoding='utf-8'))
    sid=lambda d,q:'s_'+hashlib.sha1(('de\0'+d+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
    oldids=set();ids=set();new=[];oldcount=0
    for f in log['files']:
        before=yaml.safe_load(f['before_text']);after=bank[f['path']];n=len(before['questions']);d=before['domain']
        assert before['questions']==after['questions'][:n]
        assert {k:v for k,v in before.items() if k!='questions'}=={k:v for k,v in after.items() if k!='questions'}
        oldcount+=n;oldids.update(sid(d,q) for q in before['questions']);ids.update(sid(d,q) for q in after['questions'])
        new.extend((d,i+1,q) for i,q in enumerate(after['questions']) if i>=n)
    assert oldcount==len(oldids)==219 and len(ids)==222 and len(new)==3
    assert oldids<=ids and ids-oldids==set(log['new_ids']) and not oldids&set(log['new_ids'])
    assert Counter(q['difficulty'] for d,i,q in new)=={3:3} and {d for d,i,q in new}=={'vocabulary'}
    assert {(r['domain'],r['row']) for r in log['rows']}=={(d,i) for d,i,q in new}
    text=(R/'path.yaml').read_text(encoding='utf-8')
    for row in log['rows']:
        assert row['primary_stage']=='B3' and row['target'] and row['novelty']
        assert ('id: '+row['remediation_lesson']) in text and (R/row['source']).is_file()
        q=row['question'];assert q['type']=='single' and len(q['options'])==len(set(q['options']))==4
        assert set(q)=={'type','difficulty','stem','options','answer','explanation'}
    excerpts={
        'library/work-health-and-appointments.md':['Ich habe seit gestern Kopfschmerzen','Mein Rücken tut weh','einen Termin','chẩn đoán'],
        'library/weather-hobbies-and-descriptions.md':['Ich lese gern','Am liebsten höre ich Musik','Ich kann schwimmen','cần câu trả lời'],
        'decks/de-travel-hotel.yaml':['front: die Ferien','kỳ nghỉ'],
        'decks/de-work-school.yaml':['front: der Urlaub','nghỉ phép'],
    }
    for name,parts in excerpts.items():
        body=(R/name).read_text(encoding='utf-8');assert all(p in body for p in parts),(name,parts)
    qs={r['row']:r['question'] for r in log['rows']}
    # Distinct form fields: a timestamp in field1 is not evidence of one in field2.
    sections=re.findall(r'([123])\)\s*([^.]*)\.',qs[99]['stem']);fields=dict(sections)
    assert len(fields)==3 and 'seit gestern' in fields['1'] and 'Kopfschmerzen' in fields['1']
    assert 'Rücken' in fields['2'] and 'seit' not in fields['2']
    assert 'möchte' in fields['3'] and 'Termin vereinbaren' in fields['3'] and 'bestätigt' not in fields['3']
    selected=qs[99]['options'][qs[99]['answer']]
    assert 'mục 2 chưa ghi từ lúc nào' in selected and 'chưa nêu lịch đã xác nhận' in selected
    # Two compatible preference orders witness that reading/music are not ranked.
    s=qs[100]['stem'];assert 'Ich lese gern.' in s and 'Ich höre auch gern Musik.' in s
    assert 'Am liebsten fahre ich Rad.' in s and 'Ich kann schwimmen.' in s
    orders=[list(p) for p in permutations(['reading','music','cycling']) if p[-1]=='cycling']
    assert len(orders)==2 and {p[0] for p in orders}=={'reading','music'}
    selected=qs[100]['options'][qs[100]['answer']]
    assert 'chưa nêu đọc hay nghe nhạc được thích hơn' in selected and 'chưa nhận lời đi bơi' in selected
    # Inclusive sets from the actual stem, not a duplicate copy of the answer.
    spans=re.findall(r'ngày\s*(\d+)–(\d+)',qs[101]['stem']);assert len(spans)==3
    school,mother,father=[set(range(int(lo),int(hi)+1)) for lo,hi in spans]
    intersection=school&mother&father;union=mother|father
    assert len(school)==14 and len(mother)==len(father)==7 and union==school and not intersection
    assert 'cả hai đầu' in qs[101]['stem'] and '7 ngày liên tiếp' in qs[101]['stem']
    assert 'không giao nhau' in qs[101]['options'][qs[101]['answer']]
    stems=[' '.join(q['stem'].casefold().split()) for d in bank.values() for q in d['questions']];assert len(stems)==len(set(stems))==222
    mpath=E/'b3-vocab-c-bank-stage-map.json'
    if not mpath.exists():
        data=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'));assert data['current_rows']==222
        assert {Path(name).stem:sha for name,sha in data['source_sha256'].items()}==hashes
        mpath.write_bytes((E/'bank-stage-map.json').read_bytes())
    m=json.loads(mpath.read_text(encoding='utf-8'));v=next(x for x in m['matrix'] if x['stage']=='B3' and x['domain']=='vocabulary')
    assert v['current']==v['target']==[14,42,14] and v['current_gate_eligible']==[12,41,14] and v['additions_if_pending_resolved']==[0,0,0]
    held=[r['row'] for r in m['rows'] if r['domain']=='vocabulary' and r['primary_stage']=='B3' and r['pending_stem']]
    assert held==[13,20,38]
    rf=E/'b3-vocab-c-bank-render-check.json';pf=E/'b3-vocab-c-bank-worker-grading-check.json'
    render=json.loads((rf if rf.exists() else E/'bank-render-check.json').read_text(encoding='utf-8'));probe=json.loads((pf if pf.exists() else E/'bank-worker-grading-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and len(render['rows'])==666 and not render['page_errors'] and render['real_writes']==0
    assert probe['passed'] and probe['questions']==222 and probe['main_grading_calls']==444 and probe['database_writes']==0
    for domain,sha in probe['source_sha256'].items():assert hashes[domain]==sha==render['source_sha256'][domain]
    shown=[r for r in render['rows'] if r['id'] in set(log['new_ids'])]
    assert len(shown)==9 and {(r['id'],r['mode']) for r in shown}=={(i,mode) for i in log['new_ids'] for mode in ['desktop','mobile','dark']}
    assert all(r['screenshot'] and (E/r['screenshot']).is_file() and not r['page_overflow'] for r in shown)
    for frozen,current in [(rf,'bank-render-check.json'),(pf,'bank-worker-grading-check.json')]:
        if not frozen.exists():frozen.write_bytes((E/current).read_bytes())
    result=dict(passed=True,scope='B3-vocab-c phase222;current source chain verified',actual_current_bank_rows=current_question_count(),old_rows_compared=219,old_rows_changed=0,old_ids_preserved=219,old_ids_changed=0,new_ids=3,current_questions=222,new_difficulty=[0,0,3],current_difficulty=[79,121,22],b3_vocabulary_inventory=70,b3_vocabulary_not_held=67,b3_vocabulary_inventory_target_met=True,b3_vocabulary_remaining_projection=0,b3_vocabulary_pending_stems=3,reference_timed_symptom_field='1-only',reference_preference_order_witnesses=orders,reference_common_leave_days=len(intersection),reference_union_leave_days=len(union),actual_worker_grading_calls=444,actual_bank_render_presentations=666,new_question_render_presentations=9,exact_stem_duplicates=0,existing_semantic_groups_pending=3,empirical_item_difficulty_measured=False,automatic_stage_filter_implemented=False,b3_complete=False,full_track_complete=False,seeded=False,deployed=False)
    result['b3_vocabulary_pending_rows']=held
    (E/'b3-vocab-c-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
