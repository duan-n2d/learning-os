"""Read-only ID audit with explicit user-approved question replacements."""
import argparse,importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
helper=ROOT.parent/'en/practice/audit_track.py'
spec=importlib.util.spec_from_file_location('shared_id_audit',helper)
shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--before',type=Path)
    source.add_argument('--baseline-ids',type=Path)
    parser.add_argument('--approved-migrations',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    report=shared.audit(ROOT,args.before,args.baseline_ids,args.approved_migrations)
    report['ids']['articles']=report['ids'].pop('library')
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
