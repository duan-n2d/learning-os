"""Record manual review of the remaining214 original cards;preserve every ID."""
from pathlib import Path
import copy,hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
target=E/'card-review-remaining.json';assert not target.exists()
changes={
 'zh-hsk1-verbs':{
  '来':{'back':'đến, tới; thường hướng về người nói hoặc điểm nhìn đang được chọn (động từ). Đối chiếu 去 qù = đi về phía khác; 到 dào nhấn việc đến nơi.'},
  '认识':{'back':'quen biết người; nhận ra/biết mặt chữ, sự vật (động từ). Khác 知道 zhīdào là biết thông tin; không suy Hán Việt NHẬN THỨC thành nghĩa duy nhất hiểu biết trừu tượng.'},
  '在':{'back':'ở khi làm vị ngữ nơi chốn như 我在家; giới từ đánh dấu nơi trong 在家学习; phó từ đứng trước động từ để chỉ đang, như 在写字 zài xiě zì (đang viết chữ). Chọn chức năng theo câu.'},
  '能':{'back':'có thể/có khả năng, thường nói năng lực hoặc điều kiện cho phép; cũng dùng hỏi nhờ/cho phép tùy ngữ cảnh. 你能帮我吗？là lời nhờ, không chỉ bài kiểm tra khả năng.'},
  '可以':{'back':'có thể, được phép; ví dụ hỏi việc ngồi ở đây có được chấp nhận không. Có phần giao với 能, không phải hai từ luôn thay nhau trong mọi câu.'},
  '给':{'back':'cho, đưa (động từ) như 我给你一本书; cũng đứng trước người nhận/đối tượng như 给妈妈打电话 (gọi điện cho mẹ). Đọc gěi ở các mẫu này; cùng chữ đọc jǐ trong 供给 gōngjǐ (cung cấp).'},
  '到':{'back':'đến, tới; nhấn đến địa điểm/mốc như 八点到学校 (đến trường lúc 8 giờ). Khác 来/去 chủ yếu chọn hướng theo điểm nhìn, không thay máy móc ba từ cho nhau.'},
 },
 'zh-hsk1-people-things':{
  '我们':{'example':'我们明天一起去学校。 Wǒmen míngtiān yìqǐ qù xuéxiào. (Ngày mai chúng ta cùng đi đến trường.)'},
  '先生':{'back':'ông/ngài, thường đứng sau họ như 王先生 (ông Vương); có thể chỉ chồng trong ngữ cảnh thích hợp. Không thay mọi tiếng thầy giáo bằng 先生: mẫu phổ thông là 老师.'},
  '小姐':{'back':'cô/tiểu thư; trong ví dụ là danh xưng sau họ 李小姐 (cô Lý). Đây không phải từ dịch cho mọi nghĩa của tiếng cô; chọn cách xưng hô theo quan hệ và ngữ cảnh.'},
  '大家':{'back':'mọi người (đại từ trong 大家好); không phải người giàu/đại gia theo nghĩa Việt hiện đại dù Hán Việt là ĐẠI GIA.'},
  '名字':{'back':'tên (danh từ), như hỏi tên viết thế nào. Hán Việt DANH TỰ không đồng nghĩa thuật ngữ danh từ trong ngữ pháp; danh từ là 名词 míngcí.'},
  '东西':{'back':'đồ, đồ vật, đọc dōngxi trong ví dụ. Cùng hai chữ đọc dōngxī khi chỉ đông và tây; không dịch đồ vật thành phương hướng chỉ theo từng chữ.'},
 },
 'zh-hsk1':{
  '你好':{'back':'xin chào; reading ghi nguyên điệu nǐ hǎo, khi đọc liền theo biến điệu 3+3 thường nghe ní hǎo. Pinyin chính tả và cách ghi phát âm minh họa cần được phân biệt.'},
  '谢谢':{'han_viet':'TẠ TẠ'},
  '不':{'back':'không; nguyên điệu bù, khi đọc liền trước thanh 4 thường thành bú, như 不是 bú shì. Trong mẫu hỏi A不A có thể đọc nhẹ bu; không coi mọi vị trí đều bắt buộc biến giống nhau.'},
  '没有':{'back':'không có; phủ định việc đã xảy ra/hoàn thành, thường dịch không hoặc chưa tùy ngữ cảnh. Ví dụ 我没有钱 là không có tiền, không phải chia thì quá khứ.'},
  '会':{'back':'biết làm kỹ năng học được, như 会做菜 (biết nấu ăn); cũng diễn đạt dự đoán/khả năng sẽ xảy ra tùy câu. Không thêm 会 vào mọi câu tương lai chỉ vì tiếng Việt có sẽ.'},
  '几':{'back':'mấy; thường hỏi số lượng dự đoán không lớn, như 几口人. Không có giới hạn tuyệt đối dưới 10: 几十 jǐ shí hỏi mấy chục; 你几点… hỏi giờ theo mẫu.'},
  '很':{'back':'rất khi nhấn mức độ; trong nhiều vị ngữ tính từ không đối chiếu, 很 nối vị ngữ khá trung tính, không nhất thiết nhấn rất mạnh. Không bắt mọi tính từ trong mọi cấu trúc phải có 很.'},
  '个':{'reading':'gè','back':'lượng từ chung cho người và nhiều vật; nguyên điệu gè, thường đọc nhẹ ge sau số từ như 一个. Không thay được mọi lượng từ: sách dùng 本, cốc trà dùng 杯 trong mẫu nhập môn.'},
 },
 'zh-hsk2-1':{
  '因为':{'back':'bởi vì, giới thiệu nguyên nhân; có thể đi với 所以 để nêu kết quả, nhưng tùy câu có thể chỉ dùng một trong hai, không buộc mọi câu nguyên nhân có đủ cặp.'},
  '所以':{'back':'cho nên, vì vậy; giới thiệu kết quả. Hán Việt SỞ DĨ không có nghĩa nguyên nhân giống cách dùng sở dĩ…là vì trong tiếng Việt; xem hướng nguyên nhân → kết quả.'},
  '但是':{'example':'这件衣服很漂亮，但是太贵了。 Zhè jiàn yīfu hěn piàoliang, dànshì tài guì le. (Chiếc áo này rất đẹp nhưng đắt quá.)'},
  '还':{'back':'vẫn, còn, đọc hái như 还没来 (vẫn chưa đến); còn có nghĩa cũng/thêm tùy câu. Phân biệt cùng chữ đọc huán trong 还书 huán shū (trả sách).'},
  '知道':{'back':'biết một thông tin, như biết số điện thoại; đối chiếu 认识 rènshi (quen biết/nhận ra người hoặc sự vật). Biết một người là 认识某人, không đổi thành 知道 chỉ theo một tiếng biết.'},
  '件':{'back':'lượng từ cho một món trang phục như áo, hoặc sự việc; không mặc định là một bộ đồ đầy đủ. Một bộ dùng 套 khi cần nhấn cả bộ.','example':'这件衣服多少钱？ Zhè jiàn yīfu duōshao qián? (Chiếc áo này bao nhiêu tiền?)'},
 },
 'zh-hsk2-daily-life':{
  '口':{'back':'miệng (danh từ); trong 四口人 là lượng từ đếm thành viên gia đình, không phải dịch miệng hay mọi trường hợp người đều thay bằng 口.','example':'我家有五口人。 Wǒ jiā yǒu wǔ kǒu rén. (Nhà tôi có năm người.)'},
  '银行':{'example':'这家银行下午五点关门。 Zhè jiā yínháng xiàwǔ wǔ diǎn guān mén. (Ngân hàng này đóng cửa lúc năm giờ chiều.)'},
 }
}
rows=[];pending=[]
for deck,edits in changes.items():
 p=R/'decks'/(deck+'.yaml');raw=p.read_text(encoding='utf-8');doc=yaml.safe_load(raw);before=copy.deepcopy(doc)
 assert set(edits)<={c['front'] for c in doc['cards']}
 for c in doc['cards']:c.update(edits.get(c['front'],{}))
 blocks=re.split(r'(?m)(?=^  - front:)',raw);assert len(blocks)==len(doc['cards'])+1
 for i,(b,a) in enumerate(zip(before['cards'],doc['cards'])):
  fields=[k for k in ['back','reading','han_viet','example','tags'] if b.get(k)!=a.get(k)]
  for k in fields:
   assert k in b
   new='    '+k+': '+json.dumps(a[k],ensure_ascii=False)
   blocks[i+1],n=re.subn(r'(?m)^    '+k+r':[^\n]*$',lambda _:new,blocks[i+1]);assert n==1,(a['front'],k)
  rows.append({'deck':deck,'index':i,'front':b['front'],'id':'s_'+hashlib.sha1((deck+'\0'+b['front'].strip()).encode()).hexdigest()[:16],'before':b,'after':a,'changed_fields':fields,'review_scope':'All fields manually read;original fronts/IDs andHSK tags retained;linguistic functions and examples checked;blank unfamiliar HanViet not invented.'})
 raw=''.join(blocks);assert yaml.safe_load(raw)==doc
 pending.append((p,raw))
assert len(rows)==214
for p,raw in pending:p.write_text(raw,encoding='utf-8')
target.write_text(json.dumps({'scope':'Remaining214 original cards read individually;no framework assignment or stem migration','rows':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'reviewed':len(rows),'changed':sum(bool(r['changed_fields']) for r in rows)}))
