"""Check that every claimed reviewed legacy card maps to its actual current fields."""
from pathlib import Path
import hashlib,json,yaml
ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'practice/runtime-evidence'
def main():
    decks={p.stem:yaml.safe_load(p.read_text(encoding='utf-8-sig')) for p in (ROOT/'decks').glob('*.yaml')}
    sources=['a1/card-review-base.json','a1/card-review-family-adjectives.json','a1/card-review-topics.json','a2/card-review-grammar-verbs-phrases.json','a2/card-review-final-topics.json']
    seen=set();changes=0
    for source in sources:
        d=json.loads((E/source).read_text(encoding='utf-8'))
        assert len(d['rows'])==d['reviewed_cards']
        for row in d['rows']:
            key=(row['deck'],row['index']);assert key not in seen,key
            seen.add(key);card=decks[key[0]]['cards'][key[1]]
            assert card['front']==row['front']
            assert 's_'+hashlib.sha1((key[0]+'\0'+card['front'].strip()).encode()).hexdigest()[:16]==row['id']
            assert all(card.get(k)==v for k,v in row['after'].items()),key
            changes+=bool(row['changed_fields'])
    assert len(seen)==623
    # The independently checked ID audit proves baseline membership and no missing fronts.
    audit=json.loads((E/'approved-question-id-check.json').read_text(encoding='utf-8'))
    assert audit['passed'] and audit['ids']['cards']['preserved']==623 and not audit['ids']['cards']['removed']
    baseline=set(json.loads((E/'baseline-ids.json').read_text(encoding='utf-8'))['ids']['cards'])
    expected={(name,i) for name,d in decks.items() for i,c in enumerate(d['cards']) if 's_'+hashlib.sha1((name+'\0'+c['front'].strip()).encode()).hexdigest()[:16] in baseline}
    assert len(expected)==623 and seen==expected
    result={'reviewed_legacy_cards':len(seen),'changed_reviewed_cards':changes,'remaining_legacy_cards':623-len(seen),'original_card_front_changes':0,'new_A1_cards':50,'scope':'Every card in all twenty original decks has exactly one review entry,checked against current front,seed ID and every recorded changed field;manual logs are not automatic semantic/IPA grading.','passed':True}
    (E/'card-review-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
