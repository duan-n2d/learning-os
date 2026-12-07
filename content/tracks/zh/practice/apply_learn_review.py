"""Apply the full12-lesson author review while preserving lesson/check stems and layout IDs."""
from pathlib import Path
import copy,hashlib,json,yaml
import review_learn_core,review_learn_remaining
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
TASKS={
'zh-pinyin-basics':'Tự làm: tách 去 qù (đi) thành thanh mẫu q, vần ü, thanh 4; tách 女 nǚ (nữ) thành n, ü, thanh 3. Đạt nếu nhận ra u sau q biểu diễn ü nhưng sau n phải giữ hai chấm. Viết đúng chưa chứng minh phát âm đúng; đối chiếu mẫu âm khi luyện đọc.',
'zh-tones-sandhi':'Tự làm: ghi nguyên điệu và cách đọc liền của 不来 (không đến), 不去 (không đi). Đáp: nguyên điệu bù lái / bù qù; cách đọc liền thường là bù lái / bú qù. Đạt nếu phân biệt chữ ghi trong từ điển với ký hiệu minh họa phát âm, không đổi thanh trước mọi âm sau.',
'zh-strokes-radicals':'Tự làm: viết 我 wǒ (tôi), đếm bảy nét rồi tìm móc xiên thứ năm; kiểm theo mẫu ở phần thực hành đã dẫn. Với 河 hé (sông), chỉ phần gợi nghĩa và phần gợi âm. Đáp: 氵 gợi nước, 可 kě gợi âm gần; không tự đọc 河 thành kě. Tự chấm số nét và cách dùng gợi ý riêng với độ đẹp của chữ.',
'zh-svo-shi-you':'Tự làm với vai giả định bác sĩ chưa có xe: viết hai câu giới thiệu nghề và phủ định sở hữu. Mẫu: 我是医生。我没有车。 Wǒ shì yīshēng. Wǒ méiyǒu chē. (Tôi là bác sĩ. Tôi không có xe.) Đạt nếu dùng đúng vị ngữ danh từ và 没有; có thể đổi nghề/vật theo dữ kiện của vai.',
'zh-question-forms':'Tự làm: hỏi bạn uống gì, rồi xác nhận có uống trà không. Mẫu: 你喝什么？ Nǐ hē shénme? (Bạn uống gì?) 你喝茶吗？ Nǐ hē chá ma? (Bạn uống trà không?) Câu đầu cần tên đồ uống, câu sau cần xác nhận. Đạt nếu không gắn 吗 vào câu hỏi trực tiếp uống gì và nhận ra hai mục tiêu khác nhau.',
'zh-numbers-measure':'Tự làm với giá giả định 3,50 tệ/cốc trà: gọi hai cốc, tính tổng và tiền thừa nếu đưa 10 tệ. Mẫu: 我要两杯茶。 Wǒ yào liǎng bēi chá. (Tôi lấy hai cốc trà.) Tổng 7 tệ, tiền thừa 3 tệ. Đạt nếu dùng 两杯 và phân biệt giá một cốc với số lượng, không hiểu tệ ở đây thành đồng Việt.',
'zh-zai-qu-lai':'Tự làm: nhìn một chiếc cốc cạnh quyển sách, mô tả vị trí. Mẫu: 杯子在书旁边。 Bēizi zài shū pángbiān. (Cốc ở cạnh sách.) Đổi sang giới thiệu cốc trên bàn: 桌子上有一个杯子。 Zhuōzi shang yǒu yí ge bēizi. (Trên bàn có một chiếc cốc.) Đạt nếu câu trả lời đúng việc định vị hay giới thiệu vật.',
'zh-adverbs':'Tự làm với nhóm ba người, hai người đi và một người ở lại: có thể nói 我们都不去 không? Đáp: không hợp dữ kiện. Chọn 我们不都去。 Wǒmen bù dōu qù. (Không phải tất cả chúng tôi đều đi.) Đạt nếu giải thích phạm vi phủ định thay vì chỉ học thuộc thứ tự hai chữ; câu này tự nó không nêu chính xác số người đi.',
'zh-aspect-le-guo-zai':'Tự làm: nói hôm qua không uống trà, rồi nói chưa từng uống trà. Mẫu: 我昨天没喝茶。 Wǒ zuótiān méi hē chá. (Hôm qua tôi không uống trà.) 我没喝过茶。 Wǒ méi hēguo chá. (Tôi chưa từng uống trà.) Đạt nếu không đồng nhất việc không xảy ra hôm qua với toàn bộ kinh nghiệm; câu kinh nghiệm giữ 过 khi phủ định.',
'zh-modal-verbs':'Tự làm với vai đã học bơi nhưng hôm nay hồ đóng cửa: viết hai câu để tách kỹ năng và điều kiện. Mẫu: 我会游泳。今天不能游泳。 Wǒ huì yóuyǒng. Jīntiān bù néng yóuyǒng. (Tôi biết bơi. Hôm nay không bơi được.) Đạt nếu không suy hôm nay không đi được thành chưa biết bơi; 能 cũng có cách dùng nói khả năng ở ngữ cảnh khác.',
'zh-comparisons-de':'Tự làm với chiều cao giả định tôi 162 cm, anh ấy 168 cm: chênh bao nhiêu và so sánh thế nào? Đáp: 6 cm; 他比我高六厘米。 Tā bǐ wǒ gāo liù límǐ. (Anh ấy cao hơn tôi 6 cm.) Đạt nếu giữ đúng người cao hơn và đặt chênh lệch sau tính từ; không thay 比 bằng 没有 mà giữ nguyên kết luận.',
'zh-write-message':'Tự làm bản nháp theo lịch hẹn giả định: sáng mai 9 giờ ở cổng trường, mời Tiểu Lý cùng đến thư viện và xin xác nhận. Mẫu bốn câu: 小李，你好！明天上午九点我在学校门口等你。我们一起去图书馆，好吗？你能来吗？ Xiǎo Lǐ, nǐ hǎo! Míngtiān shàngwǔ jiǔ diǎn wǒ zài xuéxiào ménkǒu děng nǐ. Wǒmen yìqǐ qù túshūguǎn, hǎo ma? Nǐ néng lái ma? (Chào Tiểu Lý! Sáng mai 9 giờ tôi đợi bạn ở cổng trường. Chúng ta cùng đi thư viện nhé? Bạn đến được không?) Tự chấm: đúng người, đủ giờ/nơi/việc, lời hỏi phù hợp. Có thể dùng cách diễn đạt khác nếu giữ đủ dữ kiện.',
}

def main():
 target=E/'learn-full-review.json';assert not target.exists()
 rows=[];pending=[]
 for p in sorted((R/'learn').glob('*.yaml')):
  slug=p.stem;raw=p.read_text(encoding='utf-8');before=yaml.safe_load(raw);after=copy.deepcopy(before)
  assert slug in TASKS
  after=review_learn_core.edit(slug,after);after=review_learn_remaining.edit(slug,after)
  after['steps'][-1]['body']=after['steps'][-1]['body'].rstrip()+'\n\n'+TASKS[slug]+'\n'
  assert all(before[k]==after[k] for k in ['id','chapter','order','level','minutes'])
  assert len(before['steps'])==len(after['steps']) and len(before['check'])==len(after['check'])
  assert [x['q'] for x in before['check']]==[x['q'] for x in after['check']]
  assert [x['answer'] for x in before['check']]==[x['answer'] for x in after['check']]
  for kind in ['nodes','edges']:assert [x['id'] for x in before['diagram'][kind]]==[x['id'] for x in after['diagram'][kind]]
  step_edits=[{'index':i,'before_title':b['title'],'after_title':a['title'],'changed_fields':[k for k in set(b)|set(a) if b.get(k)!=a.get(k)]} for i,(b,a) in enumerate(zip(before['steps'],after['steps'])) if b!=a]
  check_edits=[{'index':i,'before':b,'after':a} for i,(b,a) in enumerate(zip(before['check'],after['check'])) if b!=a]
  text=yaml.safe_dump(after,allow_unicode=True,sort_keys=False,width=110)
  assert yaml.safe_load(text)==after
  row={'slug':slug,'before':before,'after':after,'before_text':raw,'before_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'before_normalized_sha256':hashlib.sha256(raw.encode()).hexdigest(),'step_edits':step_edits,'check_edits':check_edits,'practice':TASKS[slug]}
  rows.append(row);pending.append((p,text,row))
 assert len(rows)==12 and sum(len(r['after']['steps']) for r in rows)==97
 assert sum(len(r['after']['check']) for r in rows)==36
 for p,text,row in pending:
  p.write_text(text,encoding='utf-8');row['after_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
 result={'status':'applied-source-recorded','scope':'Full manual reading of12 current learn lessons;linguistic fixes and new transfer practice;original lesson IDs/check stems/layout IDs retained','rows':rows,'HSK_framework_pending':True,'stage_metadata_unchanged':True,'seeded':False,'deployed':False}
 target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'lessons_reviewed':len(rows),'changed_steps':sum(len(r['step_edits']) for r in rows),'changed_checks':sum(len(r['check_edits']) for r in rows),'steps':97,'check_stems_preserved':36}))
if __name__=='__main__':main()
