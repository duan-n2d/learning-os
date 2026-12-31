"""Freeze the aggregate manifest/audit at a reviewed card stage after image inspection."""
from pathlib import Path
import argparse
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'practice/runtime-evidence'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('stage');parser.add_argument('screenshot');args=parser.parse_args()
    assert args.stage in ['b1','b2','b3','b4','b5','b6','optional']
    out=E/(args.stage+'-card-review');target=out/'final-bindings.json'
    assert not target.exists(),'Keep prior final bindings immutable'
    chain=read(E/'content-review-chain.json');audit=read(E/'content-review-current-audit.json');bindings=read(out/'phase-bindings.json')
    assert audit['passed'] and audit['content_chain_sha256']==sha(E/'content-review-chain.json')
    assert all(sha(ROOT/p)==h for p,h in chain['source_sha256'].items())
    assert bindings['content_chain_sha256']==sha(E/'content-review-chain.json')
    assert bindings['report_sha256']==sha(ROOT/(args.stage+'-card-review.md'))
    image=out/args.screenshot;assert image.parent==out and image.suffix=='.png' and image.exists()
    for source,name in [(E/'content-review-chain.json','content-chain-at-phase.json'),
                        (E/'content-review-current-audit.json','current-audit-at-phase.json')]:
        destination=out/name;assert not destination.exists();destination.write_bytes(source.read_bytes())
    bindings.update(mobile_screenshot_visually_inspected=True,mobile_screenshot_sha256=sha(image),
        current_audit_sha256=sha(out/'current-audit-at-phase.json'),
        immutable_content_chain='content-chain-at-phase.json',immutable_current_audit='current-audit-at-phase.json',
        finalizer_sha256=sha(Path(__file__)))
    target.write_text(json.dumps(bindings,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,reviewed=chain['reviewed_card_count'],remaining=chain['remaining_cards'],immutable_phase_manifest=True)))


if __name__=='__main__':main()
