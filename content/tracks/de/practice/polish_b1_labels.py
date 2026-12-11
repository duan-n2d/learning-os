"""Use visible lesson names and 'Bậc1' rather than opaque keys/CEFR-looking labels."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
p=R/'path.yaml';path=yaml.safe_load(p.read_text(encoding='utf-8'));cp=next(l for c in path['chapters'] for l in c['lessons'] if l['id']=='sound-checkpoint')
assert cp['title']=='Mốc: B1 — Câu cơ bản và lịch cá nhân'
cp['title']='Mốc: Bậc 1 — Câu cơ bản và lịch cá nhân'
for old,new in {
'năm lesson của chapter sound':'năm bài của chương “Phát âm, danh từ và câu cơ bản”',
'mốc B1':'mốc bậc 1','mốcB1':'mốc bậc 1','mốcB2':'mốc bậc 2','bậcB2':'bậc 2',
'Domain vocabulary là nơi ôn rộng':'Phần từ vựng đi kèm là nơi ôn rộng',
'toàn domain':'toàn phần từ vựng',
'ôn numbers-time':'ôn “Số, ngày giờ và thời gian”',
'ôn present-sein-haben':'ôn “Thì hiện tại, sein và haben”',
'ôn verb-position':'ôn “Vị trí động từ trong câu”',
'ôn gender-plural':'ôn “der, die, das và số nhiều”',
'thứHai':'thứ Hai','ởHanoi':'ở Hanoi',
}.items():cp['guide']=cp['guide'].replace(old,new)
p.write_text(yaml.safe_dump(path,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
receipt=E/'b1-path-review.json';log=json.loads(receipt.read_text(encoding='utf-8'));log['after']=path;log['after_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();log['visible_label_note']='Bậc1 is an internal foundation stage,not CEFR B1;remediation uses visible lesson titles.';receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Polished learner labels;lesson IDs unchanged.')
