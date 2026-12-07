"""Manual edits for sentence/question/modal/adverb lessons;no content writes on import."""
def edit(slug,d):
 s=d['steps'];q=d['check']
 if slug=='zh-svo-shi-you':
  d['learn'][2]='Dùng 是 với vị ngữ danh từ; tả tính chất theo mẫu trung tính, phân biệt câu nhấn xác nhận'
  s[0]['key']='S-V-O là một khung cơ bản; chọn thời gian, trợ từ và cấu trúc theo điều muốn nói.'
  s[1]['body']='Động từ không đổi theo ngôi: 我去 wǒ qù (tôi đi), 你去 nǐ qù (bạn đi), 他去 tā qù (anh ấy đi). 昨天我去。 Zuótiān wǒ qù. (Hôm qua tôi đi.) và 明天我去。 Míngtiān wǒ qù. (Ngày mai tôi đi.) dùng từ chỉ thời gian để đặt mốc. Không từ đó suy rằng cứ dịch đã/đang/sẽ là bỏ hết: thể, ý định và dự đoán có cách thể hiện riêng ở các bài sau.\n'
  s[3]['title']='Tả tính chất và nhấn xác nhận'
  s[3]['body']='Khi chỉ tả trung tính, dùng 我很忙。 Wǒ hěn máng. (Tôi bận.) hoặc 她很高兴。 Tā hěn gāoxìng. (Cô ấy vui.) Trong mẫu này không dịch chữ là của tiếng Việt bằng cách tự thêm 是.\nNhưng 我是很忙。 Wǒ shì hěn máng. có thể nhấn xác nhận “tôi quả là bận”, thường theo ngữ cảnh đối đáp. Không chấm mọi 是 + tính từ là sai. 很 có thể khá nhẹ trong lời tả, cũng có thể nhấn rất bằng trọng âm/ngữ cảnh.\n'
  s[3]['note']='Mẫu trung tính: 我很忙; nhấn xác nhận cần ngữ cảnh. Nhánh 很 + tính từ là một mẫu vị ngữ.'
  s[5]['body']='Ở mẫu vị ngữ danh từ, 是 phủ định bằng 不: 我不是学生。 Wǒ bú shì xuésheng. (Tôi không phải học sinh.)\nVới 有, dùng 没有: 我没有钱。 Wǒ méiyǒu qián. (Tôi không có tiền.) Không dùng 我不有钱 cho nghĩa phủ định trung tính này. Đối chiếu 我不去。 Wǒ bú qù. (Tôi không đi: ý định/thói quen) với 我没去。 Wǒ méi qù. (Tôi đã không đi: sự kiện). Không chọn từ phủ định chỉ bằng nhãn quá khứ/hiện tại.\n'
  q[0]['options'][0]='我很忙是。'
  q[0]['why']='Trong các lựa chọn, 我很忙 có mẫu tả trung tính đúng. Đã bỏ 我是很忙 khỏi phương án sai vì nó có thể nhấn xác nhận trong ngữ cảnh phù hợp.'
  q[1]['why']='Phủ định sở hữu ở mẫu này là 没有: 我没有钱。 Wǒ méiyǒu qián. (Tôi không có tiền.)'
  for e in d['diagram']['edges']:
   if e['id']=='e6':e.pop('label',None)
 elif slug=='zh-question-forms':
  d['summary']='Chọn ba mẫu trong bài: 吗, từ hỏi và chính-phản; giữ rõ thông tin muốn hỏi và ngữ cảnh của 呢.'
  s[1]['body']='Trong câu hỏi trực tiếp, đặt từ hỏi vào phần thông tin còn thiếu, không máy móc đảo mọi từ hỏi lên đầu.\n你叫什么名字？ Nǐ jiào shénme míngzi? (Bạn tên gì?) → 我叫明。 Wǒ jiào Míng. (Tôi tên Minh.)\nNếu hỏi chủ ngữ, từ hỏi ở đầu: 谁是老师？ Shéi shì lǎoshī? (Ai là giáo viên?) Đây vẫn là giữ vị trí thông tin cần hỏi.\n'
  s[3]['body']='哪 nǎ = nào: thường đi với danh từ/lượng từ theo mẫu, như 哪本书 nǎ běn shū (quyển sách nào). 你是哪国人？ Nǐ shì nǎ guó rén? (Bạn là người nước nào?) có 国 là đơn vị được hỏi, không tự thêm 个.\n哪儿 nǎr = ở đâu: 你去哪儿？ Nǐ qù nǎr? (Bạn đi đâu?) Phân biệt 哪 nǎ với 那 nà (kia).\n'
  s[4]['body']='几 thường hỏi số lượng dự đoán không lớn: 你家有几口人？ Nǐ jiā yǒu jǐ kǒu rén? (Nhà bạn có mấy người?) Với người có 口; với đơn vị thời gian có 几天 jǐ tiān (mấy ngày). Không có giới hạn tuyệt đối dưới 10: 几十 jǐ shí (mấy chục).\n多少 không bắt buộc số lớn: 这个多少钱？ Zhège duōshao qián? (Cái này bao nhiêu tiền?) hỏi được cả món rẻ. Mẫu có thể đứng trực tiếp trước danh từ, không phải cấm mọi lượng từ.\n'
  s[6]['body']='Hỏi chính-phản cơ bản: 你是不是学生？ Nǐ shì bu shì xuésheng? (Bạn có phải học sinh không?) hoặc 你去不去？ Nǐ qù bu qù? (Bạn đi không?) Không thêm 吗 vào chính mẫu này.\nNếu hỏi nơi đến, dùng 你去哪儿？ Nǐ qù nǎr? (Bạn đi đâu?) Câu bao ngoài lại có thể dùng 吗: 你知道他去哪儿吗？ Nǐ zhīdào tā qù nǎr ma? (Bạn biết anh ấy đi đâu không?) Từ hỏi nằm trong phần được hỏi về thông tin, 吗 hỏi có biết hay không.\n'
  q[0]['options'][2]='你学生是吗是？'
  q[0]['why']='Trong các lựa chọn của bài, câu thứ ba đảo/lặp 是 sai cấu trúc. Hai mẫu cơ bản 你是学生吗 và 你是不是学生 đều dùng được; không chồng 吗 lên mẫu chính-phản trung tính.'
  q[1]['options'][1]='你去儿哪？'
  q[1]['why']='你去哪儿 giữ vị trí nơi đến: 你去学校 → 你去哪儿. Đã bỏ 你哪儿去 khỏi phương án sai vì có thể gặp trong hội thoại; bài chọn mẫu trung tính rõ ràng.'
  q[2]['why']='Ở mẫu hỏi số thành viên gia đình, 几口人 dùng 几 + 口. 多少 cũng hỏi số lượng, không bị giới hạn chỉ số lớn hoặc giá tiền, và không bắt buộc bỏ mọi lượng từ.'
  for n in d['diagram']['nodes']:
   if n['id']=='na':n['label']='哪 / 哪儿'
 elif slug=='zh-modal-verbs':
  d['learn'][3]='Phạm vi phủ định trước năng nguyện và sau năng nguyện; mức độ với 很想'
  s[0]['body']='Mẫu khẳng định: chủ ngữ + năng nguyện + động từ chính + tân ngữ. 我想喝水。 Wǒ xiǎng hē shuǐ. (Tôi muốn uống nước.) Phủ định năng nguyện thường có 不 trước nó: 我不想去。 Wǒ bù xiǎng qù. (Tôi không muốn đi.)\nVị trí 不 còn đổi phạm vi: 我可以不去。 Wǒ kěyǐ bú qù. (Tôi được phép không đi.) khác 我不可以去。 Wǒ bù kěyǐ qù. (Tôi không được phép đi.) Không chèn 了 vào năng nguyện như đuôi chia thì; xem cả cấu trúc và chức năng đang dùng.\n'
  s[0]['key']='Năng nguyện đứng trước phần hành động; vị trí phủ định quyết định ý.'
  s[1]['body']='想 xiǎng + động từ thường nêu muốn làm: 我想去北京。 Wǒ xiǎng qù Běijīng. (Tôi muốn đi Bắc Kinh.)\nỞ nghĩa động từ nhớ, có 我想家。 Wǒ xiǎng jiā. (Tôi nhớ nhà.) Thêm 很: 我很想去。 Wǒ hěn xiǎng qù. (Tôi rất muốn đi.) Không coi mọi chữ 想 là cùng một chức năng chỉ vì hình chữ giống nhau.\n'
  s[2]['body']='要 yào có thể nêu muốn lấy/cần một vật: 我要一杯咖啡。 Wǒ yào yì bēi kāfēi. (Tôi lấy một cốc cà phê.) Hoặc nêu dự định: 我要去北京。 Wǒ yào qù Běijīng. (Tôi định đi Bắc Kinh.)\nVới ý không muốn làm, 不想 là mẫu rõ: 我不想去。 Wǒ bù xiǎng qù. (Tôi không muốn đi.) 不要 có thể là lời đừng: 你不要去。 Nǐ bú yào qù. (Bạn đừng đi.) Nhưng còn dùng từ chối lựa chọn: 我不要咖啡，要茶。 Wǒ bú yào kāfēi, yào chá. (Tôi không lấy cà phê, lấy trà.) Không dịch mọi 不要 thành một lệnh cấm.\n'
  s[3]['body']='会 huì thường nêu kỹ năng học được: 我会说汉语。 Wǒ huì shuō Hànyǔ. (Tôi biết nói tiếng Trung.) 他会游泳。 Tā huì yóuyǒng. (Anh ấy biết bơi.) Phủ định: 我不会做饭。 Wǒ bú huì zuò fàn. (Tôi không biết nấu ăn.)\n会 còn dùng dự đoán, như 明天会下雨。 Míngtiān huì xià yǔ. (Ngày mai sẽ mưa, theo dự đoán trong ví dụ.) Không thêm 会 vào mọi câu tương lai chỉ vì có chữ sẽ trong bản dịch.\n'
  s[6]['body']='Tiếng Việt có cả biết làm, làm được, được phép; đừng gom tất cả thành một tiếng có thể rồi chọn từ máy móc.\n我会游泳。 Wǒ huì yóuyǒng. (Tôi biết bơi.) 我今天不能游泳。 Wǒ jīntiān bù néng yóuyǒng. (Hôm nay tôi không bơi được.)\n会 thường làm rõ kỹ năng học được; 能 còn có thể nói năng lực, không chỉ hoàn cảnh nhất thời. 能/可以 giao nhau khi hỏi nhờ hoặc xin phép; chọn theo ý và ngữ cảnh, không gán một tiếng Việt duy nhất cho mỗi từ.\n'
  s[7]['body']='你会不会说汉语？ Nǐ huì bu huì shuō Hànyǔ? (Bạn biết nói tiếng Trung không?) 你想不想去？ Nǐ xiǎng bu xiǎng qù? (Bạn có muốn đi không?)\nNhắc ý thường gặp: 想 muốn, 要 muốn/cần/dự định, 会 kỹ năng hoặc dự đoán, 能 khả năng/điều kiện, 可以 cho phép/khả thi. Có giao nhau, cần xem điều đang hỏi.\n'
  q[0]['options']=['我想去不。','我不想去。','我去想不。','我想去想不。']
  q[0]['why']='我不想去 diễn đạt rõ không muốn làm hành động đi. Đã bỏ 我不要去 và 我想不去 khỏi phương án sai vì có thể dùng theo ngữ cảnh từ chối hoặc ý định không đi; 不要 không chỉ một nghĩa đừng.'
  q[1]['options']=['我会汉语说。','我会说汉语。','我说汉语会。','我明天要说汉语。']
  q[1]['why']='我会说汉语 là mẫu rõ cho kỹ năng nói đã học. Không dùng 我能说汉语 làm phương án sai tuyệt đối: 能 cũng biểu đạt khả năng. Câu cuối nêu dự định ngày mai, khác ý biết nói.'
  for n in d['diagram']['nodes']:
   if n['id']=='yao':n['label']='要 muốn / cần'
 elif slug=='zh-adverbs':
  d['summary']='Dùng 很, 也, 都 và phủ định theo phạm vi nghĩa; phân biệt lời tả trung tính với nhấn mức độ và 都不 với 不都.'
  d['learn'][0]='Vị trí thường gặp của các phó từ trong bài, theo thành phần chúng bổ nghĩa'
  s[0]['body']='Với các mẫu đang luyện, phó từ thường đứng trong phần trước vị ngữ, sau chủ ngữ; vị trí chính xác còn theo chức năng và phạm vi nghĩa. 我很忙。 Wǒ hěn máng. (Tôi rất bận hoặc tôi bận, tùy trọng âm/ngữ cảnh.) 他也是学生。 Tā yě shì xuésheng. (Anh ấy cũng là học sinh.) Không dùng khung này làm bảng thứ tự của mọi phó từ tiếng Trung.\n'
  s[1]['body']='Trong lời tả trung tính, 很 trước tính từ có thể khá nhẹ: 她很高。 Tā hěn gāo. (Cô ấy cao.) 很 cũng có thể nhấn rất nếu có trọng âm/ngữ cảnh; không phải mất nghĩa trong mọi câu.\nCó thể dùng 非常 fēicháng (rất) hoặc mẫu cảm thán 太…了: 太好了！ Tài hǎo le! (Tuyệt quá!) Chọn theo sắc thái, không bắt thay 很 mới được nhấn mạnh.\n'
  s[2]['title']='Có cần 很 trong mọi câu tính từ?'
  s[2]['body']='Khi chỉ tả không đối chiếu, mẫu 她很高。 Tā hěn gāo. (Cô ấy cao.) là cách luyện thuận tiện. Nhưng đáp 谁高？ Shéi gāo? (Ai cao?) bằng 她高。 Tā gāo. (Cô ấy cao.) có thể hợp ngữ cảnh; không chấm mọi câu thiếu 很 là sai.\nTương tự, trong câu hỏi hoặc phủ định, có 你忙吗？ Nǐ máng ma? (Bạn bận không?) và 我不忙。 Wǒ bù máng. (Tôi không bận.)\n'
  s[4]['body']='Khi phối hợp ý cũng và đều trong mẫu này, học 我们也都是越南人。 Wǒmen yě dōu shì Yuènán rén. (Chúng tôi cũng đều là người Việt Nam.)\nNếu cùng mô tả tính chất: 他们也都很好。 Tāmen yě dōu hěn hǎo. (Họ cũng đều tốt/khỏe.) Đây là một cách phối hợp theo phạm vi đang nói, không lệnh ghép mọi phó từ thành một hàng cố định.\n'
  s[5]['title']='不: thói quen, ý muốn hoặc tính chất'
  s[5]['body']='我不去。 Wǒ bú qù. (Tôi không đi.) 她不高。 Tā bù gāo. (Cô ấy không cao.) 不 thường dùng nói ý muốn, thói quen hoặc tính chất.\nCó mốc quá khứ vẫn có thể dùng 不: 昨天我不想去。 Zuótiān wǒ bù xiǎng qù. (Hôm qua tôi không muốn đi.) Vì vậy không học 不 = hiện tại, 没 = quá khứ như hai dấu chia thì.\n'
  s[6]['body']='没(有) dùng phủ định có/sở hữu hoặc việc chưa/không xảy ra tại mốc đang xét: 我昨天没去。 Wǒ zuótiān méi qù. (Hôm qua tôi không đi.) 我没有书。 Wǒ méiyǒu shū. (Tôi không có sách.)\nSo 我不去。 Wǒ bú qù. (Tôi không đi, nêu ý định/thói quen.) với 我没去。 Wǒ méi qù. (Tôi đã không đi, nêu sự kiện.) Không dùng 我没是学生 cho phủ định nhận dạng trung tính; dùng 我不是学生。 Wǒ bú shì xuésheng. (Tôi không phải học sinh.)\n'
  s[7]['note']='Luồng vẽ mẫu 都不; đổi sang 不都 làm phạm vi nghĩa khác.'
  q[0]['why']='Trong mẫu phối hợp ý cũng + đều của bài, dùng 我们也都是学生. Không lấy mẫu này làm thứ tự bắt buộc cho mọi loại phó từ và mọi phạm vi nghĩa.'
  q[1]['options'][0]='我昨天去了不。'
  q[1]['why']='我昨天没去 báo sự kiện đã không xảy ra. Đã bỏ 我昨天不去 khỏi phương án sai: nó có thể nêu ý định không đi ở mốc quá khứ trong ngữ cảnh; không chọn 不/没 chỉ bằng mốc ngày.'
 return d
