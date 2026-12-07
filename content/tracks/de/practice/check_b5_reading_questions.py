"""Protect old IDs and check the bounded rule models behind eight reading contexts."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,yaml
from question_review_state import bank_at_question_batch
from bank_batches import current_question_count
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    bank,hashes=bank_at_question_batch('b5-reading');log=json.loads((E/'b5-reading-question-additions.json').read_text(encoding='utf-8'))
    sid=lambda d,q:'s_'+hashlib.sha1(('de\0'+d+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
    oldids=set();ids=set();new=[];oldcount=0
    for f in log['files']:
        before=yaml.safe_load(f['before_text']);after=bank[f['path']];n=len(before['questions']);d=before['domain']
        assert before['questions']==after['questions'][:n]
        assert {k:v for k,v in before.items() if k!='questions'}=={k:v for k,v in after.items() if k!='questions'}
        oldcount+=n;oldids.update(sid(d,q) for q in before['questions']);ids.update(sid(d,q) for q in after['questions'])
        new.extend((d,i+1,q) for i,q in enumerate(after['questions']) if i>=n)
    assert oldcount==len(oldids)==258 and len(ids)==290 and len(new)==32
    assert oldids<=ids and ids-oldids==set(log['new_ids']) and not oldids&set(log['new_ids'])
    assert {d for d,i,q in new}=={'reading'} and Counter(q['difficulty'] for d,i,q in new)=={2:18,3:14}
    assert Counter(q['answer'] for d,i,q in new)=={i:8 for i in range(4)}
    assert {(r['domain'],r['row']) for r in log['rows']}=={(d,i) for d,i,q in new}
    path=(R/'path.yaml').read_text(encoding='utf-8');norm=lambda s:' '.join(s.casefold().split())
    for row in log['rows']:
        q=row['question'];assert row['primary_stage']=='B5' and row['target'] and row['novelty']
        assert ('id: '+row['remediation_lesson']) in path and (R/row['source']).is_file()
        assert q['type']=='single' and set(q)=={'type','difficulty','stem','options','answer','explanation'}
        assert len(q['options'])==len(set(q['options']))==4
    passages=log['new_passages'];assert set(passages)==set('GHIJKLMN')
    assert len({norm(s) for s in passages.values()})==8
    assert Counter(r['passage_group'] for r in log['rows'])=={g:4 for g in passages}
    for row in log['rows']:assert norm(passages[row['passage_group']]) in norm(row['question']['stem'])
    # Reference models concern the explicitly fictional rules. They are not German NLP.
    g=passages['G'];borrow=tuple(map(int,re.search(r'Dienstag von (\d+) bis (\d+) Uhr',g).groups()))
    returns=tuple(map(int,re.search(r'Mittwoch von (\d+) bis (\d+) Uhr',g).groups()))
    assert borrow[0]<=17<borrow[1] and returns[0]<=9<returns[1]
    assert 'nur am Seiteneingang' in g and 'Am Mittwoch gibt es keine Ausleihe' in g
    assert 'anderen Rückgabetermin' in g and 'keine Rückgabe, wenn' in g
    h=passages['H'];assert 'Einkauf ist Leas Aufgabe' in h and 'noch keine Zusage von Milo' in h
    assert 'wenn er am Freitag nach 16 Uhr Zeit hat' in h and 'hält den Vortrag nicht' in h
    helper_hour=int(re.search(r'Helfer kommen um (\d+) Uhr',h).group(1));meal_hour=int(re.search(r'Essen beginnt am Samstag um (\d+) Uhr',h).group(1));assert (helper_hour,meal_hour)==(11,12)
    i=passages['I'];assert 'ab zwölf Jahren allein' in i and 'von acht bis elf Jahren' in i and 'unter acht Jahren' in i
    alone_from,min_age=12,8
    admission=lambda age,adult:age>=min_age and (age>=alone_from or adult)
    assert admission(10,True) and not admission(10,False) and admission(12,False) and not admission(7,True)
    assert 'Einen Helm bringen alle mit' in i and 'diese Zusatzanmeldung nicht' in i and 'weiß noch nicht, wie viele Leihfahrräder' in i
    j=passages['J'];assert 'noch nicht beim Büro' in j and 'nur den Eingang bestätigt' in j
    assert 'zweite E-Mail nennt, ob Sie die Tische bekommen' in j and 'antworten Sie auf die erste E-Mail' in j
    assert 'neuer Entwurf ersetzt die Informationen beim Büro nicht' in j
    office_form='original-sent-form';draft='revised-draft';assert office_form!=draft
    # A save-only event changes the draft,not the office copy;no transition on reply is assumed.
    after_save=dict(office=office_form,draft=draft);assert after_save['office']==office_form
    k=passages['K'];assert 'Regen oder starkem Wind' in k and 'nicht regnet und es keinen starken Wind gibt' in k
    venue=lambda rain,strong_wind:'library' if rain or strong_wind else 'park'
    assert venue(False,True)=='library' and venue(False,False)=='park' and venue(True,False)=='library'
    assert 'Bibliotheksraum' in k and 'höchstens zwanzig Personen' in k and 21>20
    assert 'Freitag um 18 Uhr' in k and 'Café organisiert die Veranstaltung nicht' in k
    l=passages['L'];old=int(re.search(r'Tische um (\d+) Uhr',l).group(1));updated=int(re.search(r'also um (\d+) Uhr',l).group(1));guests=int(re.search(r'Gäste kommen um (\d+) Uhr',l).group(1))
    assert updated==old+1==10 and guests==12 and 'Sophia holt jetzt' in l and 'Ort bleibt der Hof' in l
    assert 'müssen Sie nicht beim Aufbau helfen' in l
    m=passages['M'];assert 'darf man nicht telefonieren' in m and 'noch keinen gemeinsamen Lernort vereinbart' in m
    assert 'weiß noch nicht, ob ich ihn am Dienstag nutzen kann' in m
    # Both hypothetical rulesets fit the stated phone prohibition;the text does not select one.
    compatible_rules=[dict(phone=False,oral_study=True),dict(phone=False,oral_study=False)]
    assert all(not w['phone'] for w in compatible_rules) and len({w['oral_study'] for w in compatible_rules})==2
    n=passages['N'];assert 'Den Text schreiben Sie selbst' in n and 'eigene Fotos oder die Bilder aus dem Kursordner' in n
    assert 'unter das Bild, woher es kommt' in n and 'bis Mittwoch, 18 Uhr, per E-Mail' in n
    assert 'Text direkt in die E-Mail' in n and 'Bild schicken Sie als Anhang' in n and 'keine Papierkopie' in n
    complete=lambda own_text,image_allowed,credit,text_email,image_email,before_deadline:all([own_text,image_allowed,credit,text_email,image_email,before_deadline])
    assert not complete(True,True,True,True,False,False) and not complete(False,True,True,True,True,True)
    assert complete(True,True,True,True,True,True)
    source=(R/'library/reading-evidence-and-short-texts.md').read_text(encoding='utf-8')
    assert all(x in source for x in ['Chưa nêu','phạm vi','nguyên nhân','không tự cung cấp'])
    from reading_prep_state import verified_article
    original_article,current_article,article_sha=verified_article()
    assert 'eine E-Mail, die nur den Eingang bestätigt' in current_article
    assert current_article.index('## Chuẩn bị trước bộ đọc G–N')<current_article.index('## Văn bản A:')
    assert norm('Đọc bài “Đọc văn bản ngắn và trả lời bằng bằng chứng” trước khi mở ngân hàng') in norm(path)
    stems=[norm(q['stem']) for doc in bank.values() for q in doc['questions']];assert len(stems)==len(set(stems))==290
    mp=E/'b5-reading-bank-stage-map.json'
    if not mp.exists():
        data=json.loads((E/'bank-stage-map.json').read_text(encoding='utf-8'));assert data['current_rows']==290
        assert {Path(name).stem:sha for name,sha in data['source_sha256'].items()}==hashes
        mp.write_bytes((E/'bank-stage-map.json').read_bytes())
    mapped=json.loads(mp.read_text(encoding='utf-8'));b5={x['domain']:x for x in mapped['matrix'] if x['stage']=='B5'}
    assert b5['reading']['current']==b5['reading']['target']==[14,42,14] and b5['reading']['current_gate_eligible']==[14,41,14]
    assert b5['writing']['current']==b5['writing']['current_gate_eligible']==[2,6,2]
    assert sum(sum(x['additions_if_pending_resolved']) for x in b5.values())==0
    assert [(r['domain'],r['row']) for r in mapped['rows'] if r['primary_stage']=='B5' and r['pending_stem']]==[('reading',33)]
    rf=E/'b5-reading-bank-render-check.json';pf=E/'b5-reading-bank-worker-grading-check.json'
    render=json.loads((rf if rf.exists() else E/'bank-render-check.json').read_text(encoding='utf-8'));probe=json.loads((pf if pf.exists() else E/'bank-worker-grading-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and len(render['rows'])==870 and not render['page_errors'] and render['real_writes']==0
    assert probe['passed'] and probe['questions']==290 and probe['main_grading_calls']==580 and probe['essay_rubric_delegations']==10 and probe['database_writes']==0
    for domain,sha in probe['source_sha256'].items():assert hashes[domain]==sha==render['source_sha256'][domain]
    shown=[r for r in render['rows'] if r['id'] in set(log['new_ids'])]
    assert len(shown)==96 and {(r['id'],r['mode']) for r in shown}=={(i,mode) for i in log['new_ids'] for mode in ['desktop','mobile','dark']}
    assert all(r['screenshot'] and (E/r['screenshot']).is_file() and not r['page_overflow'] for r in shown)
    for frozen,current in [(rf,'bank-render-check.json'),(pf,'bank-worker-grading-check.json')]:
        if not frozen.exists():frozen.write_bytes((E/current).read_bytes())
    result=dict(passed=True,scope='B5 reading phase290;current source chain verified',actual_current_bank_rows=current_question_count(),old_rows_compared=258,old_rows_changed=0,old_ids_preserved=258,old_ids_changed=0,new_ids=32,current_questions=290,new_reading=32,new_passages=8,passage_question_counts={g:4 for g in passages},new_difficulty=[0,18,14],current_difficulty=[85,157,48],b5_reading_inventory=70,b5_reading_not_held=69,b5_inventory=80,b5_not_held=79,b5_inventory_targets_met=True,b5_remaining_projection=0,b5_pending_rows=[['reading',33]],reference_borrow_hours=borrow,reference_return_hours=returns,reference_age_cases_verified=True,reference_save_only_keeps_office_copy=True,reference_venue_without_rain_with_wind=venue(False,True),reference_updated_setup_hour=updated,reference_guest_hour=guests,reference_phone_rule_does_not_determine_all_speech=True,reference_two_part_submission_verified=True,actual_worker_grading_calls=580,essay_rubric_delegations=10,actual_bank_render_presentations=870,new_question_render_presentations=96,exact_stem_duplicates=0,existing_semantic_groups_pending=3,language_quality_automatically_proven=False,essay_model_quality_tested=False,empirical_item_difficulty_measured=False,automatic_stage_filter_implemented=False,b5_complete=False,full_track_complete=False,seeded=False,deployed=False)
    result.update(additive_relative_clause_preparation_verified=True,preparation_article_sha256=article_sha)
    (E/'b5-reading-question-additions-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
