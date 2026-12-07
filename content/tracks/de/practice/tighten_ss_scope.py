"""Keep the short-vowel ss mnemonic from being read as a rule for every /s/."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
old='Sau nguyên âm ngắn dùng **ss**:'
new='Khi đối chiếu ß/ss trong các từ mẫu này, sau nguyên âm ngắn có **ss**; không suy mọi âm /s/ sau nguyên âm ngắn đều phải viết đôi:'
p=E/'foundation-library-review.json';doc=json.loads(p.read_text(encoding='utf-8'));row=next(r for r in doc['rows'] if r['slug']=='pronunciation-spelling')
assert row['reviewed'].count(old)==row['head'].count(old)==1
row['followup_edits'].append({'old':old,'new':new});row['reviewed']=row['reviewed'].replace(old,new);row['head']=row['head'].replace(old,new)
o=row['outputs'][0];file=R/'library'/(o['slug']+'.md');assert hashlib.sha256(file.read_bytes()).hexdigest()==o['sha256'];assert o['text'].count(old)==1
o['text']=o['text'].replace(old,new);o['words']=len(o['text'].split());assert o['words']<=900;file.write_text(o['text'],encoding='utf-8');o['sha256']=hashlib.sha256(file.read_bytes()).hexdigest()
p.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Scoped short-vowel ss mnemonic;first article word groups='+str(o['words']))
