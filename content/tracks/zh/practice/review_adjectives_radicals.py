"""Record manual review of every original adjective/radical card;preserve IDs."""
from pathlib import Path
import copy,hashlib,json,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
target=E/'card-review-adjectives-radicals.json';assert not target.exists()
changes={
 'zh-hsk1-adjectives':{
  '冷':{'han_viet':'LÃNH'},
  '错':{'han_viet':'THÁC'},
  '累':{'han_viet':'LỤY','back':'mệt, mệt mỏi (tính từ), đọc lèi trong ví dụ. Cùng chữ có âm lěi trong 累积 lěijī = tích lũy; không dùng âm/ nghĩa tích lũy thay cho mệt.'},
  '长':{'back':'dài (tính từ), đọc cháng trong ví dụ tóc dài. Cùng chữ còn đọc zhǎng trong 长大 zhǎngdà = lớn lên; chọn âm theo từ/ngữ cảnh.'},
  '颜色':{'back':'màu sắc (danh từ); Hán Việt NHAN SẮC là âm của chữ, không có nghĩa nhan sắc/vẻ đẹp của một người như cách dùng Việt hiện đại.'},
  '高兴':{'back':'vui, vui mừng (tính từ); đừng suy từ Hán Việt CAO HỨNG thành nghĩa duy nhất là có hứng làm việc gì.'},
  '好吃':{'back':'ngon (tính từ chỉ món ăn), đọc hǎochī trong ví dụ. Khác 好吃 hàochī khi 好 mang nghĩa ham/thích ăn.'},
  '非常':{'back':'rất, vô cùng (phó từ chỉ mức độ trong ví dụ); không dịch máy móc Hán Việt PHI THƯỜNG thành tài giỏi khác thường.','example':'这部电影非常好看。 Zhè bù diànyǐng fēicháng hǎokàn. (Bộ phim này vô cùng hay.)'},
  '男':{'back':'nam; thành tố chỉ giới nam trong 男孩 nánhái (bé trai), 男老师 nán lǎoshī (giáo viên nam). Khi nói người đàn ông thường dùng 男人 nánrén, không thay mọi danh từ bằng chữ 男 riêng lẻ.'},
  '女':{'back':'nữ; thành tố chỉ giới nữ trong 女老师 nǚ lǎoshī (giáo viên nữ). Khi nói người phụ nữ thường dùng 女人 nǚrén hoặc 妇女 fùnǚ tùy ngữ cảnh, không dịch mọi trường hợp thành chữ 女 riêng lẻ.'},
 },
 'zh-radicals':{
  '雨 (vũ)':{'example':'例字：雪、雷、雾、零。 Xuě, léi, wù, líng. (tuyết, sấm, sương mù, số không)','back':'bộ Vũ — gợi mưa, thời tiết ở nhiều chữ. 零 có nghĩa số không nên không suy nghĩa hiện đại của mọi chữ từ bộ. 云 giản thể không còn phần 雨, khác 雲 phồn thể.'},
  '刂 (đao)':{'example':'例字：别、到、刚、刻。 Bié, dào, gāng, kè. (đừng, đến, vừa mới, khắc)','back':'bộ Đao dạng đứng 刂 — gợi dao/cắt trong một số chữ như 刻 (khắc). 别、到、刚 vẫn có phần này nhưng nghĩa hiện đại không phải đều là cắt.'},
  '月 (nguyệt/nhục)':{'reading':'yuè / ròu','han_viet':'NGUYỆT / NHỤC','back':'phân biệt 月 yuè (trăng/tháng) với bộ 肉 ròu (thịt/cơ thể) có dạng gần 月, như phần bên trái của 脑. Không nhìn vị trí bên trái rồi kết luận mọi 月 đều là thịt.','example':'例字：月、脑。 Yuè, nǎo. (tháng/mặt trăng; não — 脑 dùng bộ 肉 dạng gần 月)'},
  '衤 (y)':{'example':'例字：裤、衬、被、袜。 Kù, chèn, bèi, wà. (quần; lót, như trong 衬衫 chènshān = áo sơ mi; chăn; tất)'},
  '目 (mục)':{'example':'例字：看、眼、睡、睛。 Kàn, yǎn, shuì, jīng. (nhìn; mắt; ngủ; thành tố trong 眼睛 yǎnjing = mắt)'},
 }
}
rows=[];meta=[];pending=[]
for deck,edits in changes.items():
 p=R/'decks'/(deck+'.yaml');raw=p.read_text(encoding='utf-8');doc=yaml.safe_load(raw);before=copy.deepcopy(doc)
 for c in doc['cards']:c.update(edits.get(c['front'],{}))
 if deck=='zh-radicals':
  doc['description']='36 thẻ bộ thủ và dạng thành phần thường gặp để nhận mặt chữ, gợi nhớ và tra từ điển. Gợi nghĩa không bảo đảm nghĩa hiện đại; thành phần nhìn thấy không luôn là bộ dùng để tra của cả chữ. Reading có thể là tên gọi của dạng bộ.'
  raw=raw.replace('description: '+json.dumps(before['description'],ensure_ascii=False),'description: '+json.dumps(doc['description'],ensure_ascii=False))
  meta.append({'deck':deck,'description_before':before['description'],'description_after':doc['description']})
 for i,(b,a) in enumerate(zip(before['cards'],doc['cards'])):
  fields=[k for k in ['back','reading','han_viet','example','tags'] if b.get(k)!=a.get(k)]
  for k in fields:
   if k in b:
    old='    '+k+': '+json.dumps(b[k],ensure_ascii=False);new='    '+k+': '+json.dumps(a[k],ensure_ascii=False)
    assert raw.count(old)==1,(a['front'],k);raw=raw.replace(old,new,1)
   else:
    anchor='  - front: '+json.dumps(b['front'],ensure_ascii=False)+'\n';assert raw.count(anchor)==1
    raw=raw.replace(anchor,anchor+'    '+k+': '+json.dumps(a[k],ensure_ascii=False)+'\n',1)
  rows.append({'deck':deck,'index':i,'front':b['front'],'id':'s_'+hashlib.sha1((deck+'\0'+b['front'].strip()).encode()).hexdigest()[:16],'before':b,'after':a,'changed_fields':fields,'review_scope':'All fields manually read;HSK tags retained pending framework decision;radical component examples do not assert historical etymology or dictionary indexing for every character.'})
 assert yaml.safe_load(raw)==doc
 pending.append((p,raw))
for p,raw in pending:p.write_text(raw,encoding='utf-8')
target.write_text(json.dumps({'scope':'29 adjective/adverb/color and36 radical original cards;fronts/IDs preserved','deck_metadata':meta,'rows':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'reviewed':len(rows),'changed':sum(bool(r['changed_fields']) for r in rows)}))
