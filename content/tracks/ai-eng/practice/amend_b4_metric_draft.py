"""Correct a native-check-detected arithmetic error without replacing the original baseline."""
from pathlib import Path
import hashlib
import json
import yaml

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/b4-card-review'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
target=OUT/'draft-arithmetic-amendment.json'
assert not target.exists()
assert not (OUT/'check.json').exists()
review=read(OUT/'review.json');prior=sha(ROOT/'decks/ai-text-to-sql.yaml')
before_sha=sha(OUT/'before.json');cfg=read(ROOT/'b4-card-review-config.json')
note=next(r for r in cfg['decks']['ai-text-to-sql'] if r['front']=='Semantic metric')
row=next(r for r in review['rows'] if r['front']=='Semantic metric')
old_example=row['after']['example'];assert '50%' in old_example
doc=yaml.safe_load((ROOT/'decks/ai-text-to-sql.yaml').read_text(encoding='utf-8'))
card=next(c for c in doc['cards'] if c['front']=='Semantic metric')
assert card==row['after'];card['example']=note['example']
row['after']['example']=note['example'];row['review_note']=note['review']
(ROOT/'decks/ai-text-to-sql.yaml').write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
review['source_sha256']['decks/ai-text-to-sql.yaml']=sha(ROOT/'decks/ai-text-to-sql.yaml')
review['config_sha256']=sha(ROOT/'b4-card-review-config.json')
(OUT/'review.json').write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert sha(OUT/'before.json')==before_sha
target.write_text(json.dumps(dict(reason='Native arithmetic check caught incorrect 50% in authored draft; mean of .9 and .01 is .455.',
  front='Semantic metric',id=row['id'],old_draft_example=old_example,new_example=note['example'],
  source_before=prior,source_after=sha(ROOT/'decks/ai-text-to-sql.yaml'),baseline_preserved=before_sha,
  card_id_changes=0,helper_sha256=sha(Path(__file__))),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Corrected draft arithmetic; original baseline and identity preserved.')
