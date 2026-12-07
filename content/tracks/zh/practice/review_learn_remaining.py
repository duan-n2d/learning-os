"""Manual edits to pronunciation,characters,numbers,location,aspect and writing lessons."""
def edit(slug,d):
 s=d['steps'];q=d['check']
 if slug=='zh-pinyin-basics':
  d['summary']='Tách âm tiết, nhận âm tiết không có thanh mẫu; phân biệt bật hơi, nhóm âm và cách viết ü qua ví dụ có nghĩa.'
  d['learn'][0]='Thanh mẫu khi có, vận mẫu và thanh điệu/khinh thanh; sơ đồ minh họa âm tiết mā'
  s[0]['key']='Sơ đồ minh họa mā; âm tiết như ài không có mảnh thanh mẫu.'
  s[1]['title']='Bảng 21 thanh mẫu phụ âm'
  s[1]['body']='Bảng trong bài gồm 21 thanh mẫu phụ âm: b p m f / d t n l / g k h / j q x / zh ch sh r / z c s. Không cộng y/w vào bảng này; chúng tham gia chính tả của âm tiết không thanh mẫu. Ví dụ 妈妈 māma (mẹ), 你 nǐ (bạn), 好 hǎo (tốt). Các chữ Latin giống nhau không bảo đảm phát âm như tiếng Việt.\n'
  s[2]['body']='Trong các cặp b/p, d/t, g/k, j/q, zh/ch, z/c, âm thứ hai bật hơi, âm thứ nhất không bật hơi. b/d/g ở đây không đơn giản là b/đ/g hữu thanh của tiếng Việt.\nĐọc 怕 pà (sợ) và 八 bā (tám) trước giấy nhẹ để cảm nhận luồng hơi tương đối; giấy rung không phải phép chấm phát âm chuẩn. Với cặp khác, nghe 大 dà (to) / 他 tā (anh ấy), rồi đối chiếu cách nhả hơi.\n'
  s[3]['body']='zh/ch/sh/r thường được gọi là nhóm uốn lưỡi: đầu lưỡi lùi về vùng sau lợi. Không ép kín cho mọi âm: sh/r có cách tạo âm khác zh/ch.\n中 zhōng (giữa), 吃 chī (ăn), 是 shì (là), 热 rè (nóng). So 四 sì (bốn) với 是 shì (là), nghe và so vị trí/cách xát; không thay cả nhóm bằng một chữ tr/ch/s/r Việt rồi coi là tương đương.\n'
  s[4]['body']='j/q/x đi với các vần bắt đầu bằng i hoặc ü trong hệ đang học. Phần trước lưỡi gần ngạc cứng; x có khe xát, j/q có đoạn tắc rồi xát. Môi phụ thuộc vần sau, không luôn dẹt nếu là ü.\n九 jiǔ (chín), 七 qī (bảy), 谢谢 xièxie (cảm ơn), 去 qù (đi). q bật hơi khác j; chữ q pinyin không đọc theo tên chữ q tiếng Việt.\n'
  q[2]['why']='Riêng mā gồm m + a + thanh 1. Có âm tiết không thanh mẫu như ài. Đổi thanh có thể đổi nghĩa hoặc làm khó hiểu: mā 妈 (mẹ), mǎ 马 (ngựa); không suy mọi cách đổi thanh đều thành một từ có nghĩa.'
 elif slug=='zh-tones-sandhi':
  s[0]['key']='Đổi thanh có thể đổi nghĩa hoặc làm người nghe khó hiểu.'
  s[4]['body']='Khi hai thanh 3 được đọc liền trong cùng nhóm nhịp, thanh đầu thường đọc như thanh 2: 你好 viết nǐ hǎo, đọc liền thường nghe ní hǎo; 很好 viết hěn hǎo, đọc hén hǎo.\nChính tả pinyin thường giữ dấu gốc. Không mở rộng máy móc thành quy tắc đổi mọi thanh 3 trong cả câu: chỗ ngắt và cách nhóm còn ảnh hưởng chuỗi dài. Bài [thanh điệu](/library/zh/tones-and-tone-change) giải thích thêm.\n'
  q[0]['why']='Ở cách đọc liền bình thường của 你好 trong bài, thanh 3 đầu đọc như thanh 2; pinyin nguyên điệu vẫn là nǐ hǎo. Đây là chọn cách minh họa phát âm, không sửa chính tả từ điển thành thanh mới.'
  q[1]['why']='Đáp án minh họa cách đọc liền: bú shì và yí ge. 个 có nguyên điệu gè nhưng thường đọc nhẹ trong một cái; chính tả nguyên điệu và cách ghi phát âm luyện tập không cùng mục đích.'
 elif slug=='zh-strokes-radicals':
  d['summary']='Nhận nét và thứ tự nét theo mẫu; dùng thành phần gợi nghĩa/gợi âm như giả thuyết rồi tra lại, không đoán chắc cách đọc chữ lạ.'
  s[1]['body']='Trên trước dưới và trái trước phải là các quy tắc thường gặp, không đủ để tự suy mọi chữ. 三 sān (ba): ba nét ngang từ trên xuống; 好 hǎo (tốt): phần 女 trước phần 子.\nDùng mẫu thứ tự nét để đối chiếu chữ cụ thể; một hình chữ gõ không cho biết bạn đã đi đúng đường bút.\n'
  s[2]['body']='十 shí (mười): ngang rồi sổ. 人 rén (người): phẩy trước, mác sau. 小 xiǎo (nhỏ): sổ móc giữa trước, rồi chấm trái và chấm phải; đừng bỏ phần móc khi viết theo mẫu.\nĐây là ví dụ cụ thể, không lệnh áp cùng thứ tự giữa-trái-phải cho mọi chữ.\n'
  s[4]['body']='Nhiều chữ có thành phần lặp lại: 好 hǎo (tốt) nhìn theo dạng hiện tại gồm 女 + 子; 明 míng (sáng) gồm 日 + 月. Cách tách để nhớ không tự chứng minh lịch sử hình thành chữ.\nPhân biệt mọi bộ phận nhìn thấy với bộ dùng để tra một chữ trong hệ từ điển. Có thể tra bằng bộ, pinyin hoặc nhận dạng viết tay tùy công cụ; không phải ứng dụng nào cũng bắt đầu từ bộ thủ.\n'
  s[5]['body']='Thành phần gợi nghĩa có thể giúp nhớ, không xác định chắc nghĩa hiện đại của mọi chữ.\n- 氵: 河 hé (sông), 洗 xǐ (rửa).\n- 亻: 你 nǐ (bạn), 他 tā (anh ấy), 休 xiū (nghỉ).\n- 口: 吃 chī (ăn), 喝 hē (uống), 吗 ma (trợ từ hỏi).\n- 讠: 说 shuō (nói), 请 qǐng (mời), 谢 xiè (cảm ơn).\n- 女: 妈 mā (mẹ), 她 tā (cô ấy).\nHọc cả từ và ví dụ; gợi ý không thay tra nghĩa.\n'
  s[7]['body']='Với 请 qǐng (xin/mời), 讠 gợi liên quan lời nói và 青 qīng gợi âm; thanh vẫn khác. Xem rồi tra, không coi phần còn lại trong mọi chữ đều chắc chắn là phần âm.\nÔn [cấu tạo chữ](/library/zh/how-characters-work) và [thứ tự nét](/library/zh/stroke-order-rules). 我 wǒ (tôi) có bảy nét; [phần thực hành](/library/zh/stroke-exceptions-and-practice) chỉ rõ nét móc xiên thứ năm, không bỏ nó khỏi danh sách.\n'
 elif slug=='zh-numbers-measure':
  d['summary']='Đọc số, giá và lịch; chọn lượng từ theo cụm, phân biệt thời điểm với thời lượng và không đổi mọi 二 thành 两.'
  s[1]['body']='Với đồ vật/người theo các cụm trong bài: 三个人 sān ge rén (ba người), 一本书 yì běn shū (một quyển sách), 两杯茶 liǎng bēi chá (hai cốc trà).\nKhông tự thêm 个 sau mọi số: 三年 sān nián (ba năm), 两天 liǎng tiān (hai ngày) dùng trực tiếp đơn vị. Học cả cụm; mẹo cái/con/quyển Việt chỉ gợi ý.\n'
  s[1]['key']='Chọn lượng từ/đơn vị theo cụm, không tự thêm 个 cho mọi danh từ.'
  s[2]['body']='Với hai người/hai quyển sách, ưu tiên 两个人 liǎng ge rén, 两本书 liǎng běn shū. Khi đếm dùng 二 èr; số ghép 12 là 十二 shí èr, 22 là 二十二 èr shí èr; số thứ tự có 第二 dì èr (thứ hai). Không đổi mọi 二 trong số ghép thành 两.\n'
  s[2]['note']='Ở mẫu hai người/hai quyển sách, 两 đứng trước lượng từ; không đổi mọi 二 thành 两.'
  s[3]['body']='个 ge (nhiều người/vật), 本 běn (sách), 杯 bēi (cốc), 张 zhāng (giấy/vé), 只 zhī (nhiều loài động vật, không chỉ con nhỏ), 件 jiàn (món trang phục/sự việc), 口 kǒu (người trong gia đình), 条 tiáo (nhiều vật dài). Hình dạng chỉ gợi nhớ, không tự quyết định mọi cụm.\n这个 zhè ge (cái này), 那本书 nà běn shū (quyển sách kia), 几个人 jǐ ge rén (mấy người). Đối chiếu [lượng từ](/library/zh/measure-words).\n'
  s[4]['body']='Năm → tháng → ngày: 二〇二六年十一月二十九号 èr líng èr liù nián shí yī yuè èr shí jiǔ hào (29/11/2026, ví dụ giả định). Năm đọc từng chữ số.\n今天几月几号？ Jīntiān jǐ yuè jǐ hào? (Hôm nay ngày mấy tháng mấy?) 今天星期几？ Jīntiān xīngqī jǐ? (Hôm nay thứ mấy?) 星期一 xīngqīyī là thứ Hai, 星期天 xīngqītiān là Chủ nhật. Phân biệt 一月 yī yuè (tháng Một) với 一个月 yí ge yuè (một tháng thời lượng).\n'
  s[5]['body']='现在三点。 Xiànzài sān diǎn. (Bây giờ 3 giờ.) 三点十分 sān diǎn shí fēn = 3:10; 三点一刻 sān diǎn yí kè = 3:15; 三点半 sān diǎn bàn = 3:30.\nTrong mẫu này ưu tiên 两点 liǎng diǎn cho 2 giờ, không suy mọi 二点 đều bất khả trong mọi cách dùng. 差五分三点 chà wǔ fēn sān diǎn = 2:55 (3 giờ kém 5). 八点五分 bā diǎn wǔ fēn hoặc 八点零五分 bā diǎn líng wǔ fēn đều diễn đạt 8:05; dạng sau đọc rõ hàng phút.\n'
  s[6]['title']='Thời điểm khác thời lượng'
  s[6]['body']='Khi báo lúc nào hành động diễn ra, đặt thời điểm đầu câu hoặc trước vị ngữ trong mẫu trung tính: 我明天去学校。 Wǒ míngtiān qù xuéxiào. (Mai tôi đi học.) 明天我去学校。 Míngtiān wǒ qù xuéxiào. cũng dùng được.\n我七点起床。 Wǒ qī diǎn qǐchuáng. (Tôi dậy lúc 7 giờ.) Khác 我学了一个小时。 Wǒ xué le yí ge xiǎoshí. (Tôi đã học một tiếng.) Cụm sau là thời lượng, không máy móc đưa mọi cụm thời gian vào cùng vị trí.\n'
  s[7]['body']='Trong giá nhân dân tệ của ví dụ: 块 kuài là cách gọi khẩu ngữ của 元 yuán; 毛 máo tương ứng 角 jiǎo (0,1 tệ). 五块 wǔ kuài = 5 tệ; 三块五 sān kuài wǔ = 3,50 tệ.\n这个多少钱？ Zhège duōshao qián? (Cái này bao nhiêu tiền?) 这个三十块。 Zhège sān shí kuài. (Cái này 30 tệ.) Không hiểu chữ đồng ở đây thành tiền Việt. Luyện tính ở [giá tiền](/library/zh/money-shopping-and-practice), giờ ở [lịch hẹn](/library/zh/dates-schedules-and-practice).\n'
  for e in d['diagram']['edges']:
   if e['id']=='e3':e.pop('label',None)
 elif slug=='zh-zai-qu-lai':
  d['summary']='Nêu vị trí, nơi diễn ra hành động và nơi đến; phân biệt mẫu 在 trước động từ với những vị trí theo động từ như 住在.'
  s[0]['key']='Mẫu nơi diễn ra hành động: thời điểm + 在 nơi + động từ; không áp cho mọi loại nơi.'
  s[2]['body']='Với nơi diễn ra việc học/ăn trong mẫu này: 我在学校学习汉语。 Wǒ zài xuéxiào xuéxí Hànyǔ. (Tôi học tiếng Trung ở trường.) 我在家吃饭。 Wǒ zài jiā chī fàn. (Tôi ăn cơm ở nhà.)\nKhông suy thành cấm mọi nơi sau động từ: 我住在河内。 Wǒ zhù zài Hénèi. (Tôi sống ở Hà Nội.) 住在 + nơi là mẫu khác. Chọn theo động từ và vai trò của nơi, không chỉ theo thứ tự bản dịch Việt.\n'
  s[3]['body']='去 qù và 来 lái có thể nhận trực tiếp nơi: 我去学校。 Wǒ qù xuéxiào. (Tôi đi đến trường.) 他来我家。 Tā lái wǒ jiā. (Anh ấy đến nhà tôi.) 来/去 phụ thuộc hướng theo điểm nhìn.\nKhông chèn 在 thành 我去在学校 trong mẫu đến trường này. Không từ đó cấm mọi 去到 trong mọi ngữ cảnh. Nêu mục đích: 我去吃饭。 Wǒ qù chī fàn. (Tôi đi ăn cơm.)\n'
  s[6]['body']='Khi định vị một vật đang nói tới: 书在桌子上。 Shū zài zhuōzi shang. (Quyển sách ở trên bàn.) Khi giới thiệu có vật tại một nơi: 桌子上有一本书。 Zhuōzi shang yǒu yì běn shū. (Trên bàn có một quyển sách.)\nHỏi chỗ ngồi: 这儿有人吗？ Zhèr yǒu rén ma? (Ở đây có người không?) Đây là hai chức năng thông tin thường gặp, không chia mọi danh từ thành xác định thì luôn 在, chưa xác định thì luôn 有.\n'
  q[0]['options'][0]='我在学习学校汉语在。'
  q[0]['options'][2]='我学校在汉语学在。'
  q[0]['why']='我在学校学习汉语 là mẫu rõ cho nơi diễn ra việc học. Không suy mọi địa điểm phải trước động từ; 住在河内 là mẫu vị trí khác.'
  q[2]['why']='Khi giới thiệu một quyển sách tại nơi đã nêu, dùng 桌子上有一本书. 书在桌子上 định vị quyển sách đang được nói tới; phân biệt chức năng câu, không xem đó là luật tuyệt đối cho mọi danh từ.'
 elif slug=='zh-aspect-le-guo-zai':
  d['summary']='Chọn cách kể sự kiện, kinh nghiệm hoặc tiến hành theo ngữ cảnh; phân biệt 了 sau động từ với 了 báo tình huống mới.'
  s[0]['body']='Động từ không đổi theo ngôi như cách chia động từ ở một số ngôn ngữ. Thời gian và cách nhìn sự việc có thể được thể hiện bằng mốc thời gian, 了/过/在 hoặc ngữ cảnh; không phải câu nào cũng phải thêm một dấu.\n了 không là bản dịch tự động của đã, cũng không bảo đảm mọi việc đã làm xong. 过 ở chức năng đang học nói từng trải qua, 在 đánh dấu tiến hành.\n'
  s[1]['title']='了 sau động từ: một sự kiện/lượt hành động'
  s[1]['body']='我买了一本书。 Wǒ mǎi le yì běn shū. (Tôi đã mua một quyển sách.) 他喝了两杯咖啡。 Tā hē le liǎng bēi kāfēi. (Anh ấy đã uống hai cốc cà phê.)\nSố lượng giúp nêu rõ lượt sự kiện, không là công tắc bắt thêm 了: 我每天看两本书。 Wǒ měi tiān kàn liǎng běn shū. (Mỗi ngày tôi đọc hai quyển sách.) là thói quen, không tự thêm 了 chỉ vì có hai quyển.\n'
  s[2]['body']='下雨了。 Xià yǔ le. (Mưa rồi.) báo tình huống mới. 我有手机了。 Wǒ yǒu shǒujī le. (Tôi có điện thoại rồi, trước chưa có.)\n我吃饭了。 Wǒ chī fàn le. có thể là tôi ăn cơm rồi hoặc tôi ăn cơm đây, tùy lời đối đáp. Riêng 了 cuối câu chưa đủ quyết định thời điểm và bản dịch; cần xem tình huống đang thay đổi thế nào.\n'
  s[3]['body']='Mốc quá khứ không tự buộc 了: 昨天我很忙。 Zuótiān wǒ hěn máng. (Hôm qua tôi bận.) 我以前每天喝茶。 Wǒ yǐqián měi tiān hē chá. (Trước đây ngày nào tôi cũng uống trà.)\nCũng không cấm 了 trong mọi câu tương lai: 我吃了饭就去。 Wǒ chī le fàn jiù qù. (Ăn cơm xong tôi sẽ đi.) 了 nêu sự kiện phải đạt trước lượt sau, không tự đặt toàn câu vào quá khứ.\n'
  s[4]['title']='没 phủ định sự kiện; phân biệt 了 cuối câu'
  s[4]['body']='我昨天没吃饭。 Wǒ zuótiān méi chī fàn. (Hôm qua tôi không ăn cơm.) Trong mẫu phủ định sự kiện này, bỏ 了 sau động từ, không dùng 我没吃了饭.\nNhưng 我没钱了。 Wǒ méi qián le. (Tôi hết tiền rồi.) vẫn dùng 了 cuối câu báo thay đổi. Đừng biến quy tắc bỏ 了 sau động từ thành cấm mọi câu có cả 没 và 了.\n'
  s[6]['body']='他在看书。 Tā zài kàn shū. (Anh ấy đang đọc sách.) 我正在吃饭呢。 Wǒ zhèngzài chī fàn ne. (Tôi đang ăn cơm đấy.) 呢 có thể góp sắc thái và ngữ cảnh, không bắt buộc trong mọi câu đang.\nMốc đang xét cũng có thể là quá khứ: 昨天八点我正在看书。 Zuótiān bā diǎn wǒ zhèngzài kàn shū. (Tám giờ hôm qua tôi đang đọc sách.) Phân biệt 在家 zài jiā (ở nhà) với 在看书 zài kàn shū (đang đọc sách); xem cả cụm, không chỉ một chữ đứng kế bên.\n'
  s[7]['body']='我看了这部电影。 Wǒ kàn le zhè bù diànyǐng. (Tôi đã xem bộ phim này: kể một sự kiện.) 我看过这部电影。 Wǒ kànguo zhè bù diànyǐng. (Tôi từng xem bộ phim này: kinh nghiệm.) 我在看电影。 Wǒ zài kàn diànyǐng. (Tôi đang xem phim.)\nKhông suy làm xong toàn bộ phim chỉ từ 了 trong mọi ngữ cảnh; muốn nói rõ hết phim có 看完 kàn wán (xem xong).\n'
  s[8]['body']='Tự xác định đang kể sự kiện, báo thay đổi, kể kinh nghiệm hay nói hành động đang diễn ra. Thói quen/trạng thái không tự cần 了; có ngữ cảnh thay đổi thì tính từ vẫn có thể đi với 了. Xem [了](/library/zh/le-particle), [phủ định và ngữ cảnh](/library/zh/le-negation-and-context) và [过](/library/zh/guo-experience).\n'
  q[0]['options']=['我买了一本书。（kể một sự kiện mua sách）','昨天我很忙。（tả trạng thái hôm qua）','下雨了。（báo tình huống mưa）','我有手机了。（báo mới có điện thoại）']
  q[0]['why']='Câu tả trạng thái cụ thể 昨天我很忙 không cần tự thêm 了. Ba câu mẫu khác đang minh họa việc dùng 了, không có nghĩa mọi bản dịch Việt chứa rồi đều bắt buộc cùng một cấu trúc.'
  q[2]['options'][0]='他不看书。'
  for n in d['diagram']['nodes']:
   if n['id']=='done':n['label']='sự kiện / đổi'
  for e in d['diagram']['edges']:
   if e['id']=='e8':e['label']='bỏ 了 sau V'
 elif slug=='zh-comparisons-de':
  s[1]['body']='Trong mẫu A 比 B + tính từ trực tiếp, không tự chèn 很 như ở lời tả trung tính: tránh 他比我很高. Có thể nhấn phần hơn bằng 更/还: 他比我更高。 Tā bǐ wǒ gèng gāo. (Anh ấy còn cao hơn tôi.) Không coi 更 và 很 là hai từ thay nhau trong mọi cấu trúc.\n'
  s[3]['body']='他没有我高。 Tā méiyǒu wǒ gāo. (Anh ấy không cao bằng tôi.) nói không đạt chiều cao của tôi. Khác 他不比我高。 Tā bù bǐ wǒ gāo. (Anh ấy không cao hơn tôi.) bác ý hơn; theo ngữ cảnh có thể bằng hoặc thấp hơn.\nKhông đổi 比 thành 没有 rồi giữ nguyên kết luận; sơ đồ chỉ gợi các mẫu so sánh, phải đọc mẫu đầy đủ trong bước.\n'
  s[5]['body']='V + 得 + (很) + tính từ đánh giá hành động: 他说得很好。 Tā shuō de hěn hǎo. (Anh ấy nói rất giỏi.) 我跑得不快。 Wǒ pǎo de bú kuài. (Tôi chạy không nhanh.)\n不 ở câu sau phủ định tốc độ. Vị trí phủ định khác có thể đổi ý thành không làm hành động; không dùng một vị trí cho mọi loại phủ định.\n'
  s[6]['body']='Khi có tân ngữ, một cách thông dụng là lặp động từ: 他说汉语说得很好。 Tā shuō Hànyǔ shuō de hěn hǎo. (Anh ấy nói tiếng Trung rất giỏi.)\nCũng có 他汉语说得很好。 Tā Hànyǔ shuō de hěn hǎo. hoặc 汉语他说得很好。 Hànyǔ tā shuō de hěn hǎo. với phần đang nói đến được nêu trước. Không bắt lặp V trong mọi câu có tân ngữ. Ôn [的/得/地](/library/zh/de-structural-particles).\n'
  q[0]['why']='Trong mẫu so sánh trực tiếp đang luyện, 他比我更高 dùng đúng 更 trước tính từ. Không tự chèn 很 vào chỗ đó như lời tả không so sánh.'
  q[2]['why']='Phương án đúng dùng V + O + V + 得 để đánh giá cách nói tiếng Trung. Đây là một cách xử lý; có thể nêu 汉语 trước phần vị ngữ, không bắt lặp động từ trong mọi trường hợp.'
  for e in d['diagram']['edges']:
   if e['id'] in ['e6','e7']:e['label']='mẫu khác'
 elif slug=='zh-write-message':
  s[1]['body']='Gọi tên rồi chào: 小王，你好！ Xiǎo Wáng, nǐ hǎo! (Chào Tiểu Vương!) 小 + họ có thể là cách gọi thân mật, nhưng còn theo quan hệ và sự chấp nhận của người được gọi, không chỉ tuổi.\nVới thầy cô có thể dùng 王老师，您好！ Wáng lǎoshī, nín hǎo! (Em chào thầy/cô Vương!) Chọn xưng hô theo tình huống, không coi 您 chỉ dành cho một nhóm tuổi.\n'
  s[2]['body']='Với lời hẹn trung tính, nêu thời điểm đầu câu hoặc trước vị ngữ: 明天下午三点我在学校门口等你。 Míngtiān xiàwǔ sān diǎn wǒ zài xuéxiào ménkǒu děng nǐ. (Chiều mai 3 giờ tôi đợi bạn ở cổng trường.) Không biến mẫu này thành cấm mọi cách đặt nơi chốn/chủ đề lên đầu.\n'
  s[3]['body']='Với nơi diễn ra việc chờ: 我在家等你。 Wǒ zài jiā děng nǐ. (Tôi đợi bạn ở nhà.) Không suy mọi nơi đều đứng trước động từ; như mẫu 住在 nơi ở đã học.\nNói đi đâu làm gì: 我们去商店买衣服。 Wǒmen qù shāngdiàn mǎi yīfu. (Chúng ta đi cửa hàng mua quần áo.)\n'
  s[5]['body']='Trong tình huống giả định có dự báo mưa: 因为明天下雨，所以我不去。 Yīnwèi míngtiān xià yǔ, suǒyǐ wǒ bú qù. (Vì mai mưa nên tôi không đi.)\n我想去，但是我没有时间。 Wǒ xiǎng qù, dànshì wǒ méiyǒu shíjiān. (Tôi muốn đi nhưng không có thời gian.) 但是 nối đối lập; 因为/所以 nối nguyên nhân–kết quả. Có thể lược một bên khi ý vẫn rõ, không chỉ trong văn nói. Đề riêng yêu cầu đủ cặp thì làm theo nhiệm vụ đó.\n'
  s[6]['body']='你能来吗？ Nǐ néng lái ma? (Bạn đến được không?) 可以吗？ Kěyǐ ma? (Được không?) 好吗？ Hǎo ma? (Đồng ý nhé?) Chọn câu hỏi phù hợp việc cần người nhận xác nhận.\n好的，没问题。 Hǎo de, méi wèntí. (Được, không vấn đề gì.) hoặc 对不起，我不能去。 Duìbuqǐ, wǒ bù néng qù. (Xin lỗi, tôi không đi được.) là hai cách đáp tùy thực tế.\n'
 return d
