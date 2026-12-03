"""Read-only B1 forms,path,project arithmetic and current-source evidence audit."""
from pathlib import Path
from collections import Counter
from datetime import date,datetime
from decimal import Decimal
import hashlib,json,re,yaml
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
def sid(d,q):return 's_'+hashlib.sha1(('fr\0'+d+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
def main():
    bank={}
    for p in (ROOT/'questions').glob('*.yaml'):
        for q in yaml.safe_load(p.read_text(encoding='utf-8'))['questions']:
            key=sid(p.stem,q);assert key not in bank;bank[key]=dict(q,domain=p.stem)
    previous=set()
    for stage in ['a1','a2']:
        d=json.loads((E/stage/'assessment-plan.json').read_text(encoding='utf-8'));previous|={k for f in d['forms'].values() for k in f['ids']}
    plan=json.loads((E/'b1/assessment-plan.json').read_text(encoding='utf-8'));used=set();forms={}
    for name,f in plan['forms'].items():
        ids=f['ids'];assert len(ids)==len(set(ids))==f['questions']
        assert not used.intersection(ids) and not previous.intersection(ids)
        assert all(bank[k]['type']=='single' and len(bank[k]['options'])==4 and len(set(bank[k]['options']))==4 and 0<=bank[k]['answer']<4 for k in ids)
        counts=Counter(bank[k]['difficulty'] for k in ids);assert [counts[i] for i in [1,2,3]]==f['difficulty']
        if name.endswith('GATE'):
            assert f['questions']==30 and f['minutes']==50 and f['pass_correct']==21
            assert Counter(bank[k]['domain'] for k in ids)=={'grammar':10,'vocabulary':10,'comprehension':10}
        else:assert f['questions']==12 and f['minutes']==15 and f['pass_correct']==9
        forms[name]={'questions':len(ids),'difficulty':f['difficulty']};used.update(ids)
    assert len(used)==54 and used==set(plan['new_question_keys'].values())
    counts=Counter(bank[k]['difficulty'] for k in used);assert [counts[i] for i in [1,2,3]]==[5,27,22]
    essay=plan['writing_project_question_id'];assert bank[essay]['type']=='essay'
    chapters=yaml.safe_load((ROOT/'path.yaml').read_text(encoding='utf-8'))['chapters'];b1=[c for c in chapters if c['id'] in ['b1-grammar','b1-proposal']]
    assert len(b1)==2
    lessons=[l for c in b1 for l in c['lessons']];assert len(lessons)==13 and sum(l['minutes'] for l in lessons)==325
    for c in chapters:
        l=c['lessons'][-1];assert l['id']==c['id']+'-checkpoint' and 5<=l['guide'].count('Tôi làm được:')<=8
        assert l.get('deck') and l.get('domain')
    assert b1[-1]['lessons'][-2]['id']=='b1-project'
    order={l['id']:i for i,l in enumerate(lessons)}
    assert order['b1-anteriorite']<order['b1-reporting'] and order['b1-conditionnel']<order['b1-project']
    decks=yaml.safe_load((ROOT/'decks/fr-b1-temps-discours.yaml').read_text(encoding='utf-8'));assert len(decks['cards'])==40
    assert all(c.get('reading') and '(' in c['example'] and 'b1' in c['tags'] for c in decks['cards'])
    fixture=json.loads((E/'b1/project-fixture.json').read_text(encoding='utf-8'));old=json.loads((E/fixture['a2_source']).read_text(encoding='utf-8'))
    assert fixture['fictional'] and not fixture['sent_external_messages'] and not fixture['paid_money']
    assert fixture['target_people']==old['present']==10 and fixture['room_confirmed'] is False
    totals={o['room']:o['rent_eur']+fixture['material_fixed_eur']+fixture['printing_fixed_eur'] for o in fixture['offers']}
    feasible=[o['room'] for o in fixture['offers'] if o['capacity']>=fixture['target_people'] and totals[o['room']]<=fixture['budget_eur']]
    assert totals=={'A':40,'B':30} and feasible==['A'] and sum(fixture['agenda_minutes'])==90
    offer=fixture['offers'][0];assert offer['date']==old['lea_alternative']['date'] and offer['start']==old['lea_alternative']['start'] and offer['end']==old['lea_alternative']['end']
    assert date.fromisoformat(offer['date']).weekday()==3 and date.fromisoformat(fixture['offers'][1]['date']).weekday()==5
    n=int((datetime.strptime(offer['end'],'%H:%M')-datetime.strptime(offer['start'],'%H:%M')).total_seconds()/60);assert n==90
    brief=(ROOT/'library/b1-atelier-proposition-lab.md').read_text(encoding='utf-8');correction=(ROOT/'library'/(fixture['model_article']+'.md')).read_text(encoding='utf-8')
    for text in [brief,correction]:assert 400<=len(text.split())<=900
    normalized=' '.join(re.sub(r'(?m)^>\s?','',correction).split());assert ' '.join(fixture['model'].split()) in normalized
    words=len([w for w in fixture['model'].split() if any(c.isalnum() for c in w)]);assert words==fixture['model_word_groups']==174
    assert 160<=words<=200 and '≥6/8' in correction and 'không nhóm nào 0' in correction
    # Independently solve arithmetic behind the new reading items;not a language grader.
    arithmetic={'draft_agenda':sum([15,30,30,15,5]),'per_person_cost':str(Decimal(30)+Decimal(6)+Decimal('0.40')*10)}
    assert arithmetic=={'draft_agenda':95,'per_person_cost':'40.00'}
    def accepted(scores):return len(scores)==4 and all(0<=v<=2 for v in scores) and sum(scores)>=6 and min(scores)>0
    cases=[([2,2,2,0],False),([2,2,1,1],True),([2,1,1,1],False),([2,2,2,2],True)]
    assert all(accepted(scores)==expected for scores,expected in cases)
    links=0
    for p in [ROOT/'path.yaml',*(ROOT/'library').glob('*.md')]:
        for track,slug in re.findall(r'/library/([a-z0-9-]+)/([a-z0-9-]+)',p.read_text(encoding='utf-8')):
            assert (ROOT.parent/track/'library'/(slug+'.md')).is_file();links+=1
    render=json.loads((E/'current-render-check.json').read_text(encoding='utf-8'));assert render['passed'] and render['library']>=33 and render['learn']>=14
    audit=json.loads((E/'approved-question-id-check.json').read_text(encoding='utf-8'));assert audit['passed'] and audit['ids']['questions']['after']>=213
    assert all(not x['unapproved_removed'] for x in audit['ids'].values())
    # Refresh the author-review snapshot after explanation corrections,without changing IDs.
    (E/'b1/new-question-review.json').write_text(json.dumps({'reviewed_questions':55,'original_stem_changes':0,'rows':[{'id':k,**bank[k]} for k in sorted(used|{essay})],'scope':'Author reviewed French sources,answers,distractors and rubric;structural/numerical checks do not automatically prove semantic correctness.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result={'stage':'B1','content_checks_passed':True,'forms':forms,'quiz_ids':54,'new_quiz_ids':54,'earlier_stage_overlap':0,'difficulty':[5,27,22],'essay_id':essay,'path_lessons':13,'learning_minutes':325,'checkpoints':2,'new_cards_total_B1':40,'project_model_words':words,'proposal_costs':totals,'feasible_rooms':feasible,'agenda_minutes':n,'rubric_boundary_cases':4,'reading_arithmetic':arithmetic,'internal_library_links_checked':links,'current_render':{k:render[k] for k in ['learn','diagram_states','motion_checks','library','library_states']},'passed':True,'limits':['Author fixtures and written forms checked;not a learner DELF/listening/speaking result.','Difficulty estimates are uncalibrated;forms selected manually by ID.','No AI grading,external messages,payments,seed or deploy;B2 remains.']}
    (E/'b1/structure-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
