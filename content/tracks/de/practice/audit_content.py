"""Preservation audit that exposes existing stem collisions rather than hiding them."""
from pathlib import Path
from collections import defaultdict
import hashlib,json,unicodedata,yaml
from question_review_state import verified_bank
from bank_batches import applied_batches,current_question_count,added_question_count,expected_difficulty
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    baseline=json.loads((E/'baseline-ids.json').read_text(encoding='utf-8'))
    old={k:set(v) for k,v in baseline['ids'].items()};current={k:set() for k in old};groups={'cards':defaultdict(list),'questions':defaultdict(list)};difficulty={};qrows=0
    sid=lambda *values:'s_'+hashlib.sha1('\0'.join(values).encode()).hexdigest()[:16]
    norm=lambda s:' '.join(unicodedata.normalize('NFKC',s).casefold().split())
    for p in (R/'decks').glob('*.yaml'):
        d=yaml.safe_load(p.read_text(encoding='utf-8'))
        for i,c in enumerate(d['cards']):
            id=sid(d['id'],c['front'].strip());current['cards'].add(id);groups['cards'][norm(c['front'])].append({'file':p.name,'index':i,'id':id})
    for p in (R/'questions').glob('*.yaml'):
        d=yaml.safe_load(p.read_text(encoding='utf-8'));counts=difficulty.setdefault(d['domain'],[0,0,0])
        for i,q in enumerate(d['questions']):
            id=sid('de',d['domain'],q['stem'].strip());current['questions'].add(id);counts[q.get('difficulty',2)-1]+=1;qrows+=1;groups['questions'][norm(q['stem'])].append({'file':p.name,'index':i,'id':id})
    for ch in yaml.safe_load((R/'path.yaml').read_text(encoding='utf-8'))['chapters']:
        for l in ch['lessons']:assert l['id'] not in current['lessons'];current['lessons'].add(l['id'])
    current['library']={p.stem for p in (R/'library').glob('*.md')};current['learn']={yaml.safe_load(p.read_text(encoding='utf-8'))['id'] for p in (R/'learn').glob('*.yaml')}
    result={'track':'de','scope':'Protected-ID preservation and exact normalized uniqueness;semantic question review remains incomplete','ids':{},'question_rows':qrows,'unique_question_ids':len(current['questions']),'difficulty':difficulty,'duplicate_front_groups':[v for v in groups['cards'].values() if len(v)>1],'duplicate_stem_groups':[v for v in groups['questions'].values() if len(v)>1]}
    for k in current:
        missing=sorted(old[k]-current[k]);assert not missing,(k,missing)
        result['ids'][k]={'before':len(old[k]),'after':len(current[k]),'preserved':len(old[k]&current[k]),'added':len(current[k]-old[k]),'removed':missing}
    assert not result['duplicate_front_groups']
    approved_file=E/'approved-question-migrations.json'
    if approved_file.exists():
        approved=json.loads(approved_file.read_text(encoding='utf-8'));assert approved['status']=='approved-applied-no-seed'
        assert approved['approval']['user_answer']=='Cho phép thay cả hai, ghi old→new; không seed'
        assert len(approved['migrations'])==2 and {r['index'] for r in approved['migrations']}=={8,9}
        expected,_=verified_bank();bank=expected['questions/grammar.yaml']
        for row in approved['migrations']:
            assert row['file']=='questions/grammar.yaml' and bank['questions'][row['index']]['stem']==row['proposed']['stem']
            assert sid('de','grammar',row['proposed']['stem'].strip())==row['new_id']
        assert sid('de','grammar',bank['questions'][10]['stem'].strip())==approved['shared_old_id']
        logs=[b['log'] for b in applied_batches()];additions={'new_ids':[id for log in logs for id in log['new_ids']]}
        assert current['questions']-old['questions']=={r['new_id'] for r in approved['migrations']}|set(additions['new_ids'])
        assert not result['duplicate_stem_groups'] and qrows==len(current['questions'])==current_question_count()
        result['appended_question_rows']=added_question_count()
        result['approved_question_replacements']=[{'row':r['index']+1,'old_id':r['old_id'],'new_id':r['new_id']} for r in approved['migrations']]
        unique=True
    else:
        assert len(result['duplicate_stem_groups'])==1 and {r['index'] for r in result['duplicate_stem_groups'][0]}=={8,9,10}
        assert qrows==125 and len(current['questions'])==123;unique=False
    result.update({'preservation_passed':True,'question_uniqueness_passed':unique,'full_track_complete':False,'pending_collision_resolution':not unique,'shared_old_id_preserved_for_Q11':unique,'seeded':False})
    (E/'protected-id-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
