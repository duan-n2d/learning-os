"""Record the ordered-list spacing correction found in the first render."""
from pathlib import Path
import hashlib,json,yaml
from apply_b5_path import CHECKPOINT,clean
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
p=R/'path.yaml';r=E/'b5-path-review.json';log=json.loads(r.read_text(encoding='utf-8'));d=yaml.safe_load(p.read_text(encoding='utf-8'))
assert d==log['after'] and hashlib.sha256(p.read_bytes()).hexdigest()==log['after_sha256']
l=next(l for c in d['chapters'] for l in c['lessons'] if l['id']=='skills-checkpoint')
assert l['guide'].replace('2.60 phút','2. 60 phút')==clean(CHECKPOINT)
log['render_refinements']=[dict(reason='First actual React probe found the missing space after answer number 2 broke the answer ordered list.',previous_after_sha256=log['after_sha256'],real_writes=0)]
l['guide']=clean(CHECKPOINT);p.write_text(yaml.safe_dump(d,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
log['after']=d;log['after_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();r.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Corrected ordered-list answer spacing; source receipt updated; render must be rerun.')
