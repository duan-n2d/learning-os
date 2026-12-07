"""Publish the final seven reviewed originals with length-preserving continuations."""
from pathlib import Path
import hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
p=E/'final-library-review.json';doc=json.loads(p.read_text(encoding='utf-8'))
assert doc['status']=='reviewed-drafts-not-applied'
hsk=json.loads((E/'hsk-article-review.json').read_text(encoding='utf-8'))
assert hsk['status']=='reviewed-draft-not-applied'
doc['rows'].append({k:hsk[k] for k in ['slug','before','reviewed','words']})
splits={
 'ba-sentences':('## 4.','ba-negation-and-practice','Phủ định và thực hành câu 把'),
 'bi-comparisons':('## 5.','comparisons-equality-and-practice','Ngang bằng, phạm vi so sánh và bài thực hành'),
 'numbers-and-money':('## 5.','money-shopping-and-practice','Giá tiền, khối lượng và tính hóa đơn'),
 'time-and-dates':('## 4.','dates-schedules-and-practice','Ngày tháng, lịch hẹn và thời lượng'),
 'pinyin-initials-finals':('## 2.','pinyin-finals-and-spelling','Vận mẫu, ü và chính tả pinyin'),
 'stroke-order-rules':('## 3.','stroke-exceptions-and-practice','Ngoại lệ thứ tự nét và luyện bảy nét của 我'),
 'hsk-exam-and-study-plan':('## 5.','study-plan-and-evidence','Lịch học tám tuần và ghi nhận tiến bộ'),
}
pending={};path=R/'path.yaml';raw=path.read_text(encoding='utf-8')
for row in doc['rows']:
 slug=row['slug'];source=R/'library'/(slug+'.md');assert source.read_text(encoding='utf-8')==row['before']
 marker,new_slug,title=splits[slug];full=row['reviewed'];assert full.count(marker)==1
 head,tail=full.split(marker,1);assert not (R/'library'/(new_slug+'.md')).exists()
 intro={
  'ba-sentences':'Phân biệt phủ định toàn hành động với phủ định bổ ngữ, rồi viết lời đề nghị cất cuốn sách đã xác định vào túi.',
  'bi-comparisons':'Chọn mẫu ngang bằng hoặc chênh lệch theo dữ liệu hai cửa hàng; giữ đúng hướng so sánh và tính phần giá chênh.',
  'numbers-and-money':'Đọc giá và đơn vị khối lượng trong giao dịch giả định; tính tổng hóa đơn, tiền trả lại và phân biệt 斤 với cân Việt Nam.',
  'time-and-dates':'Đọc ngày tháng, phân biệt tháng lịch với khoảng thời gian; kiểm giờ đến sớm và độ dài một buổi học.',
  'pinyin-initials-finals':'Từ thanh mẫu chuyển sang vận mẫu: phân biệt ü/u, âm cuối mũi và cách đặt dấu thanh khi viết pinyin.',
  'stroke-order-rules':'Đối chiếu ngoại lệ của khẩu quyết thứ tự nét; kiểm đủ bảy nét của 我 và tự kiểm các chữ viết tay theo mẫu.',
  'hsk-exam-and-study-plan':'Lập lịch học tám tuần có thể điều chỉnh, tính đúng tổng giờ và ghi lỗi đã sửa; không quy đổi thời gian học thành chứng nhận năng lực.',
 }[slug]
 left=head+'\nTiếp tục ['+title+'](/library/zh/'+new_slug+').\n'
 meta=yaml.safe_load(full.split('---',2)[1]);meta.update(title=title,summary=intro,minutes=7,order=float(meta['order'])+0.1)
 right='---\n'+yaml.safe_dump(meta,allow_unicode=True,sort_keys=False).strip()+'\n---\n\n# '+title+'\n\n'+intro+'\n\n[Đọc phần đầu](/library/zh/'+slug+').\n\n'+marker+tail
 row['split']={'marker':marker,'continuation':new_slug};row['outputs']=[]
 for out_slug,text in [(slug,left),(new_slug,right)]:
  words=len(text.split());assert 400<=words<=900,(out_slug,words)
  pending[R/'library'/(out_slug+'.md')]=text
  row['outputs'].append({'slug':out_slug,'words':words,'normalized_sha256':hashlib.sha256(text.encode()).hexdigest()})
 anchor='            url: /library/zh/'+slug+'\n';assert raw.count(anchor)>=1,slug
 raw=raw.replace(anchor,anchor+'          - title: '+json.dumps('Bài nối tiếp: '+title,ensure_ascii=False)+'\n            url: /library/zh/'+new_slug+'\n')
raw=raw.replace('Bài đọc: Kỳ thi HSK 1-2 và kế hoạch học 8 tuần','Bài đọc: HSK — kiểm tra phiên bản đề và mục tiêu')
assert len(pending)==14
for p,text in pending.items():p.write_text(text,encoding='utf-8')
for row in doc['rows']:
 for out in row['outputs']:
  p=R/'library'/(out['slug']+'.md');assert p.read_text(encoding='utf-8')==pending[p]
  out['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
path.write_text(raw,encoding='utf-8')
doc.update(status='applied-original-ids-preserved',scope='Last seven originals manually reviewed;conditional dated HSK information does not choose the track framework',HSK_framework_pending=True,seeded=False,deployed=False,existing_lesson_ids_changed=False)
(E/'final-library-review.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
hsk['status']='applied-via-final-library-review';(E/'hsk-article-review.json').write_text(json.dumps(hsk,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({p.stem:len(t.split()) for p,t in pending.items()}))
