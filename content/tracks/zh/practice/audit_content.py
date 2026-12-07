"""Chinese adapter for the shared protected-ID audit;aggregate repeated domain files."""
from pathlib import Path
import importlib.util,json,yaml
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
helper=HERE.parents[1]/'en/practice/audit_track.py'
spec=importlib.util.spec_from_file_location('shared_content_audit',helper)
engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
base=engine.inventory

def inventory(root):
    ids,_=base(root);difficulty={}
    for p in (root/'questions').glob('*.yaml'):
        doc=yaml.safe_load(p.read_text(encoding='utf-8-sig'));levels=difficulty.setdefault(doc['domain'],[0,0,0])
        for q in doc['questions']:levels[q.get('difficulty',2)-1]+=1
    return ids,difficulty

engine.inventory=inventory
if __name__=='__main__':
    result=engine.audit(ROOT,baseline_ids=HERE/'runtime-evidence/baseline-ids.json')
    (HERE/'runtime-evidence/protected-id-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
