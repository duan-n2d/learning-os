"""Split the reviewed character explanation;retain original slug and teaching text."""
from pathlib import Path
import hashlib,json,os
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
p=R/'library/how-characters-work.md';q=R/'library/han-viet-and-word-meaning.md'
assert not q.exists()
full=p.read_text(encoding='utf-8');head,tail=full.split('## 4. Lối tắt Hán Việt',1)
left=head.replace('minutes: 9','minutes: 8')+'''
## Tự kiểm trước khi chuyển bài

Nhìn 妈 mā và 吗 ma: cả hai có 马 mǎ nhưng khác phần bên trái. Phần nào gợi
mẹ, phần nào liên quan lời nói? Đáp: 女 trong 妈, 口 trong 吗. Cả hai không
giữ thanh 3 của 马, nên phần gợi âm không thay được tra pinyin. Đây là bài
nhận hình và so cách đọc, không yêu cầu đoán chắc chữ lạ.

Tiếp tục [Hán Việt và nghĩa từ hiện đại](/library/zh/han-viet-and-word-meaning)
để thử các từ quen mắt nhưng dễ dịch sai.
'''
right='''---
title: Hán Việt và nghĩa từ tiếng Trung hiện đại
summary: Dùng âm Hán Việt để gợi nhớ, kiểm lại pinyin và ngữ cảnh; luyện phân biệt 大家, 东西, 便宜 qua ví dụ có đáp án.
category: Chữ Hán
level: HSK 1
minutes: 7
order: 2.1
tags: [Hán Việt, từ vựng, nghĩa từ]
---

# Hán Việt và nghĩa từ hiện đại

Bài này nối tiếp [cấu tạo chữ Hán](/library/zh/how-characters-work). Mục tiêu
là tách ba việc: nhận mặt chữ, đọc tiếng Trung và hiểu nghĩa của từ trong câu.

## 4. Lối tắt Hán Việt'''+tail+'''

## Thử trong tình huống

Bạn mở đầu buổi học bằng 大家好！ Dàjiā hǎo! (Chào mọi người!), rồi hỏi
你买了什么东西？ Nǐ mǎi le shénme dōngxi? (Bạn đã mua đồ gì?). Gạch dưới
hai từ dễ dịch nhầm và viết nghĩa trước khi xem đáp án: 大家 là mọi người,
东西 là đồ vật. Không có thông tin người giàu hoặc hướng đông/tây trong hai
câu này. Tra nghĩa theo cả từ và ngữ cảnh, không chỉ đọc tên từng chữ.
'''
for text in [left,right]:assert 400<=len(text.split())<=900,len(text.split())
p.write_text(left,encoding='utf-8');q.write_text(right,encoding='utf-8')
path=R/'path.yaml';raw=path.read_text(encoding='utf-8');anchor='            url: /library/zh/how-characters-work\n';assert raw.count(anchor)==1
raw=raw.replace(anchor,anchor+'          - title: "Bài đọc nối tiếp: Hán Việt và nghĩa từ hiện đại"\n            url: /library/zh/han-viet-and-word-meaning\n')
path.write_text(raw,encoding='utf-8')
rows=[{'slug':v.stem,'sha256':hashlib.sha256(v.read_bytes()).hexdigest(),'words':len(v.read_text(encoding='utf-8').split())} for v in [p,q]]
record={'scope':'Manual full-article review and split;keep original slug and all reviewed teaching paragraphs','before':(Path(os.environ['TEMP'])/'zh-review-before/library/how-characters-work.md').read_text(encoding='utf-8'),'reviewed_before_split':full,'outputs':rows,'corrections':['Remove unsupported learning-speed multiplier','Separate mnemonic/current glyph from historical etymology','Distinguish indexing radical and visible component','Correct deck count38 to36 and Yun/Wu component example','Scope simplified/traditional usage and HanViet guessing','Add exercises with pinyin,Vietnamese meaning and solutions'],'HSK_metadata_pending_framework':True,'existing_lesson_ids_changed':False,'seeded':False}
(E/'character-library-review.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows))
