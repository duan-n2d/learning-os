"""Check the first B2 chapter against current content and browser evidence, without seeding."""
from pathlib import Path
import hashlib,json,re,yaml
ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'practice/runtime-evidence'

def main():
    slugs=['subjonctif-present-formes-b2','subjonctif-ou-indicatif-b2','conditionnel-passe-et-regret-b2','subjonctif-passe-et-concordance-b2','concession-et-restriction-b2']
    articles={}
    for slug in slugs:
        p=ROOT/'library'/(slug+'.md');s=p.read_text(encoding='utf-8')
        assert yaml.safe_load(s.split('---',2)[1])['level']=='B2'
        assert 400<=len(s.split())<=900,(slug,len(s.split()))
        assert re.findall(r'(?m)^([1-6])\. ',s)==list('123456'),slug
        articles[slug]={'words':len(s.split()),'selfchecks':6,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    deck=yaml.safe_load((ROOT/'decks/fr-b2-modes-et-hypotheses.yaml').read_text(encoding='utf-8'))
    original_rows=json.loads((E/'b2/first-card-review.json').read_text(encoding='utf-8'))['items']
    original_by_id={c['id']:c for c in original_rows};assert len(original_by_id)==30
    assert len(deck['cards'])>=30
    card_rows=[]
    for c in deck['cards']:
        cid='s_'+hashlib.sha1((deck['id']+'\0'+c['front'].strip()).encode()).hexdigest()[:16]
        if cid not in original_by_id:continue
        assert dict(c,id=cid)==original_by_id[cid],cid
        assert all(c.get(k) for k in ['front','back','reading','example','tags'])
        assert c['reading'].startswith('/') and c['reading'].endswith('/') and 'b2' in c['tags']
        assert '(' in c['example'] and c['example'].endswith(')')
        card_rows.append({'id':cid,**c})
    assert len(card_rows)==30
    qrows=json.loads((E/'b2/first-question-review.json').read_text(encoding='utf-8'))['items']
    bank=yaml.safe_load((ROOT/'questions/grammar.yaml').read_text(encoding='utf-8'))['questions']
    actual={'s_'+hashlib.sha1(('fr\0grammar\0'+q['stem'].strip()).encode()).hexdigest()[:16]:q for q in bank}
    assert len(qrows)==12 and len({q['id'] for q in qrows})==12
    assert [sum(q['difficulty']==d for q in qrows) for d in [1,2,3]]==[0,6,6]
    assert [sum(q['answer']==a for q in qrows) for a in range(4)]==[3,3,3,3]
    for q in qrows:
        assert {k:v for k,v in q.items() if k!='id'}==actual[q['id']],q['id']
        assert len(set(q['options']))==4 and 0<=q['answer']<4 and q['explanation']
    earlier=set()
    for stage in ['a1','a2','b1']:
        plan=json.loads((E/stage/'assessment-plan.json').read_text(encoding='utf-8'))
        for form in plan['forms'].values():
            earlier.update(form['ids'])
    assert not earlier.intersection(q['id'] for q in qrows)
    path=yaml.safe_load((ROOT/'path.yaml').read_text(encoding='utf-8'))['chapters']
    chapter=next(c for c in path if c['id']=='b2-grammar')
    assert len(chapter['lessons'])==7 and sum(l['minutes'] for l in chapter['lessons'])==175
    assert chapter['lessons'][-1]['id']=='b2-grammar-checkpoint'
    checkpoint=chapter['lessons'][-1]
    assert len(re.findall(r'(?m)^Tôi làm được:',checkpoint['guide']))==7
    assert checkpoint['deck']==deck['id'] and checkpoint['domain']=='grammar'
    lessons={l['id'] for c in path for l in c['lessons']}
    assert {'g-core-verbs','present-ir-re','b1-anteriorite','b1-conditionnel','b1-reporting'}<=lessons
    for c in path:
        assert c['lessons'][-1]['id']==c['id']+'-checkpoint',c['id']
    links=0
    for p in list((ROOT/'library').glob('*.md'))+list((ROOT/'learn').glob('*.yaml'))+[ROOT/'path.yaml']:
        for slug in re.findall(r'/library/fr/([a-z0-9-]+)',p.read_text(encoding='utf-8')):
            assert (ROOT/'library'/(slug+'.md')).exists(),(p.name,slug)
            links+=1
    learn=yaml.safe_load((ROOT/'learn/b2-choisir-le-mode.yaml').read_text(encoding='utf-8'))
    assert len(learn['steps'])==7 and len(learn['check'])==4
    # Readable punctuation is part of the answer: without it the meaning was reversed.
    assert learn['check'][-1]['options'][3]=='Không; phải có nguồn xác nhận riêng.'
    render=json.loads((E/'current-render-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and set(slugs)<=set(render['evidence_sources']['library'])
    assert 'b2-choisir-le-mode' in render['evidence_sources']['learn']
    audit=json.loads((E/'approved-question-id-check.json').read_text(encoding='utf-8'))
    assert audit['passed'] and all(not x['unapproved_removed'] for x in audit['ids'].values())
    plan={'stage':'B2','status':'first-chapter-snapshot','forms':{'FR-B2-GRAMMAR':{'ids':[q['id'] for q in qrows],'questions':12,'difficulty':[0,6,6],'minutes':15,'pass_correct':9}},'scope':'First chapter only;full stage evidence is checked separately in b2/structure-check.json.'}
    (E/'b2/first-assessment-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    review={'scope':'Manual author review of all fields in the new B2 deck;structural checks do not judge IPA or French semantics','items':card_rows}
    (E/'b2/first-card-review.json').write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result={'stage':'B2','batch':'grammar-chapter','proves_stage_completion':False,'articles':articles,'library_selfchecks':30,'new_cards':30,'new_quiz':12,'quiz_difficulty':[0,6,6],'correct_positions':[3,3,3,3],'earlier_form_id_overlap':0,'path_lessons':7,'learning_minutes':175,'checkpoints':1,'learn':1,'learn_steps':7,'learn_checks':4,'internal_links_checked':links,'original_id_changes_beyond_two_approved':0,'current_render':{k:render[k] for k in ['learn','diagram_states','motion_checks','library','library_states']},'passed':True,'limits':['French meaning,IPA and distractors reviewed manually;these assertions check artifacts and coverage.','For full B2 stage evidence see b2/structure-check.json;this checks the grammar chapter only.','No learner listening/speaking assessment,AI grading,database writes,seed or deploy.']}
    (E/'b2/foundation-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
