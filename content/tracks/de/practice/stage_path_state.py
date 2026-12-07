"""Verify current stage path receipt and expose its predecessor for historical checks."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
def prior_stage_path():
    p=R/'path.yaml';current=yaml.safe_load(p.read_text(encoding='utf-8'));sha=hashlib.sha256(p.read_bytes()).hexdigest()
    receipts=[E/name for name in ['b1-path-review.json','b2-path-review.json','b3-path-review.json','b4-path-review.json','b5-path-review.json','b6-path-review.json','b6-vocab-preparation-path.json','b1-imperative-preparation-path.json'] if (E/name).exists()]
    for receipt in reversed(receipts):
        log=json.loads(receipt.read_text(encoding='utf-8'));assert current==log['after'] and sha==log['after_sha256']
        assert yaml.safe_load(log['before_text'])==log['before'] and log['status']=='applied-no-seed'
        current,sha=log['before'],log['before_sha256']
    return current,sha

def path_at_stage(stage):
    prior_stage_path()  # Validate the entire chain against the actual current file first.
    log=json.loads((E/(stage+'-path-review.json')).read_text(encoding='utf-8'))
    return log['after'],log['after_sha256']
