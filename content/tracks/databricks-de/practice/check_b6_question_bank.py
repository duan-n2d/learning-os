from collections import Counter
from difflib import SequenceMatcher
import hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
NEW=ROOT/'questions/debug-deploy-b6.yaml';OUT=ROOT/'practice/runtime-evidence/b6-question-review.json'
def qid(domain,stem): return 's_'+hashlib.sha1(('databricks-de\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def norm(s): return ' '.join(re.findall(r'[a-z0-9]+',s.lower()))
doc=yaml.safe_load(NEW.read_text(encoding='utf-8'));rows=doc['questions']
assert doc['domain']=='debug-deploy' and len(rows)==48
assert Counter(q['difficulty'] for q in rows)==Counter({1:5,2:23,3:20})
assert Counter(q['type'] for q in rows)==Counter({'single':40,'multi':8})
positions=Counter(q['answer'] for q in rows if q['type']=='single')
assert positions==Counter({0:10,1:10,2:10,3:10}),positions
fresh=[]
for i,q in enumerate(rows,1):
 assert q['domain']=='debug-deploy' and q.get('explanation')
 assert len(q['options'])==4 and len(set(q['options']))==4
 ans=q['answer'] if q['type']=='multi' else [q['answer']]
 assert all(type(a) is int and 0<=a<4 for a in ans) and len(ans)==(2 if q['type']=='multi' else 1),(i,q)
 fresh.append({'file':NEW.name,'number':i,'id':qid('debug-deploy',q['stem']),'question':q})
old=[]
for p in sorted((ROOT/'questions').glob('*.yaml')):
 if p==NEW:continue
 d=yaml.safe_load(p.read_text(encoding='utf-8'))
 for i,q in enumerate(d['questions'],1):old.append({'file':p.name,'number':i,'id':qid(d['domain'],q['stem']),'question':q})
oldnorm={norm(x['question']['stem']) for x in old}; newnorm=[norm(x['question']['stem']) for x in fresh]
exact=[x for x in fresh if norm(x['question']['stem']) in oldnorm]
assert len(newnorm)==len(set(newnorm)),'duplicate B6 stems'
collisions=sorted({x['id'] for x in fresh}&{x['id'] for x in old})
assert not exact and not collisions,(exact,collisions)
candidates=[]
for a in fresh:
 for b in old:
  score=SequenceMatcher(None,norm(a['question']['stem']),norm(b['question']['stem'])).ratio()
  if score>=.46:candidates.append({'comparison':'new-vs-existing','score':round(score,3),'new':a,'existing':b})
for i,a in enumerate(fresh):
 for b in fresh[i+1:]:
  score=SequenceMatcher(None,norm(a['question']['stem']),norm(b['question']['stem'])).ratio()
  if score>=.5:candidates.append({'comparison':'new-vs-new','score':round(score,3),'new':a,'existing':b})
candidates.sort(key=lambda x:x['score'],reverse=True)
result={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'passed':True,'new_questions':48,'existing_questions_compared':len(old),'difficulty':dict(Counter(q['difficulty'] for q in rows)),'types':dict(Counter(q['type'] for q in rows)),'single_answer_positions':dict(positions),'exact_normalized_duplicate_stems':exact,'stable_id_collisions':collisions,'lexical_threshold':.46,'lexical_candidate_pairs':len(candidates),'lexical_candidates':candidates,'seeded':False,'deployed':False}
OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:result[k] for k in ('passed','new_questions','existing_questions_compared','exact_normalized_duplicate_stems','stable_id_collisions','lexical_candidate_pairs','difficulty','types','single_answer_positions')}))
