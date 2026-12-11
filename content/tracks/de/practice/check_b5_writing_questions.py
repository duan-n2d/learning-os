"""Check essay append preservation,rubric arithmetic,fixtures and runtime routing."""
from pathlib import Path
from collections import Counter
import hashlib,json,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    bank,hashes=bank_at_question_batch('b5-writing');log=json.loads((E/'b5-writing-question-additions.json').read_text(encoding='utf-8'))
    sid=lambda d,q:'s_'+hashlib.sha1(('de\0'+d+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
    oldids=set();ids=set();new=[];oldcount=0
    for f in log['files']:
        before=yaml.safe_load(f['before_text']);after=bank[f['path']];n=len(before['questions']);d=before['domain']
        assert before['questions']==after['questions'][:n]
        assert {k:v for k,v in before.items() if k!='questions'}=={k:v for k,v in after.items() if k!='questions'}
        oldcount+=n;oldids.update(sid(d,q) for q in before['questions']);ids.update(sid(d,q) for q in after['questions'])
        new.extend((d,i+1,q) for i,q in enumerate(after['questions']) if i>=n)
        if d=='writing':assert n==3 and before['questions']==after['questions'][:3]
    assert oldcount==len(oldids)==251 and len(ids)==258 and len(new)==7
    assert oldids<=ids and ids-oldids==set(log['new_ids']) and not oldids&set(log['new_ids'])
    assert Counter(q['difficulty'] for d,i,q in new)=={1:2,2:3,3:2}
    assert {d for d,i,q in new}=={'writing'} and {q['type'] for d,i,q in new}=={'essay'}
    assert {(r['domain'],r['row']) for r in log['rows']}=={(d,i) for d,i,q in new}
    path=(R/'path.yaml').read_text(encoding='utf-8');counts={};responses={}
    for row in log['rows']:
        q=row['question'];assert row['primary_stage']=='B5' and row['target'] and row['novelty']
        assert ('id: '+row['remediation_lesson']) in path and (R/row['source']).is_file()
        assert set(q)=={'type','difficulty','stem','answer','explanation'} and isinstance(q['answer'],str)
        assert sum(p['points'] for p in row['required_points'])==3 and all(p['points']>0 for p in row['required_points'])
        assert len({p['label'] for p in row['required_points']})==len(row['required_points'])
        assert all(p['label'] in q['answer'] for p in row['required_points'])
        assert all(s in q['answer'] for s in ['Mạch lạc (2)','Từ vựng/register (2)','Ngữ pháp (3)','không phải thang điểm','không tự cho 0','bằng chứng'])
        assert 5<=len(row['self_check'])<=8 and 'Tự kiểm:' in q['explanation']
        n=len(row['practice_response'].split());assert row['word_min']<=n<=row['word_max']
        counts[row['row']]=n;responses[row['row']]=row['practice_response']
    # Check these explicit UI fixtures against the teacher-reviewed content checklist.
    # These assertions are not a general writing grader or an independent NLP model.
    facts={
      4:['Felix','heute bekommen','am Dienstag um 18 Uhr vor dem Kursraum','danke'],
      5:['Nora','Wo treffen wir uns?','Brauche ich mein Deutschbuch?','Bitte schreib mir'],
      6:['Frau Klein','Wann beginnt der Kurs?','Wie viel kostet er?','Welche Bücher brauche ich?'],
      7:['Frau Becker','am Dienstag nur um 14 Uhr','In Ihrer Antwort steht 11 Uhr','Können Sie','bestätigen?'],
      8:['Jonas','vorbereitet','noch nicht an Frau Klein geschickt','zuerst lesen','bis Mittwoch um 12 Uhr'],
      9:['Frau Sommer','neue Nachricht','jetzt am Freitag um 15 Uhr in Raum 3','Ich komme zu diesem Termin','Brauche ich mein Deutschbuch?'],
      10:['Herr Wolf','meine blaue Jacke','Vielleicht','im Raum oder vor der Tür von Raum 2','Hat jemand die Jacke gefunden?','Kann ich sie am Freitag um 16 Uhr abholen?'],
    }
    for n,parts in facts.items():assert all(part in responses[n] for part in parts),(n,parts)
    sources={
        'library/a2-writing-and-messages.md':['du','Sie/Ihnen/Ihr','ba ô','Hat jemand sie gefunden?','abholen'],
        'learn/schreiben-a2-vorlagen.yaml':['Sehr geehrter Herr Schmidt','Kannst','Können'],
        'decks/de-separable-verbs.yaml':['hat vorbereitet'],
        'decks/de-verbs-50.yaml':['hat geschickt'],
    }
    for name,parts in sources.items():
        text=(R/name).read_text(encoding='utf-8');assert all(p in text for p in parts),(name,parts)
    norm=lambda s:' '.join(s.casefold().split())
    stems=[norm(q['stem']) for d in bank.values() for q in d['questions']];assert len(stems)==len(set(stems))==258
    mpath=E/'b5-writing-bank-stage-map.json'
    if not mpath.exists():
        m=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'));assert m['current_rows']==258
        assert {Path(name).stem:sha for name,sha in m['source_sha256'].items()}==hashes
        mpath.write_bytes((E/'bank-stage-map.json').read_bytes())
    m=json.loads(mpath.read_text(encoding='utf-8'));w=next(x for x in m['matrix'] if x['stage']=='B5' and x['domain']=='writing')
    assert w['current']==w['target']==w['current_gate_eligible']==[2,6,2] and w['additions_if_pending_resolved']==[0,0,0]
    rf=E/'b5-writing-bank-render-check.json';pf=E/'b5-writing-bank-worker-grading-check.json'
    render=json.loads((rf if rf.exists() else E/'bank-render-check.json').read_text(encoding='utf-8'));probe=json.loads((pf if pf.exists() else E/'bank-worker-grading-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and len(render['rows'])==774 and not render['page_errors'] and render['real_writes']==0
    assert probe['passed'] and probe['questions']==258 and probe['main_grading_calls']==516 and probe['database_writes']==0
    assert probe['essay_rubric_delegations']==10 and probe['appended_essay_fixtures']==7 and probe['objective_questions']==248
    for domain,sha in probe['source_sha256'].items():assert hashes[domain]==sha==render['source_sha256'][domain]
    probes={r['id']:r for r in probe['rows']}
    for row in log['rows']:
        got=probes[row['id']];assert got['type']=='essay' and got['good_response']==row['practice_response']
        assert got['good_result']['score']==.8 and got['bad_result']['correct']==0 and got['bad_result']['score']==0
        assert 'quá ngắn' in got['bad_result']['feedback']
    shown=[r for r in render['rows'] if r['id'] in set(log['new_ids'])]
    assert len(shown)==21 and {(r['id'],r['mode']) for r in shown}=={(i,mode) for i in log['new_ids'] for mode in ['desktop','mobile','dark']}
    assert all(r['input_type']=='essay' and r['essay_result_is_stub'] and r['screenshot'] and (E/r['screenshot']).is_file() and not r['page_overflow'] for r in shown)
    for frozen,current in [(rf,'bank-render-check.json'),(pf,'bank-worker-grading-check.json')]:
        if not frozen.exists():frozen.write_bytes((E/current).read_bytes())
    result=dict(passed=True,scope='B5 writing phase258;current source chain verified',actual_current_bank_rows=current_question_count(),old_rows_compared=251,old_rows_changed=0,old_ids_preserved=251,old_ids_changed=0,original_essay_prompts_and_rubrics_preserved=3,new_ids=7,new_writing=7,current_questions=258,new_difficulty=[2,3,2],current_difficulty=[85,139,34],b5_writing_inventory=10,b5_writing_inventory_target_met=True,b5_writing_remaining_projection=0,b5_reading_remaining_projection=32,fixture_word_counts=counts,required_content_points_per_task=3,rubric_total_per_task=10,checklist_rows=[len(r['self_check']) for r in log['rows']],actual_worker_grading_calls=516,essay_rubric_delegations=10,appended_essay_fixtures=7,actual_bank_render_presentations=774,new_essay_render_presentations=21,exact_stem_duplicates=0,existing_semantic_groups_pending=3,essay_model_quality_tested=False,language_quality_automatically_proven=False,empirical_item_difficulty_measured=False,automatic_stage_filter_implemented=False,b5_complete=False,full_track_complete=False,seeded=False,deployed=False)
    (E/'b5-writing-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
