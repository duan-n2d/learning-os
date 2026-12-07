"""Normalize learner-facing spacing without changing any exercise data or answer."""
from pathlib import Path
import hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
p=R/'path.yaml';path=yaml.safe_load(p.read_text(encoding='utf-8'));chapter=next(c for c in path['chapters'] if c['id']=='topics')
for lesson in chapter['lessons']:
    text=lesson['guide'];text=re.sub(r'(thứ|Thứ)(Hai|Ba|Tư|Năm|Sáu|Bảy)',r'\1 \2',text)
    text=re.sub(r'(?<=[^\W\d_]),(?=\d)',', ',text);text=re.sub(r'(?<=\w)\(',' (',text)
    for before,after in [('cỡL','cỡ L'),('tiếngĐức','tiếng Đức'),('BahnsteigC','Bahnsteig C')]:text=text.replace(before,after)
    lesson['guide']=text
p.write_text(yaml.safe_dump(path,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8');receipt=E/'b3-path-review.json';log=json.loads(receipt.read_text(encoding='utf-8'));log['after']=path;log['after_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();log['guide_typography_note']='Normalized Vietnamese weekday/unit spacing;exercise inputs and answers unchanged.';receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
old=E/'b3-path-render-check.json';(E/'b3-path-render-before-typography.json').write_bytes(old.read_bytes())
print('Polished topic guides;no content values or IDs changed.')
