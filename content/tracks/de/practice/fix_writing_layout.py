"""Re-space the full vertical email flow after moving only its last box caused overlap."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
class D(yaml.SafeDumper):pass
D.add_representer(str,lambda d,s:d.represent_scalar('tag:yaml.org,2002:str',s,style='|' if '\n' in s else None))
p=R/'learn/schreiben-a2-vorlagen.yaml';before=p.read_text(encoding='utf-8');a=yaml.safe_load(before)
positions={'anrede':4,'anlass':14,'detail':24,'grund':34,'frage':44,'gruss':55,'weg':24,'check':34}
assert next(n for n in a['diagram']['nodes'] if n['id']=='frage')['y']==48
for n in a['diagram']['nodes']:n['y']=positions[n['id']]
after=yaml.dump(a,Dumper=D,allow_unicode=True,sort_keys=False,width=105);p.write_text(after,encoding='utf-8')
(E/'writing-layout-followup.json').write_text(json.dumps({'before_text':before,'after_text':after,'positions':positions,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'reason':'Previous final candidate had five overlap occurrences between Bitte/Frage and Schluss;redistribute the whole column with unchanged IDs/edges/teaching.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Redistributed email flow;no teaching text or identities changed')
