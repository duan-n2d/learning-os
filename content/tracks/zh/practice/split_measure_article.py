"""Split the reviewed classifier explanation without removing teaching text."""
from pathlib import Path
import hashlib,json,os,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
p=R/'library/measure-words.md';q=R/'library/measure-words-practice.md'
assert not q.exists()
full=p.read_text(encoding='utf-8');head,tail=full.split('## 3. Một vài điểm chú ý',1)
link='\n\nTiếp tục [Cách chọn lượng từ và thực hành mua sách, gọi đồ uống](/library/zh/measure-words-practice). Tự ghi năm cụm từ mới trước khi chuyển bài; phần sau giải thích vì sao 个 không thay được mọi lượng từ.\n'
left=head.replace('minutes: 8','minutes: 6')+link
right='''---
title: Chọn lượng từ theo ngữ cảnh và thực hành
summary: Phân biệt đơn vị thời gian, lượt hành động và cặp đồ vật; tự sửa lỗi qua tình huống mua sách, gọi đồ uống.
category: Ngữ pháp
level: HSK 1-2
minutes: 8
order: 1.1
tags: [lượng từ, thực hành, 个, 遍]
---

# Chọn lượng từ theo ngữ cảnh và thực hành

Đọc [công thức và bảng cụm từ](/library/zh/measure-words) trước bài này. Bạn sẽ áp dụng lượng từ vào yêu cầu mua hàng, giải thích lựa chọn và kiểm tra ý nghĩa số lượng.

## 3. Một vài điểm chú ý'''+tail
assert 400<=len(left.split())<=900 and 400<=len(right.split())<=900,(len(left.split()),len(right.split()))
p.write_text(left,encoding='utf-8');q.write_text(right,encoding='utf-8')
path=R/'path.yaml';raw=path.read_text(encoding='utf-8')
anchor='            url: /library/zh/measure-words\n'
assert raw.count(anchor)==1
raw=raw.replace(anchor,anchor+'          - title: "Bài thực hành: Chọn lượng từ theo ngữ cảnh"\n            url: /library/zh/measure-words-practice\n')
path.write_text(raw,encoding='utf-8')
before=(Path(os.environ['TEMP'])/'zh-review-before/library/measure-words.md').read_text(encoding='utf-8')
rows=[{'slug':v.stem,'sha256':hashlib.sha256(v.read_bytes()).hexdigest(),'words':len(v.read_text(encoding='utf-8').split())} for v in [p,q]]
record={'scope':'Manual semantic review;original slug retained;long reviewed article split without dropping its teaching text','before':before,'reviewed_before_split':full,'outputs':rows,'corrections':['Scope classifier rule rather than prohibit every bare noun','Do not call 个 universally interchangeable','Separate temporal units and verbal classifiers','Do not limit 只 to small animals','All Chinese examples have pinyin and Vietnamese meaning','Practical quantities,answer key and contextual alternatives'],'HSK_level_metadata_retained_pending_framework':True,'existing_lesson_ids_changed':False,'seeded':False}
(E/'measure-library-review.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows))
