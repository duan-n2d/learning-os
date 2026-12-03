"""Check complete written B2 content against current YAML,prior project and browser evidence."""
from pathlib import Path
from collections import Counter
from datetime import date,datetime
import hashlib,json,re,yaml
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'

def qid(domain,q):return 's_'+hashlib.sha1(('fr\0'+domain+'\0'+q['stem'].strip()).encode()).hexdigest()[:16]
def cid(deck,c):return 's_'+hashlib.sha1((deck+'\0'+c['front'].strip()).encode()).hexdigest()[:16]

def main():
    bank={}
    for p in (ROOT/'questions').glob('*.yaml'):
        for q in yaml.safe_load(p.read_text(encoding='utf-8'))['questions']:
            key=qid(p.stem,q);assert key not in bank;bank[key]=dict(q,domain=p.stem)
    previous=set()
    for stage in ['a1','a2','b1']:
        plan=json.loads((E/stage/'assessment-plan.json').read_text(encoding='utf-8'))
        previous|={k for f in plan['forms'].values() for k in f['ids']}
    assert len(previous)==66+78+54
    plan=json.loads((E/'b2/assessment-plan.json').read_text(encoding='utf-8'));used=set();forms={}
    for name,f in plan['forms'].items():
        ids=f['ids'];assert len(ids)==len(set(ids))==f['questions']
        assert not used.intersection(ids) and not previous.intersection(ids)
        for key in ids:
            q=bank[key];assert q['type']=='single' and len(q['options'])==len(set(q['options']))==4 and 0<=q['answer']<4
        count=Counter(bank[k]['difficulty'] for k in ids)
        assert [count[i] for i in [1,2,3]]==f['difficulty']
        if name.endswith('GATE'):
            assert f['questions']==30 and f['minutes']==55 and f['pass_correct']==21
            assert Counter(bank[k]['domain'] for k in ids)=={'grammar':10,'vocabulary':10,'comprehension':10}
        else:assert f['questions']==12 and f['minutes']==15 and f['pass_correct']==9
        forms[name]={k:f[k] for k in ['questions','difficulty','minutes','pass_correct']};used.update(ids)
    assert len(used)==54 and used==set(plan['new_question_keys'].values())
    count=Counter(bank[k]['difficulty'] for k in used);assert [count[i] for i in [1,2,3]]==[3,24,27]
    review=json.loads((E/'b2/first-question-review.json').read_text(encoding='utf-8'))['items']+json.loads((E/'b2/remaining-question-review.json').read_text(encoding='utf-8'))['items']
    assert len(review)==55
    for q in review:
        assert q['id'] in bank
        for field in ['type','difficulty','stem','answer','explanation','options']:
            if field in q:assert bank[q['id']][field]==q[field],(q['id'],field)
    essay=plan['essay_id'];assert bank[essay]['type']=='essay' and bank[essay]['difficulty']==3
    chapters=yaml.safe_load((ROOT/'path.yaml').read_text(encoding='utf-8'))['chapters']
    b2=[c for c in chapters if c['id'] in ['b2-grammar','b2-proposal']]
    lessons=[l for c in b2 for l in c['lessons']]
    assert len(b2)==2 and len(lessons)==13 and sum(l['minutes'] for l in lessons)==325
    assert len(chapters)==11 and sum(len(c['lessons']) for c in chapters)==73
    assert sum(l['minutes'] for c in chapters for l in c['lessons'])==1825
    for c in chapters:
        last=c['lessons'][-1]
        assert last['id']==c['id']+'-checkpoint' and 5<=last['guide'].count('Tôi làm được:')<=8
        assert last.get('deck') and last.get('domain')
    assert b2[-1]['lessons'][-2]['id']=='b2-project'
    order={l['id']:i for i,l in enumerate(lessons)}
    assert order['b2-subjonctif-formes']<order['b2-subjonctif-mode']<order['b2-concordance']<order['b2-project']
    assert order['b2-evidence-update']<order['b2-options']<order['b2-letter-plan']<order['b2-revision']<order['b2-project']
    decks={}
    for p in (ROOT/'decks').glob('*.yaml'):
        d=yaml.safe_load(p.read_text(encoding='utf-8'));assert 25<=len(d['cards'])<=60,(p.name,len(d['cards']));decks[d['id']]=d
        assert all(c.get('reading') and c.get('back') and '(' in c['example'] and c['example'].endswith(')') and c.get('tags') for c in d['cards'])
    assert len(decks['fr-b2-modes-et-hypotheses']['cards'])==45 and len(decks['fr-verbs-1']['cards'])==25
    all_cards={cid(d['id'],c):c for d in decks.values() for c in d['cards']}
    card_reviews=[]
    for f in ['first-card-review','project-vocabulary-review','a1-verb-supplement-review']:
        card_reviews+=json.loads((E/'b2'/(f+'.json')).read_text(encoding='utf-8'))['items']
    assert len(card_reviews)==50 and len({c['id'] for c in card_reviews})==50
    for c in card_reviews:assert {k:v for k,v in c.items() if k!='id'}==all_cards[c['id']],c['front']
    fixture=json.loads((E/'b2/project-fixture.json').read_text(encoding='utf-8'))
    oldpath=E/fixture['b1_source'];assert hashlib.sha256(oldpath.read_bytes()).hexdigest()==fixture['b1_source_sha256']
    old=json.loads(oldpath.read_text(encoding='utf-8'));assert old['target_people']==fixture['target_people']==10 and old['budget_eur']==fixture['budget_eur']==40
    assert old['offers'][0]['rent_eur']==30 and fixture['offers'][0]['rent_eur']==36
    assert date.fromisoformat(fixture['update_date'])>date.fromisoformat(old['sources_date'])
    assert fixture['fictional'] and not any(fixture[x] for x in ['availability_confirmed','room_confirmed','discount_A_granted','sent_external_messages','paid_money'])
    totals={o['room']:o['rent_eur']+fixture['material_fixed_eur']+fixture['printing_fixed_eur'] for o in fixture['offers']}
    assert totals=={'A':46,'B':30,'C':34}
    feasible=[o['room'] for o in fixture['offers'] if o['capacity']>=fixture['target_people'] and totals[o['room']]<=fixture['budget_eur']]
    assert feasible==['C'] # Cost/capacity only,not confirmed feasibility.
    assert fixture['max_rent_A_if_budget_unchanged']==fixture['budget_eur']-fixture['material_fixed_eur']-fixture['printing_fixed_eur']==30
    assert fixture['offers'][0]['rent_eur']-fixture['max_rent_A_if_budget_unchanged']==6
    assert fixture['budget_eur']-totals['C']==6 and fixture['target_people']-fixture['offers'][1]['capacity']==2
    assert fixture['agenda_minutes']==old['agenda_minutes'] and sum(fixture['agenda_minutes'])==90
    assert sum([10,35,30,15,5])==95 # Reading C09:detect the intentionally inconsistent draft.
    for offer in fixture['offers']:
        assert date.fromisoformat(offer['date']).weekday()==(3 if offer['room']=='A' else 5)
        assert (datetime.strptime(offer['end'],'%H:%M')-datetime.strptime(offer['start'],'%H:%M')).total_seconds()==90*60
    assert fixture['offers'][0]['date']==old['offers'][0]['date'] and fixture['offers'][2]['date']!=old['offers'][0]['date']
    slugs=['lettre-argumentee-b2','b2-atelier-devis-et-objection-lab','b2-atelier-modele-argumente','b2-atelier-revision-et-rubric'];articles={}
    for slug in slugs:
        p=ROOT/'library'/(slug+'.md');text=p.read_text(encoding='utf-8');assert 400<=len(text.split())<=900,(slug,len(text.split()))
        assert yaml.safe_load(text.split('---',2)[1])['level']=='B2'
        articles[slug]={'words':len(text.split()),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    modeltext=(ROOT/'library'/(fixture['model_article']+'.md')).read_text(encoding='utf-8')
    actual_model='\n'.join(s[2:] for s in modeltext.splitlines() if s.startswith('> '))
    assert actual_model==fixture['model']
    assert len(actual_model.split())==fixture['model_word_groups']==293 and 250<=len(actual_model.split())<=320
    assert fixture['essay_question_id']==essay
    # Internal rubric boundary examples;not a grade for a real learner.
    def passes(scores,complete):return complete and min(scores)>0 and sum(scores)>=6
    cases=[([2,2,2,0],True,False),([2,2,1,1],True,True),([1,1,1,2],True,False),([2,2,2,2],False,False)]
    assert all(passes(s,complete)==expected for s,complete,expected in cases)
    links=0
    for p in list((ROOT/'library').glob('*.md'))+list((ROOT/'learn').glob('*.yaml'))+[ROOT/'path.yaml']:
        for slug in re.findall(r'/library/fr/([a-z0-9-]+)',p.read_text(encoding='utf-8')):
            assert (ROOT/'library'/(slug+'.md')).exists(),(p.name,slug);links+=1
    render=json.loads((E/'current-render-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and set(slugs)<=set(render['evidence_sources']['library']) and 'b2-reviser-une-proposition' in render['evidence_sources']['learn']
    newlearn=yaml.safe_load((ROOT/'learn/b2-reviser-une-proposition.yaml').read_text(encoding='utf-8'))
    assert len(newlearn['steps'])==7 and len(newlearn['check'])==4
    assert newlearn['check'][-1]['options'][3]=='Không; vẫn cần chờ trả lời và xác nhận.'
    audit=json.loads((E/'approved-question-id-check.json').read_text(encoding='utf-8'))
    assert audit['passed'] and all(not v['unapproved_removed'] for v in audit['ids'].values())
    unused_quiz={k for k,v in bank.items() if v['type']!='essay'}-previous-used
    assert len(unused_quiz)==6 # Kept legacy items,not forced into harder forms.
    result={'stage':'B2','written_content_checks_passed':True,'forms':forms,'quiz_questions':54,'quiz_difficulty':[3,24,27],'earlier_stage_id_overlap':0,'author_review_rows':55,'essay_id':essay,'path_lessons':13,'learning_minutes':325,'full_path_lessons':73,'full_learning_minutes':1825,'all_chapters_with_checkpoint':11,'new_B2_cards':45,'A1_added_verbs':5,'all_decks_25_to_60':True,'project_model_word_groups':293,'proposal_costs':totals,'cost_capacity_candidate_only':feasible,'confirmed_options':[],'required_A_rent_reduction':6,'agenda_minutes':90,'rubric_boundary_cases':4,'library':articles,'internal_links_checked':links,'unused_legacy_quiz_retained':6,'current_render':{k:render[k] for k in ['learn','diagram_states','motion_checks','library','library_states']},'passed':True,'limits':['Author fixtures and written forms checked;not a learner DELF/CEFR or listening/speaking result.','Difficulty estimates are uncalibrated;forms selected manually by ID.','No AI grading,external messages,payments,D1 writes,seed or deploy.']}
    (E/'b2/structure-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
