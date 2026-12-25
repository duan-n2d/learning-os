"""Bind a finalized bank report to current sources after manual screenshot inspection."""
from pathlib import Path
import argparse
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('bank');parser.add_argument('screenshot');args=parser.parse_args()
    assert re.fullmatch('[a-z0-9-]+',args.bank)
    out=ROOT/'practice/runtime-evidence'/(args.bank+'-question-review')
    target=out/'final-bindings.json';assert not target.exists(),'Do not overwrite a finalized receipt'
    chain=json.loads((ROOT/'practice/runtime-evidence/question-review-chain.json').read_text(encoding='utf-8'))
    bindings=json.loads((out/'phase-bindings.json').read_text(encoding='utf-8'))
    report=ROOT/(args.bank+'-question-review.md')
    assert all(sha(ROOT/n)==h for n,h in chain['source_sha256'].items())
    assert bindings['chain_sha256']==sha(ROOT/'practice/runtime-evidence/question-review-chain.json')
    assert bindings['report_sha256']==sha(report)
    assert bindings['config_sha256']==sha(ROOT/(args.bank+'-question-review-config.json'))
    links=re.findall(r'\]\(([^)]+)\)',report.read_text(encoding='utf-8'))
    local=[ROOT/x for x in links if '://' not in x and not x.startswith('#')]
    assert all(p.exists() for p in local)
    image=out/args.screenshot;assert image.parent==out and image.suffix=='.png' and image.exists()
    bindings.update(mobile_screenshot_visually_inspected=True,mobile_screenshot_sha256=sha(image),
        local_report_links_verified=len(local),native_receipt_sha256=sha(out/'native-references.json'),
        native_helper_sha256=sha(ROOT/'practice'/('check_'+args.bank+'_question_references.py')),
        finalizer_sha256=sha(Path(__file__)))
    target.write_text(json.dumps(bindings,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,reviewed=chain['reviewed_questions'],remaining=chain['remaining_questions'],local_links=len(local))))


if __name__=='__main__':main()
