"""Propose a neutral graph/comparison front; preserve current identity until approval."""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/optional-card-review'
review=json.loads((OUT/'review.json').read_text(encoding='utf-8'))
row=next(r for r in review['rows'] if r['front']=='Khi nào graph thắng bảng')
proposed='Khi nào nên thử graph thay bảng?'
new_id='s_'+hashlib.sha1(('ai-graph-optional\0'+proposed).encode()).hexdigest()[:16]
target=OUT/'pending-fronts.json';assert not target.exists()
target.write_text(json.dumps(dict(rows=[dict(old_front=row['front'],old_id=row['id'],proposed_front=proposed,
    new_id_if_approved=new_id,reason='Bỏ tiền đề graph phải thắng; back đã nêu chọn theo workload và baseline, không tự đổi ID/SRS.',
    approval_received=False,applied=False)],front_changes_applied=0,
    helper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Recorded one pending front; no identity change.')
