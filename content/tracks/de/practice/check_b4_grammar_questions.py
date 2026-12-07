"""Verify B4 append preservation, prerequisites and source-matched runtime evidence."""
from pathlib import Path
from collections import Counter
import hashlib,json,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    bank,hashes=bank_at_question_batch('b4-grammar');log=json.loads((E/'b4-grammar-question-additions.json').read_text(encoding='utf-8'))
    sid=lambda d,q:'s_'+hashlib.sha1(('de\0'+d+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
    oldids=set();ids=set();new=[];oldcount=0
    for f in log['files']:
        before=yaml.safe_load(f['before_text']);after=bank[f['path']];n=len(before['questions']);d=before['domain']
        assert before['questions']==after['questions'][:n]
        assert {k:v for k,v in before.items() if k!='questions'}=={k:v for k,v in after.items() if k!='questions'}
        oldcount+=n;oldids.update(sid(d,q) for q in before['questions']);ids.update(sid(d,q) for q in after['questions'])
        new.extend((d,i+1,q) for i,q in enumerate(after['questions']) if i>=n)
    assert oldcount==len(oldids)==222 and len(ids)==232 and len(new)==10
    assert oldids<=ids and ids-oldids==set(log['new_ids']) and not oldids&set(log['new_ids'])
    assert Counter(q['difficulty'] for d,i,q in new)=={2:4,3:6} and {d for d,i,q in new}=={'grammar'}
    assert {(r['domain'],r['row']) for r in log['rows']}=={(d,i) for d,i,q in new}
    pathtext=(R/'path.yaml').read_text(encoding='utf-8')
    for row in log['rows']:
        assert row['primary_stage']=='B4' and row['target'] and row['novelty']
        assert ('id: '+row['remediation_lesson']) in pathtext and (R/row['source']).is_file()
        q=row['question'];assert q['type']=='single' and len(q['options'])==len(set(q['options']))==4
        assert set(q)=={'type','difficulty','stem','options','answer','explanation'}
    # These are prerequisite excerpts from reviewed lessons, not a grammar engine.
    bindings={
        'library/perfekt.md':['telefonieren → telefoniert','Hast du schon gefrühstückt?','Ich bin nach Bonn gefahren','Ich habe den Bus gefahren','ausprobieren → ausprobiert'],
        'library/adjective-endings.md':['in einer kleinen Stadt'],
        'library/clause-meaning-and-practice.md':['Ich weiß, dass das ein Buch ist','Weil der Zug ausfällt, bleibt Lan zu Hause','Ich weiß nicht, wann er kommt'],
        'library/adjective-comparison-and-practice.md':['gute Bücher','mit dem kalten Wasser'],
        'library/past-tense-choice-and-practice.md':['Ich hatte keine Zeit','Ich musste arbeiten','Perfekt'],
        'library/cases-patterns-and-practice.md':['Dativ số nhiều thường thêm n','mit den Kindern'],
    }
    for name,parts in bindings.items():
        body=(R/name).read_text(encoding='utf-8');assert all(p in body for p in parts),(name,parts)
    qs={r['row']:r['question'] for r in log['rows']}
    assert 'trợ động từ đứng đầu câu' in qs[72]['stem']
    assert 'Präteritum của müssen và haben' in qs[80]['stem'] and 'dùng Perfekt' in qs[80]['stem']
    assert 'den Bus là tân ngữ Akkusativ' in qs[75]['stem']
    polish=log['draft_polish'];assert len(polish)==1 and polish[0]['row']==74 and polish[0]['field']=='explanation'
    assert polish[0]['after']==qs[74]['explanation'] and 'hai chữ s' in qs[74]['explanation']
    # A manually reviewed answer list is a comparison record; it is not independent NLP validation.
    reviewed={71:'telefoniert',72:'Hast du die Rechnung bezahlt?',73:'kleinen',74:'dass / das',75:'bin / habe',76:'eingekauft / ausprobiert / bezahlt',77:'Weil der Zug ausfällt, bleibt Lan zu Hause. / Der Zug fällt aus, deshalb bleibt Lan zu Hause.',78:'Ich weiß nicht, wann der Zug abfährt. / Ich weiß nicht, ob der Zug abfährt.',79:'Gute / guten / Büchern',80:'musste / bin / hatte'}
    assert {n:q['options'][q['answer']] for n,q in qs.items()}==reviewed
    stems=[' '.join(q['stem'].casefold().split()) for d in bank.values() for q in d['questions']];assert len(stems)==len(set(stems))==232
    mpath=E/'b4-grammar-bank-stage-map.json'
    if not mpath.exists():
        data=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'));assert data['current_rows']==232
        assert {Path(name).stem:sha for name,sha in data['source_sha256'].items()}==hashes
        mpath.write_bytes((E/'bank-stage-map.json').read_bytes())
    m=json.loads(mpath.read_text(encoding='utf-8'));g=next(x for x in m['matrix'] if x['stage']=='B4' and x['domain']=='grammar')
    assert g['current']==g['target']==[6,18,6] and g['current_gate_eligible']==[5,17,6] and g['additions_if_pending_resolved']==[0,0,0]
    held=[r['row'] for r in m['rows'] if r['domain']=='grammar' and r['primary_stage']=='B4' and r['pending_stem']];assert held==[25,36]
    rf=E/'b4-grammar-bank-render-check.json';pf=E/'b4-grammar-bank-worker-grading-check.json'
    render=json.loads((rf if rf.exists() else E/'bank-render-check.json').read_text(encoding='utf-8'));probe=json.loads((pf if pf.exists() else E/'bank-worker-grading-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and len(render['rows'])==696 and not render['page_errors'] and render['real_writes']==0
    assert probe['passed'] and probe['questions']==232 and probe['main_grading_calls']==464 and probe['database_writes']==0
    for domain,sha in probe['source_sha256'].items():assert hashes[domain]==sha==render['source_sha256'][domain]
    shown=[r for r in render['rows'] if r['id'] in set(log['new_ids'])]
    assert len(shown)==30 and {(r['id'],r['mode']) for r in shown}=={(i,mode) for i in log['new_ids'] for mode in ['desktop','mobile','dark']}
    assert all(r['screenshot'] and (E/r['screenshot']).is_file() and not r['page_overflow'] for r in shown)
    for frozen,current in [(rf,'bank-render-check.json'),(pf,'bank-worker-grading-check.json')]:
        if not frozen.exists():frozen.write_bytes((E/current).read_bytes())
    result=dict(passed=True,scope='B4 grammar phase232;current source chain verified',actual_current_bank_rows=current_question_count(),old_rows_compared=222,old_rows_changed=0,old_ids_preserved=222,old_ids_changed=0,new_ids=10,current_questions=232,new_difficulty=[0,4,6],current_difficulty=[79,125,28],b4_grammar_inventory=30,b4_grammar_not_held=28,b4_grammar_inventory_target_met=True,b4_grammar_remaining_projection=0,b4_grammar_pending_rows=held,b4_remaining_projection=19,manually_reviewed_answers=reviewed,language_quality_automatically_proven=False,actual_worker_grading_calls=464,actual_bank_render_presentations=696,new_question_render_presentations=30,exact_stem_duplicates=0,existing_semantic_groups_pending=3,empirical_item_difficulty_measured=False,automatic_stage_filter_implemented=False,b4_complete=False,full_track_complete=False,seeded=False,deployed=False)
    (E/'b4-grammar-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='manually_reviewed_answers'}))
if __name__=='__main__':main()
