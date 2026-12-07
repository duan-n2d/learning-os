"""Apply the four concrete problems measured in the first full browser audit."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
class Dumper(yaml.SafeDumper):pass
Dumper.add_representer(str,lambda d,s:d.represent_scalar('tag:yaml.org,2002:str',s,style='|' if '\n' in s else None))
def main():
    p=E/'diagram-geometry-fixes.json';assert not p.exists()
    rows=[];writes=[]
    for slug,edge in [('aussprache-alphabet','e0'),('perfekt','e6'),('adjektivendungen','e4'),('schreiben-a2-vorlagen',None)]:
        path=R/'learn'/(slug+'.yaml');text=path.read_text(encoding='utf-8');b=yaml.safe_load(text);a=copy.deepcopy(b)
        if edge:
            link=next(e for e in a['diagram']['edges'] if e['id']==edge);label=link.pop('label');step=next(s for s in a['steps'] if edge in s.get('flow',[]))
            step['note']=(step.get('note','')+' · '+label).strip(' ·');action={'edge':edge,'label_moved_to_note':label}
        else:
            node=next(n for n in a['diagram']['nodes'] if n['id']=='gruss');assert node['y']==58;node['y']=55;action={'node':'gruss','y_before':58,'y_after':55}
        out=yaml.dump(a,Dumper=Dumper,allow_unicode=True,sort_keys=False,width=105);writes.append((path,out));rows.append({'slug':slug,'before_text':text,'before':b,'after':a,'action':action})
    for path,text in writes:path.write_text(text,encoding='utf-8')
    for row in rows:row['after_sha256']=hashlib.sha256((R/'learn'/(row['slug']+'.yaml')).read_bytes()).hexdigest()
    p.write_text(json.dumps({'rows':rows,'issues_before':40,'source_report':'all-diagrams-after-scalars/render-results.json','seeded':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    # Preserve the foundation lecture history and bring its current hashes forward.
    ledger=E/'foundation-learn-review.json';doc=json.loads(ledger.read_text(encoding='utf-8'))
    for row in doc['rows']:
        if row['slug']=='aussprache-alphabet':
            change=rows[0];assert row['after']==change['before'];row['geometry_followup_before_sha256']=row['after_sha256'];row['after']=change['after'];row['after_sha256']=change['after_sha256']
    ledger.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Four measured geometry problems corrected;IDs and teaching text retained')
if __name__=='__main__':main()
