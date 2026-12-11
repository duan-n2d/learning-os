"""Reconstruct all cards from the snapshot plus disjoint review ledgers."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def sid(deck,front):return 's_'+hashlib.sha1((deck+'\0'+front.strip()).encode()).hexdigest()[:16]
def verified_cards():
    snapshot=json.loads((E/'initial-source-snapshot.json').read_text(encoding='utf-8'))['files'];expected={n:yaml.safe_load(t) for n,t in snapshot.items() if n.startswith('decks/')};reviews=[];seen=set();original_ids=[]
    for d in expected.values():original_ids.extend(sid(d['id'],c['front']) for c in d['cards'])
    for name in ['foundation-card-review.json','places-card-review.json','daily-card-review.json','life-card-review.json','action-card-review.json','structure-card-review.json']:
        review=json.loads((E/name).read_text(encoding='utf-8'));reviews.append(review)
        for f in review['files']:
            key=f['path'].replace('\\','/');assert f['before_text']==snapshot[key]
            assert hashlib.sha256((R/key).read_bytes()).hexdigest()==f['after_sha256']
        for change in review.get('deck_changes',[]):
            assert change['field']=='description' and change['deck']=='de-separable-verbs'
            deck=expected['decks/'+change['deck']+'.yaml'];assert deck['description']==change['before']
            deck['description']=change['after']
        for row in review['rows']:
            key=(row['deck'],row['index']);assert key not in seen;seen.add(key)
            d=expected['decks/'+row['deck']+'.yaml'];old=d['cards'][row['index']];new=row['after'];assert old==row['before']
            assert old['front']==new['front']==row['front'] and row['id_before']==row['id_after']==sid(d['id'],old['front'])
            assert row['changed_fields']==[k for k in new if new[k]!=old.get(k)] and set(row['changed_fields'])<={'back','reading','example','tags'}
            assert row['review_note'] and new['back'] and new.get('example')
            assert new.get('reading') or (row['deck']=='de-grammar-patterns' and 'reading' not in new)
            d['cards'][row['index']]=copy.deepcopy(new)
    assert set(expected)=={'decks/'+p.name for p in (R/'decks').glob('*.yaml')}
    current_ids=[]
    for name,d in expected.items():
        assert yaml.safe_load((R/name).read_text(encoding='utf-8'))==d
        current_ids.extend(sid(d['id'],c['front']) for c in d['cards'])
    assert original_ids==current_ids and len(current_ids)==len(set(current_ids))==681 and len(seen)==681
    return expected,reviews
