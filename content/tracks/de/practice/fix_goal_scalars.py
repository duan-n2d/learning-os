"""Quote six malformed learning-goal scalars; no lesson identity/content rewrite."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def main():
    target=E/'goal-scalar-fixes.json';assert not target.exists()
    rows=[];writes=[]
    for p in (R/'learn').glob('*.yaml'):
        text=p.read_text(encoding='utf-8');before=yaml.safe_load(text);after=text;changes=[]
        for i,value in enumerate(before['learn']):
            if isinstance(value,str):continue
            assert isinstance(value,dict) and len(value)==1
            key,val=next(iter(value.items()));scalar=key+': '+val;old='  - '+scalar;new='  - '+json.dumps(scalar,ensure_ascii=False)
            assert after.count(old)==1;after=after.replace(old,new);changes.append({'index':i,'before':value,'after':scalar})
        if changes:
            a=yaml.safe_load(after);assert all(isinstance(x,str) for x in a['learn'])
            assert {k:v for k,v in a.items() if k!='learn'}=={k:v for k,v in before.items() if k!='learn'}
            rows.append({'slug':p.stem,'before_text':text,'after_text':after,'changes':changes});writes.append((p,after))
    assert len(rows)==3 and sum(len(r['changes']) for r in rows)==6
    for p,text in writes:p.write_text(text,encoding='utf-8')
    for row in rows:row['sha256']=hashlib.sha256((R/'learn'/(row['slug']+'.yaml')).read_bytes()).hexdigest()
    target.write_text(json.dumps({'rows':rows,'cause':'Unquoted colon-space parsed as YAML mapping;React child type error observed on Akkusativ','seeded':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Quoted six goals in three files; all IDs and teaching steps unchanged')
if __name__=='__main__':main()
