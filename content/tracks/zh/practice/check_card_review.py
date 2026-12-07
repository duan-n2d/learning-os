"""Match every reviewed original Chinese card against its protected ID and recorded fields."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    baseline=set(json.loads((E/'baseline-ids.json').read_text(encoding='utf-8'))['ids']['cards'])
    decks={}
    for p in (R/'decks').glob('*.yaml'):
        doc=yaml.safe_load(p.read_text(encoding='utf-8'));decks[doc['id']]=doc
    seen=set();changed_ids=set();fields={};sources=[]
    amendment_doc=json.loads((E/'han-viet-additions.json').read_text(encoding='utf-8'))
    amendments={}
    for row in amendment_doc['changes']:
        key=row['id'];assert key in baseline and key not in amendments
        c=decks[row['deck']]['cards'][row['index']]
        assert c['front']==row['front']==row['before']['front']==row['after']['front']
        assert 's_'+hashlib.sha1((row['deck']+'\0'+c['front'].strip()).encode()).hexdigest()[:16]==key
        assert row['changed_fields']==['han_viet']
        before=dict(row['before']);before['han_viet']=row['after']['han_viet']
        assert before==row['after'] and row['after']==c
        amendments[key]=row
    for p in sorted(E.glob('card-review-*.json')):
        if p.name=='card-review-check.json':continue
        doc=json.loads(p.read_text(encoding='utf-8'));sources.append(p.name)
        for row in doc['rows']:
            key=row['id'];assert key in baseline and key not in seen;seen.add(key)
            c=decks[row['deck']]['cards'][row['index']]
            assert c['front']==row['front']==row['before']['front']
            assert 's_'+hashlib.sha1((row['deck']+'\0'+c['front'].strip()).encode()).hexdigest()[:16]==key
            amendment=amendments.get(key)
            recorded_after=amendment['before'] if amendment else c
            assert (amendment['after'] if amendment else row['after'])==c,key
            if amendment: assert row['after']==amendment['before'],key
            else: assert c==row['after'],key
            assert c.get('reading') and c.get('back') and '(' in c['example'] and c['example'].endswith(')')
            assert row['before']['tags']==c['tags'] # Level assignment still pending.
            actual=[k for k in ['back','reading','han_viet','example','tags'] if row['before'].get(k)!=recorded_after.get(k)]
            assert actual==row['changed_fields']
            if actual:changed_ids.add(key)
            for field in actual:fields[field]=fields.get(field,0)+1
            if c.get('han_viet'):assert c['han_viet'].isupper()
    for key,row in amendments.items():
        assert key in seen
        fields['han_viet']=fields.get('han_viet',0)+1
        changed_ids.add(key)
    pattern=decks['zh-sentence-patterns']
    assert len(pattern['cards'])==30
    assert all(not any(s in c['reading'] for s in ['+','Adj','S ','V ','N ']) for c in pattern['cards'])
    all_ids={'s_'+hashlib.sha1((deck+'\0'+c['front'].strip()).encode()).hexdigest()[:16] for deck,d in decks.items() for c in d['cards']}
    assert baseline<=all_ids
    hv=sum(bool(c.get('han_viet')) for d in decks.values() for c in d['cards'])
    result={'scope':'Original card review plus sourced Han Viet additions;not a phonetic or HSK-level grader','baseline_cards':len(baseline),'reviewed_original_cards':len(seen),'changed_reviewed_cards':len(changed_ids),'changed_fields':fields,'remaining_original_cards':len(baseline-seen),'original_front_changes':0,'all_original_card_ids_present':True,'cards_with_han_viet':hv,'cards_without_han_viet':len(all_ids)-hv,'review_sources':sources,'review_addenda':['han-viet-additions.json'],'han_viet_additions':len(amendments),'HSK_framework':'HSK 3.0','HSK_level_mapping_pending':True,'passed':True,'limits':['Pinyin,meaning,Hán Việt and usage were reviewed manually;these assertions check records and preservation.','Blank Hán Việt is not automatically an error;do not invent an unfamiliar reading.','Existing HSK tags were retained and have not yet been validated against the selected framework.']}
    (E/'card-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
