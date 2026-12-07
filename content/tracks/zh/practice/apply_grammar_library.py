"""Publish reviewed grammar drafts;split long articles at teaching boundaries."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
P=E/'grammar-library-review.json';doc=json.loads(P.read_text(encoding='utf-8'))
assert doc['status']=='reviewed-drafts-not-applied'
SPLITS={
 'word-order':('## 4.','word-order-negation','Phạm vi phủ định và cụm bổ nghĩa trong câu','Đọc vị trí thời gian và nơi chốn trước bài này; tiếp theo phân biệt phạm vi phó từ, định ngữ và thực hành báo lịch.'),
 'question-forms':('## 6.','question-words-and-context','Đại từ nghi vấn và thông tin cần hỏi','Đọc các mẫu hỏi có/không và lựa chọn trước bài này; tiếp theo chọn từ hỏi và giữ đúng thông tin muốn biết.'),
 'le-particle':('## 4.','le-negation-and-context','Phủ định, thói quen và ngữ cảnh của 了','Đọc hai chức năng của 了 trước bài này; tiếp theo đối chiếu sự kiện không xảy ra với tình huống thay đổi.'),
 'de-structural-particles':('## 3.','de-adverbials-and-practice','Trạng ngữ 地 và tự kiểm ba chữ de','Đọc 的 nối định ngữ và 得 nối bổ ngữ trước bài này; tiếp theo viết trạng ngữ và giải thích lựa chọn trong tình huống.'),
 'zai-and-zhengzai':('## 4.','progressive-context-and-practice','Mốc thời gian, phủ định và thực hành đang làm gì','Đọc ba chức năng của 在 trước bài này; tiếp theo dùng 正在 tại mốc hiện tại hoặc quá khứ và phân biệt phủ định hoạt động với nơi chốn.'),
}
pending={};path=R/'path.yaml';path_raw=path.read_text(encoding='utf-8')
for row in doc['rows']:
 slug=row['slug'];p=R/'library'/(slug+'.md')
 assert p.read_text(encoding='utf-8')==row['before'],slug
 full=row['reviewed'];parts={slug:full}
 if slug in SPLITS:
  marker,new_slug,title,intro=SPLITS[slug];assert full.count(marker)==1
  assert not (R/'library'/(new_slug+'.md')).exists()
  head,tail=full.split(marker,1)
  parts[slug]=head+'\nTiếp tục ['+title+'](/library/zh/'+new_slug+'). Phần nối tiếp giữ các ví dụ, giải thích và bài tự kiểm của chủ đề; đọc theo thứ tự để phân biệt các cấu trúc.\n'
  _,front,_=full.split('---',2);meta=yaml.safe_load(front)
  meta.update(title=title,summary=intro,minutes=7,order=float(meta['order'])+0.1)
  parts[new_slug]='---\n'+yaml.safe_dump(meta,allow_unicode=True,sort_keys=False).strip()+'\n---\n\n# '+title+'\n\n'+intro+'\n\n[Quay lại phần đầu](/library/zh/'+slug+').\n\n'+marker+tail
  anchor='            url: /library/zh/'+slug+'\n';assert path_raw.count(anchor)>=1,slug
  path_raw=path_raw.replace(anchor,anchor+'          - title: '+json.dumps('Bài nối tiếp: '+title,ensure_ascii=False)+'\n            url: /library/zh/'+new_slug+'\n')
  row['split']={'marker':marker,'continuation':new_slug}
 outputs=[]
 for out_slug,text in parts.items():
  words=len(text.split());assert 400<=words<=900,(out_slug,words)
  pending[R/'library'/(out_slug+'.md')]=text
  outputs.append({'slug':out_slug,'words':words,'sha256':hashlib.sha256(text.encode()).hexdigest()})
 row['outputs']=outputs
guides=[
 ('Đọc ba trang ngữ pháp dưới đây.','Đọc hai phần bài trật tự từ để đối chiếu; ba trang ngữ pháp ngoài là tài liệu tra thêm về câu tính từ và câu hỏi.'),
 ('Đọc hai trang dưới đây.\n          - 了 sau động từ biểu thị điều gì?','Đọc phần phủ định sự kiện và tình huống thay đổi; hai trang ngoài là tài liệu tra thêm.\n          - 了 sau động từ biểu thị điều gì?'),
 ('Vì sao nói 他很高 mà không nói 他是高?','Viết một câu tả chiều cao trung tính với 很; đối chiếu cách nhấn xác nhận có 是 theo bài trật tự từ.'),
 ('Vì sao quá khứ phủ định dùng 没 mà không dùng 不?','Phân biệt phủ định sự kiện bằng 没 với 不想 nêu ý muốn, kể cả khi câu có mốc quá khứ.'),
 ('Vì sao không nói 他是很高?','他很高 và 他是很高 khác sắc thái gì trong ngữ cảnh tả trung tính và nhấn xác nhận?'),
 ('他说得很好 và 他很好地说 khác nhau thế nào?','他说得很好 và 他认真地说 khác nhau thế nào về bổ ngữ đánh giá và trạng ngữ cách thức?'),
 ('Vì sao 我没去了 sai?','Nếu muốn nói đã không đi, sửa 我没去了 thế nào? Vì sao 我没钱了 lại có thể dùng 了 cuối câu?'),
 ('Khi nào KHÔNG dùng 了?','Khi nào không cần tự thêm 了? Cho một câu thói quen có mốc quá khứ.'),
 ('Vì sao không nói 你吃什么吗?','Nếu muốn hỏi ăn gì, dùng câu nào? Phân biệt với câu bao ngoài 你知道他吃什么吗？'),
]
for old,new in guides:
 assert path_raw.count(old)==1,old
 path_raw=path_raw.replace(old,new,1)
doc['path_guide_corrections']=[{'before':a,'after':b} for a,b in guides]
# Link corrected early guides to the explanations that teach their distinctions.
path_doc=yaml.safe_load(path_raw)
early={'basic-sentences':[('Trật tự từ và cách tả trung tính','word-order'),('Phạm vi phó từ và câu nhấn xác nhận','word-order-negation')], 'le-mei':[('Phủ định sự kiện và tình huống thay đổi','le-negation-and-context')]}
for chapter in path_doc['chapters']:
 for lesson in chapter['lessons']:
  if lesson['id'] in early:
   lesson['resources'].extend({'title':title,'url':'/library/zh/'+slug} for title,slug in early[lesson['id']])
# Insert only the additional resource lines;retain the existing YAML style and guides.
for lesson_id,links in early.items():
 start=path_raw.index('      - id: '+lesson_id+'\n');next_lesson=path_raw.find('      - id:',start+1)
 stop=next_lesson if next_lesson>=0 else len(path_raw)
 block=path_raw[start:stop];needle='        deck:'
 point=block.find(needle)
 if point<0:point=block.find('        domain:')
 assert point>=0
 addition=''.join('          - title: '+json.dumps(title,ensure_ascii=False)+'\n            url: /library/zh/'+slug+'\n' for title,slug in links)
 block=block[:point]+addition+block[point:];path_raw=path_raw[:start]+block+path_raw[stop:]
assert yaml.safe_load(path_raw)==path_doc
# All assertions pass before the first content write.
assert len(pending)==11
for p,text in pending.items():p.write_text(text,encoding='utf-8')
for row in doc['rows']:
 for out in row['outputs']:
  p=R/'library'/(out['slug']+'.md')
  assert p.read_text(encoding='utf-8')==pending[p]
  out['normalized_sha256']=out['sha256']
  out['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
path.write_text(path_raw,encoding='utf-8')
doc.update(status='applied-original-ids-preserved',seeded=False,deployed=False,existing_lesson_ids_changed=False,HSK_framework_pending=True)
P.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({p.stem:len(t.split()) for p,t in pending.items()}))
