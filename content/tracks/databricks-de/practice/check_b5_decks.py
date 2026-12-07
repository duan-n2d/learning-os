"""Check B5 cards for exact and lexical collisions with current Databricks decks."""
from collections import Counter
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path
import hashlib,json,re,yaml
ROOT=Path(__file__).resolve().parents[1]
FRESH=ROOT/'decks/dbx-b5-operations.yaml'
OUT=ROOT/'practice/runtime-evidence/b5-deck-review.json'
def norm(s): return ' '.join(re.findall(r'[a-z0-9]+',s.lower()))
def main():
 deck=yaml.safe_load(FRESH.read_text(encoding='utf-8')); assert deck['id']=='dbx-b5-operations'; assert len(deck['cards'])==25
 fresh=[]
 for i,c in enumerate(deck['cards'],1):
  assert c.get('front') and c.get('back') and c.get('example') and c.get('tags')
  fresh.append({'deck':deck['id'],'number':i,'front':c['front']})
 old=[]
 for p in sorted((ROOT/'decks').glob('*.yaml')):
  if p==FRESH: continue
  d=yaml.safe_load(p.read_text(encoding='utf-8'))
  for i,c in enumerate(d['cards'],1): old.append({'deck':d['id'],'number':i,'front':c['front']})
 exact=[n for n in fresh if any(norm(n['front'])==norm(o['front']) for o in old)]
 assert len({norm(x['front']) for x in fresh})==len(fresh)
 pairs=[]
 for n in fresh:
  for o in old:
   score=SequenceMatcher(None,norm(n['front']),norm(o['front'])).ratio()
   if score>=.6: pairs.append({'score':round(score,3),'new':n,'existing':o})
 pairs.sort(key=lambda x:x['score'],reverse=True)
 out={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'passed':not exact,'new_cards':len(fresh),'existing_cards_compared':len(old),'exact_normalized_front_duplicates':exact,'lexical_candidate_threshold':.6,'lexical_candidate_pairs':len(pairs),'lexical_limit':'Lexical similarity is a manual triage signal, not a semantic verdict.','top_lexical_candidates':pairs[:200],'source_sha256':hashlib.sha256(FRESH.read_bytes()).hexdigest(),'seeded':False,'deployed':False}
 OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:out[k] for k in ['passed','new_cards','existing_cards_compared','exact_normalized_front_duplicates','lexical_candidate_pairs']}))
if __name__=='__main__':main()
