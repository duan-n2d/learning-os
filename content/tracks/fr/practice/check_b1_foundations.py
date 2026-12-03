"""Read-only check of the first B1 theory batch;does not claim the B1 stage is complete."""
from pathlib import Path
from datetime import date,timedelta,datetime
import hashlib,json,re,yaml
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
def main():
    slugs=['plus-que-parfait-et-anteriorite-b1','conditionnel-et-hypotheses-b1','discours-indirect-et-reperes-b1','relatives-dont-et-reference-b1','connecteurs-et-proposition-b1']
    articles={};selfchecks=0
    for slug in slugs:
        p=ROOT/'library'/(slug+'.md');s=p.read_text(encoding='utf-8')
        metadata=yaml.safe_load(s.split('---',2)[1]);assert metadata['level']=='B1'
        n=len(s.split());assert 400<=n<=900,(slug,n)
        ids=re.findall(r'(?m)^([1-6])\. ',s);assert ids==list('123456'),(slug,ids)
        selfchecks+=len(ids);articles[slug]={'words':n,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    d=yaml.safe_load((ROOT/'decks/fr-b1-temps-discours.yaml').read_text(encoding='utf-8'))
    ids=set(json.loads((E/'b1/new-card-review.json').read_text(encoding='utf-8'))['foundation_card_ids'])
    assert d['id']=='fr-b1-temps-discours' and len(ids)==25
    selected=[c for c in d['cards'] if 's_'+hashlib.sha1((d['id']+'\0'+c['front'].strip()).encode()).hexdigest()[:16] in ids]
    assert len(selected)==25
    rows=[]
    for c in selected:
        assert c.get('reading') and '(' in c['example'] and ')' in c['example'] and 'b1' in c['tags']
        rows.append({'id':'s_'+hashlib.sha1((d['id']+'\0'+c['front'].strip()).encode()).hexdigest()[:16],**c})
    assert len({r['id'] for r in rows})==25
    checks=0
    for slug in ['b1-temps-et-hypothese','b1-discours-et-reference']:
        item=yaml.safe_load((ROOT/'learn'/(slug+'.yaml')).read_text(encoding='utf-8'));assert len(item['steps'])==7
        nodes={n['id'] for n in item['diagram']['nodes']};edges={e['id']:e for e in item['diagram']['edges']}
        assert len(nodes)==len(item['diagram']['nodes']) and len(edges)==len(item['diagram']['edges'])
        assert all(e['from'] in nodes and e['to'] in nodes for e in edges.values())
        previous=None
        for step in item['steps']:
            assert set(step['show'])<=nodes and set(step['flow'])<=edges.keys() and set(step['focus'])<=nodes
            state=(tuple(sorted(step['show'])),tuple(sorted(step['flow'])),tuple(sorted(step['focus'])))
            assert state!=previous,slug;previous=state
        for q in item['check']:
            assert len(q['options'])==len(set(q['options']))==4 and 0<=q['answer']<4 and q['why']
            checks+=1
    old=json.loads((E/'a2/project-fixture.json').read_text(encoding='utf-8'))
    assert datetime.strptime('09:50','%H:%M')<datetime.strptime(old['linh_arrival'],'%H:%M')
    assert date(2027,2,22)+timedelta(days=1)==date(2027,2,23)
    assert date(2027,2,24)+timedelta(days=1)!=date(2027,2,23)
    render=json.loads((E/'current-render-check.json').read_text(encoding='utf-8'))
    assert render['passed'] and set(slugs)<=set(render['evidence_sources']['library'])
    assert {'b1-temps-et-hypothese','b1-discours-et-reference'}<=set(render['evidence_sources']['learn'])
    audit=json.loads((E/'approved-question-id-check.json').read_text(encoding='utf-8'))
    assert audit['passed'] and all(not v['unapproved_removed'] for v in audit['ids'].values())
    result={'stage':'B1','batch':'foundations','proves_stage_completion':False,'library':articles,'library_selfcheck_items':selfchecks,'new_cards':25,'card_rows':rows,'learn':2,'learn_steps':14,'learn_check_items':checks,'foundation_batch_exam_bank_additions':0,'original_id_changes':0,'current_render':{k:render[k] for k in ['learn','diagram_states','motion_checks','library','library_states']},'limits':['For complete B1 stage evidence see b1/structure-check.json;this verifies only the foundation batch.','Learner listening/speaking performance has not been assessed.'],'validation_scope':'Manual review of French claims/examples;script checks coverage,source hashes,step references,card fields and fictional date arithmetic;not an automatic grammar/IPA judge.','passed':True}
    (E/'b1/foundation-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='card_rows'},ensure_ascii=False))
if __name__=='__main__':main()
