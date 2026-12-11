"""Verify append preservation, passage/task coverage and constrained reference facts."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    bank,hashes=bank_at_question_batch('b4-context');log=json.loads((E/'b4-context-question-additions.json').read_text(encoding='utf-8'))
    sid=lambda d,q:'s_'+hashlib.sha1(('de\0'+d+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
    oldids=set();ids=set();new=[];oldcount=0
    for f in log['files']:
        before=yaml.safe_load(f['before_text']);after=bank[f['path']];n=len(before['questions']);d=before['domain']
        assert before['questions']==after['questions'][:n]
        assert {k:v for k,v in before.items() if k!='questions'}=={k:v for k,v in after.items() if k!='questions'}
        oldcount+=n;oldids.update(sid(d,q) for q in before['questions']);ids.update(sid(d,q) for q in after['questions'])
        new.extend((d,i+1,q) for i,q in enumerate(after['questions']) if i>=n)
    assert oldcount==len(oldids)==232 and len(ids)==251 and len(new)==19
    assert oldids<=ids and ids-oldids==set(log['new_ids']) and not oldids&set(log['new_ids'])
    assert Counter(d for d,i,q in new)=={'vocabulary':9,'reading':10}
    assert Counter(q['difficulty'] for d,i,q in new if d=='vocabulary')=={1:2,2:5,3:2}
    assert Counter(q['difficulty'] for d,i,q in new if d=='reading')=={1:2,2:6,3:2}
    assert {(r['domain'],r['row']) for r in log['rows']}=={(d,i) for d,i,q in new}
    pathtext=(R/'path.yaml').read_text(encoding='utf-8')
    for row in log['rows']:
        assert row['primary_stage']=='B4' and row['target'] and row['novelty']
        assert ('id: '+row['remediation_lesson']) in pathtext and (R/row['source']).is_file()
        q=row['question'];assert q['type']=='single' and len(q['options'])==len(set(q['options']))==4
        assert set(q)=={'type','difficulty','stem','options','answer','explanation'}
    bindings={
      'library/perfekt-auxiliary-and-practice.md':['vorgestern','angerufen','nicht verstanden','gut gefallen'],
      'library/perfekt.md':['geblieben','bringen → gebracht'],
      'decks/de-separable-verbs.yaml':['hat vorbereitet','hat anprobiert','mitbringen'],
      'decks/de-verbs-50.yaml':['hat verloren','hat gefunden','wusste'],
      'library/praeteritum-sein-haben-modal.md':['konnte','wollte'],
      'library/adjective-comparison-and-practice.md':['so groß wie','größer als'],
      'library/clause-meaning-and-practice.md':['wenn','ob','wann'],
      'library/subordinate-clauses.md':['weil','dass','will'],
      'library/personal-pronouns.md':['Dativ'],
    }
    for name,parts in bindings.items():
        body=(R/name).read_text(encoding='utf-8');assert all(p in body for p in parts),(name,parts)
    assert 'Sie wusste die Antwort nicht' in pathtext
    norm=lambda s:' '.join(s.casefold().split())
    passages=log['new_passages'];assert set(passages)=={'D','E','F'} and len({norm(t) for t in passages.values()})==3
    groups=Counter(r.get('passage_group') for r in log['rows'] if r['domain']=='reading');assert groups=={'D':4,'E':3,'F':3}
    for row in log['rows']:
        if row['domain']=='reading':assert norm(passages[row['passage_group']]) in norm(row['question']['stem'])
    v={r['row']:r['question'] for r in log['rows'] if r['domain']=='vocabulary'}
    r={r['row']:r['question'] for r in log['rows'] if r['domain']=='reading'}
    # Quantities/fields read from the actual text; these do not implement general German NLP.
    today=int(re.search(r'hôm nay = ngày (\d+)',v[103]['stem']).group(1));day_before_yesterday=today-2
    assert day_before_yesterday==8 and str(day_before_yesterday) in v[103]['options'][v[103]['answer']]
    assert 'Khả năng/cơ hội, chưa báo kết quả thực hiện' in v[109]['stem']
    assert 'Lan konnte' in v[109]['stem'] and 'Lan wollte' in v[109]['stem']
    assert 'Die blaue Jacke habe ich anprobiert, aber nicht gekauft' in v[110]['stem']
    assert 'Die weiße Jacke habe ich gekauft, aber noch nicht anprobiert' in v[110]['stem']
    ticket_actor=re.search(r'(\w+) hat die Fahrkarten gekauft',passages['D']).group(1)
    quote_actor=re.search(r'(\w+) hat gesagt:',passages['D']).group(1)
    assert ticket_actor==quote_actor=='Emil' and 'Nora hat später vor dem Museum ein Foto gemacht' in passages['D']
    assert 'Im Museum haben sie keine Fotos gemacht, weil das dort nicht erlaubt war' in passages['D']
    assert 'Mir hat der Ausflug gut gefallen' in passages['D'] and 'Nora hat gesagt' not in passages['D']
    assert r[49]['options'][r[49]['answer']]=='Emil.' and 'Chỉ có lời Emil' in r[52]['options'][r[52]['answer']]
    room=passages['E'];prices={name:int(value) for name,value in re.findall(r'Zimmer ([BC])[^.]*?(\d+) Euro',room)}
    budget=int(re.search(r'höchstens (\d+) Euro',room).group(1));assert prices=={'B':450,'C':420} and budget==460
    assert 'Zimmer B ist kleiner als A und ruhig' in room and 'Zimmer C ist so groß wie B' in room
    assert 'dort ist es aber nicht ruhig' in room and 'Musik aus dem Café ist zu laut' in room
    qualifying=[name for name in prices if name=='B' and prices[name]<=budget];assert qualifying==['B']
    assert 'Wenn Zimmer B noch frei ist' in room and 'weiß aber noch nicht, ob es frei ist' in room and 'noch nicht Ja gesagt' in room
    assert 'chờ biết có trống không' in r[55]['options'][r[55]['answer']]
    mail=passages['F'];assert mail.startswith('Hallo Ben,') and mail.endswith('Tom')
    assert 'ob du am Freitag kommen kannst' in mail and 'wann Lea ankommt' in mail and 'dein Deutschbuch' in mail
    assert 'am Freitag bis siebzehn Uhr arbeiten muss' in mail and 'bis Donnerstag um achtzehn Uhr' in mail
    assert 'Ben được nhờ mang' in r[57]['options'][r[57]['answer']] and 'chưa nói giờ cô ấy đến' in r[58]['options'][r[58]['answer']]
    stems=[norm(q['stem']) for doc in bank.values() for q in doc['questions']];assert len(stems)==len(set(stems))==251
    mpath=E/'b4-context-bank-stage-map.json'
    if not mpath.exists():
        data=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'));assert data['current_rows']==251
        assert {Path(name).stem:sha for name,sha in data['source_sha256'].items()}==hashes
        mpath.write_bytes((E/'bank-stage-map.json').read_bytes())
    m=json.loads(mpath.read_text(encoding='utf-8'));b4=[x for x in m['matrix'] if x['stage']=='B4' and x['domain']!='writing']
    assert {x['domain']:x['current'] for x in b4}=={'grammar':[6,18,6],'vocabulary':[2,6,2],'reading':[2,6,2]}
    assert all(x['current']==x['target'] and x['additions_if_pending_resolved']==[0,0,0] for x in b4)
    eligible=sum(sum(x['current_gate_eligible']) for x in b4);assert eligible==48
    held=[(x['domain'],x['row']) for x in m['rows'] if x['primary_stage']=='B4' and x['pending_stem']];assert held==[('grammar',25),('grammar',36)]
    rf=E/'b4-context-bank-render-check.json';pf=E/'b4-context-bank-worker-grading-check.json'
    render=json.loads((rf if rf.exists() else E/'bank-render-check.json').read_text(encoding='utf-8'));probe=json.loads((pf if pf.exists() else E/'bank-worker-grading-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and len(render['rows'])==753 and not render['page_errors'] and render['real_writes']==0
    assert probe['passed'] and probe['questions']==251 and probe['main_grading_calls']==502 and probe['database_writes']==0
    for domain,sha in probe['source_sha256'].items():assert hashes[domain]==sha==render['source_sha256'][domain]
    shown=[x for x in render['rows'] if x['id'] in set(log['new_ids'])]
    assert len(shown)==57 and {(x['id'],x['mode']) for x in shown}=={(i,mode) for i in log['new_ids'] for mode in ['desktop','mobile','dark']}
    assert all(x['screenshot'] and (E/x['screenshot']).is_file() and not x['page_overflow'] for x in shown)
    for frozen,current in [(rf,'bank-render-check.json'),(pf,'bank-worker-grading-check.json')]:
        if not frozen.exists():frozen.write_bytes((E/current).read_bytes())
    result=dict(passed=True,scope='B4 context phase251;current source chain verified',actual_current_bank_rows=current_question_count(),old_rows_compared=232,old_rows_changed=0,old_ids_preserved=232,old_ids_changed=0,new_ids=19,current_questions=251,new_vocabulary=9,new_reading=10,new_passages=3,passage_question_counts=dict(groups),new_difficulty=[4,11,4],current_difficulty=[83,136,32],b4_inventory=50,b4_not_held=eligible,b4_inventory_targets_met=True,b4_remaining_projection=0,b4_pending_rows=held,reference_vorgestern_day=day_before_yesterday,reference_ticket_actor=ticket_actor,reference_quote_actor=quote_actor,reference_room_candidate=qualifying[0],reference_room_prices=prices,reference_room_budget=budget,reference_work_end='Friday17:00',reference_reply_deadline='Thursday18:00',language_quality_automatically_proven=False,actual_worker_grading_calls=502,actual_bank_render_presentations=753,new_question_render_presentations=57,exact_stem_duplicates=0,existing_semantic_groups_pending=3,empirical_item_difficulty_measured=False,automatic_stage_filter_implemented=False,b4_complete=False,full_track_complete=False,seeded=False,deployed=False)
    (E/'b4-context-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
