"""Stage manual review of the seven remaining original Chinese articles."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
P=E/'final-library-review.json'
CHANGES={
'ba-sentences':[
('thường gặp từ cuối HSK 2 trở lên. Nó cho phép','không được gán cấp ở đây trước khi đối chiếu phiên bản HSK. Nó cho phép'),
('"Thành phần khác" là bắt buộc: động từ không thể đứng trơ trọi sau 把. Nó có thể là:','Trong mẫu nhập môn này, không dừng ở động từ trơ trọi như 我把书看. Phần vị ngữ cần đủ để nói làm gì với đối tượng. Các cách thường gặp:'),
('- Giới từ chỉ nơi chốn: 在, 到, 给','- Cụm nơi đến/vị trí/người nhận, tùy động từ: 放在… fàng zài… (đặt ở…), 送到… sòng dào… (đưa tới…), 交给… jiāo gěi… (giao cho…). 给 chỉ người nhận trong mẫu cuối, không phải nơi chốn.'),
('1. **Tân ngữ phải xác định** (đã biết, đã nhắc tới): 把那本书 (quyển sách đó) hợp lý, còn 把一本书 thường không.','1. **Đối tượng thường cụ thể hoặc nhận diện được trong tình huống**: 把那本书 bǎ nà běn shū (quyển sách đó). Không cấm mọi cụm có 一: có thể chọn một cuốn trong nhóm đã biết, như 把一本书放进包里。 Bǎ yì běn shū fàng jìn bāo lǐ. (Đặt một quyển sách vào túi.) Khi chỉ báo mua một cuốn chưa được nhắc tới, mẫu 我买了一本书 thường hợp hơn.'),
('3. **Có kết quả hoặc thay đổi** sau hành động.','3. **Nêu rõ cách xử lý, phạm vi hoặc đích của hành động**. Động từ trừu tượng cũng có thể dùng trong cấu trúc thích hợp; không giới hạn 把 vào vật cầm được. Chẳng hạn 把问题说清楚 bǎ wèntí shuō qīngchu (nói rõ vấn đề).'),
('Sai: 我把门没关上 (không được đặt 没 sau 把).','Khi phủ định toàn hành động ở mẫu đang luyện, dùng 我没把门关上; không đặt 没 sau tân ngữ thành 我把门没关上. Phân biệt phủ định bổ ngữ: 他把房间打扫得不干净。 Tā bǎ fángjiān dǎsǎo de bù gānjìng. (Anh ấy dọn phòng chưa sạch.) 不 ở đây phủ định mức độ sạch, không phủ định toàn việc dọn.'),
('- Tân ngữ không xác định: 我把一本书买了 (nghe lạ), nên nói 我买了一本书.','- Khi báo việc mua một cuốn sách mới, dùng 我买了一本书。 Wǒ mǎi le yì běn shū. (Tôi đã mua một quyển sách.) Không từ đó suy mọi 把 + 一 + lượng từ đều sai.'),
('- Quên rằng 把 không thể dùng nếu tân ngữ không bị tác động.','- Chỉ nhìn đối tượng cụ thể/trừu tượng để chọn 把, thay vì xét cả vị ngữ xử lý trong câu.'),
('- Đặt 没/不/能/要 sau 把 thay vì trước 把.','- Đặt phủ định toàn hành động hoặc động từ năng nguyện sau 把 trong mẫu trung tính; phân biệt với 不 nằm trong bổ ngữ đánh giá như 打扫得不干净.'),
],
'bi-comparisons':[
('và cả ba đều dễ học nếu bạn nhớ vị trí của tính từ.','nhưng phủ định “không hơn” khác với “không bằng”. Mục tiêu là chọn đúng quan hệ và đặt phần chênh lệch, không chỉ nhớ một vị trí tính từ.'),
('**Quan trọng**: không đặt 很, 非常, 太 trước tính từ trong câu 比.','**Trong mẫu so sánh trực tiếp đang luyện**, không chèn 很, 非常, 太 vào chỗ trước tính từ như cách tả mức độ thông thường.'),
('Ngoài ra có **不比**: 我不比他高 (tôi không cao hơn anh ấy, có thể bằng hoặc thấp hơn), nghĩa nhẹ hơn và hiếm dùng hơn 没有. Khi mới học, dùng 没有 để phủ định so sánh.','Phân biệt **不比**: 我不比他高。 Wǒ bù bǐ tā gāo. (Tôi không cao hơn anh ấy.) Câu này bác ý hơn, có thể cho phép bằng hoặc thấp hơn theo ngữ cảnh; 没有他高 khẳng định không đạt chiều cao của người kia. Không gọi hai mẫu là đồng nghĩa hoặc xếp một mẫu luôn “nhẹ hơn/hiếm hơn” khi chưa có dữ liệu.'),
('Cũng có thể dùng **有 + tính từ** như "đạt tới mức": 他有我这么高 (anh ấy cao được như tôi), thường dùng trong câu hỏi.','Cũng gặp **有 + mốc so sánh + 这么/那么 + tính từ**: 他有我这么高吗？ Tā yǒu wǒ zhème gāo ma? (Anh ấy có cao được như tôi không?) Không rút mẫu này thành 有 + tính từ mà bỏ mốc so sánh.'),
('Câu có 最 không dùng 比.','Trong mẫu vị ngữ so sánh trực tiếp, không thay tính từ bằng 最 + tính từ như thể hai cách đồng nghĩa. Không cấm mọi câu có cả hai chữ: 最 có thể nằm trong một cụm danh từ khác của câu.'),
('河内比胡志明市冷。 Hénèi bǐ Húzhìmíng Shì lěng. (Hà Nội lạnh hơn Thành phố Hồ Chí Minh.)\n胡志明市的天气没有河内那么多变。 Húzhìmíng Shì de tiānqì méiyǒu Hénèi nàme duōbiàn. (Thời tiết Thành phố Hồ Chí Minh không thay đổi nhiều bằng Hà Nội.)','Dữ liệu giả định: cửa hàng A bán một quyển vở 12,50 tệ, B bán cùng loại 15 tệ; đây không phải giá thị trường.\n\n这家店的本子比那家店的便宜两块五。 Zhè jiā diàn de běnzi bǐ nà jiā diàn de piányi liǎng kuài wǔ. (Vở ở cửa hàng này rẻ hơn cửa hàng kia 2,50 tệ.)\n\n这两本本子一样贵。 Zhè liǎng běn běnzi yíyàng guì. (Hai quyển vở này có cùng giá.) Câu thứ hai dành cho hai quyển cùng giá 12,50 tại A, không phải vở A so với vở B.'),
('- Quên 得 trong so sánh hành động: 他跑比我快 (cần 得).','- Khi luyện bổ ngữ trạng thái, dùng 他跑得比我快 hoặc 他比我跑得快. Không biến hướng dẫn viết mẫu rõ ràng thành kết luận mọi cách lược trong hội thoại đều sai.'),
],
'numbers-and-money':[
('Số đếm tiếng Trung rất logic: bạn chỉ cần nhớ **mười số đầu** rồi ghép lại. Đây là một trong những phần dễ nhất, và cũng xuất hiện nhiều nhất trong phần nghe HSK 1–2 (giá tiền, tuổi, giờ, số điện thoại).','Sau bài này bạn có thể đọc số lượng, mã số và giá tiền, rồi tính tổng/trả lại trong một giao dịch giả định. Ba mục tiêu dùng chữ số khác nhau: đếm số, đọc từng chữ số của mã, và nói tiền. Không chỉ học mười số rồi đoán mọi trường hợp.'),
('**110**: 一百一十 hoặc 一百一. **120**: 一百二十.','**110**: 一百一十 yì bǎi yī shí; khẩu ngữ có thể rút 一百一. **120**: 一百二十 yì bǎi èr shí. Trong hóa đơn/bài nhập môn, viết đủ hàng để tránh nhập nhằng.'),
('Tiếng Việt không có tập quán này nên cần luyện nghe.','Tiếng Việt thường nhóm nghìn/triệu khi đọc số thông dụng; từ vạn vẫn có trong tiếng Việt. Hãy luyện chuyển nhóm, không kết luận người Việt không có khái niệm vạn.'),
('- Giờ: 2 giờ là 两点 (không nói 二点), còn 12 giờ là 十二点 vì 二 nằm trong số ghép.','- Giờ: ưu tiên 两点 liǎng diǎn cho 2 giờ trong mẫu giao tiếp này; 12 giờ là 十二点 shí èr diǎn. Không dùng quy tắc đổi mọi 二 thành 两 trong số ghép hoặc số thập phân.'),
('二百 cũng đúng nhưng ít dùng hơn.','二百 cũng đúng; chọn theo mẫu số đang đọc, không lấy đây làm bảng tần suất sử dụng.'),
('Số **1** thường đọc **yāo** (như "yao") để không nhầm với 7 (qī):','Số **1** thường có cách đọc **yāo** khi báo mã/số điện thoại cho rõ; đọc yī không tự là lỗi. Ví dụ sau là mã luyện đọc giả định, không yêu cầu gọi hoặc liên hệ:'),
('- Phòng 301: sān líng yāo.','- Phòng 301: sān líng yī hoặc sān líng yāo tùy cách báo số.'),
('- 5 tệ: 五块 hoặc 五块钱.','- 5 tệ: 五块 wǔ kuài hoặc 五块钱 wǔ kuài qián.'),
('- 12,25 tệ: 十二块二毛五.','- 12,25 tệ: 十二块二毛五 shí èr kuài èr máo wǔ; viết rõ đơn vị là 十二元二角五分 shí èr yuán èr jiǎo wǔ fēn.'),
('(Một cân táo bao nhiêu tiền?)','(500 g táo bao nhiêu tiền, theo đơn vị 斤 ở đại lục?)'),
('(Năm tệ một cân.)','(Năm tệ mỗi 500 g, theo đơn vị 斤 ở đại lục.)'),
('Dùng **多少** (không dùng 几) khi hỏi giá vì tiền thường là số lớn.','**多少钱** là mẫu hỏi giá chung, kể cả món rẻ. Không giải thích bằng quy tắc “giá luôn là số lớn”: 几块钱 jǐ kuài qián (mấy tệ) cũng dùng khi dự đoán giá ít tệ hoặc hỏi gần đúng.'),
('| 斤 jīn | cân (500 g) |','| 斤 jīn | ở đại lục: 市斤 = 500 g, không phải cân Việt Nam 1 kg |'),
('- Với trẻ nhỏ hỏi 几岁: 你几岁了？ (Bé mấy tuổi rồi?)','- Với trẻ nhỏ có thể hỏi 几岁: 你几岁了？ Nǐ jǐ suì le? (Bé mấy tuổi rồi?)'),
('- Đọc 1 là yī trong số điện thoại, khi nghe nhầm thành 7.','- Chấm sai mọi cách đọc yī trong mã số: yāo là một lựa chọn để báo rõ, không biến yī thành số khác.'),
('- Dùng 几 hỏi giá thay vì 多少.','- Không phân biệt câu hỏi giá chung 多少钱 với câu có dự đoán vài tệ 几块钱.'),
],
'time-and-dates':[
('Hỏi và nói thời gian là chủ đề xuất hiện ở hầu hết bài nghe và đọc HSK 1–2. Quy tắc chung:','Bài này giúp bạn đọc lịch hẹn và tính thời lượng. Các ngày/giờ ví dụ là tình huống luyện tập, không ngày hiện tại hay một lịch hẹn thật. Quy tắc ghép cụm ngày giờ thường dùng:'),
('- 2 giờ là **两点** (liǎng diǎn), không phải 二点.','- Trong các mẫu giao tiếp này, ưu tiên **两点** liǎng diǎn cho 2 giờ. Không đổi 二 thành 两 trong mọi số, như 十二点 shí èr diǎn (12 giờ).'),
('- Dưới mười phút thường thêm **零** (líng): 八点零五分 (8 giờ 5 phút).','- Viết/đọc rõ số phút nhỏ hơn 10 có thể dùng **零** líng: 八点零五分 bā diǎn líng wǔ fēn (8:05). 八点五分 cũng được dùng; không coi thiếu 零 tự động sai.'),
('- **半 (bàn)** là rưỡi: 六点半 (6 giờ rưỡi).','- **半 bàn** là rưỡi: 六点半 liù diǎn bàn (6 giờ rưỡi).'),
('- **刻 (kè)** là mười lăm phút: 一刻 = 15 phút, 三刻 = 45 phút. 差一刻五点 hoặc 四点三刻 là 4:45.','- **刻 kè** là một phần tư giờ: 一刻 yí kè = 15 phút, 三刻 sān kè = 45 phút. 差一刻五点 chà yí kè wǔ diǎn hoặc 四点三刻 sì diǎn sān kè là 4:45.'),
('- **差 (chà)** là kém: 差五分八点 (8 giờ kém 5 phút, tức 7:55).','- **差 chà** là kém: 差五分八点 chà wǔ fēn bā diǎn (8 giờ kém 5 phút, tức 7:55).'),
('Đáp: 今天星期三。','Đáp: 今天星期三。 Jīntiān xīngqīsān. (Hôm nay thứ Tư.)'),
('Thời gian đứng **trước động từ**:','Khi nói **lúc nào hành động diễn ra**, trạng ngữ thời gian thường đặt đầu câu hoặc trước động từ trong mẫu trung tính:'),
('- 你几点起床？ — 我六点半起床。 (Bạn mấy giờ dậy? — Tôi dậy sáu giờ rưỡi.)','- 你几点起床？ — 我六点半起床。 Nǐ jǐ diǎn qǐchuáng? — Wǒ liù diǎn bàn qǐchuáng. (Bạn mấy giờ dậy? — Tôi dậy sáu giờ rưỡi.)'),
('- 你什么时候去北京？ — 下个月。 (Khi nào bạn đi Bắc Kinh? — Tháng sau.)','- 你什么时候去北京？ — 下个月。 Nǐ shénme shíhou qù Běijīng? — Xià ge yuè. (Khi nào bạn đi Bắc Kinh? — Tháng sau.)'),
('- 会议几点开始？ — 下午两点。 (Mấy giờ họp bắt đầu? — Hai giờ chiều.)','- 会议几点开始？ — 下午两点。 Huìyì jǐ diǎn kāishǐ? — Xiàwǔ liǎng diǎn. (Mấy giờ họp bắt đầu? — Hai giờ chiều.)'),
('- Nói 二点 thay vì 两点.','- Đổi mọi 二 trong số ghép sang 两; nhớ mẫu 两点 và 十二点 đang luyện.'),
('- Quên thêm 零 trước phút nhỏ hơn mười khi nói rõ: 八点五分 nghe vẫn hiểu, nhưng 八点零五分 là cách nói chuẩn.','- Chấm sai 八点五分 chỉ vì thiếu 零; dùng 八点零五分 khi muốn đọc rõ từng hàng phút, không coi đó là cách duy nhất.'),
],
'pinyin-initials-finals':[
('Mỗi âm tiết gồm **thanh mẫu** (phụ âm đầu), **vận mẫu** (phần vần) và **thanh điệu**.','Âm tiết có **vận mẫu** (phần vần), thanh điệu hoặc khinh thanh; có thể có **thanh mẫu** (phụ âm đầu) hoặc không, như 安 ān (yên).'),
('Ngoài ra **y** và **w** là cách viết của i và u khi đứng đầu âm tiết (yī, wǒ).','**y/w** là ký hiệu chính tả dùng trong cách viết một số âm tiết không có thanh mẫu của bảng 21 này, không phải hai thanh mẫu mới cộng vào bảng. Có yī, wǒ và yú; vì thế không suy mọi y luôn chỉ âm i.'),
('Âm đầu (b, d, g...) không bật hơi, âm sau (p, t, k...) bật hơi mạnh. Thử đặt một tờ giấy trước miệng: đọc pà, tờ giấy phải bay; đọc bà, tờ giấy gần như đứng yên.','Âm đầu của mỗi cặp không bật hơi, âm sau bật hơi; b/d/g không phải cứ đọc như phụ âm hữu thanh tương ứng trong tiếng Việt. Giữ giấy nhẹ trước miệng để cảm nhận luồng hơi tương đối khi đổi b/p; giấy rung không phải một phép chấm phát âm chuẩn.'),
('- **zh, ch, sh, r**: đầu lưỡi cong lên chạm hoặc gần ngạc cứng. Gần với "tr, ch, s, r" trong cách phát âm miền Bắc nhưng lưỡi cong hơn.','- **zh, ch, sh, r**: đầu lưỡi lùi về vùng sau lợi; cách phát âm còn có khác biệt cá nhân. Không tì kín lưỡi cho mọi âm, vì sh/r không cùng cách tạo âm với zh/ch. Các chữ tr/ch/s/r Việt chỉ là gợi nhớ, không bản thay thế chính xác.'),
('- **z, c, s**: đầu lưỡi thẳng chạm răng.','- **z, c, s**: phát âm gần vùng lợi sau răng trên; s giữ khe xát, không ép kín đầu lưỡi vào răng. z/c còn có đoạn tắc rồi xát.'),
('- **j, q, x**: mặt lưỡi áp ngạc, môi dẹt.','- **j, q, x**: phần trước lưỡi gần ngạc cứng; x có khe xát, j/q có đoạn tắc rồi xát. Môi còn phụ thuộc nguyên âm theo sau, không luôn dẹt khi đi với ü.'),
('- **h**: xát mạnh ở cuống họng, gần "kh" hơn "h" tiếng Việt.','- **h**: âm xát phía sau lưỡi gần ngạc mềm; có thể dùng kh Việt làm gợi ý ban đầu, nhưng vẫn cần đối chiếu mẫu âm thay vì chỉ đọc chữ h Việt.'),
('i trong zhi, chi, shi, ri, zi, ci, si không phải "i" thông thường mà là âm kéo dài của thanh mẫu:','i trong zhi, chi, shi, ri, zi, ci, si khác i của mī. Không chỉ kéo dài thanh mẫu tắc/xát để thay toàn bộ phần vần; giữ cách tạo phần âm tiết hóa tương ứng và nghe mẫu:'),
('- Thuộc 20 từ HSK 1 đầu tiên cùng pinyin có dấu thanh rồi mới học tiếp phần còn lại.','- Chọn một nhóm nhỏ từ đã có câu mẫu để luyện âm rồi áp dụng ngay, không buộc thuộc một số từ cố định trước khi được học tiếp. Đánh dấu từ cần người dạy/người nói thành thạo nghe lại.'),
],
'stroke-order-rules':[
('Tám nét cơ bản và bảy quy tắc thứ tự nét giúp viết đúng, viết đẹp và nhớ chữ lâu hơn.','Nhận các kiểu nét và dùng quy tắc chung có ngoại lệ; kiểm đủ bảy nét của 我 bằng mẫu thứ tự nét.'),
('Viết đúng thứ tự không chỉ để đẹp mà còn giúp chữ cân đối, viết nhanh và dễ nhớ.','Thứ tự nét hỗ trợ luyện viết và đối chiếu dạng chữ; không bảo đảm tốc độ hoặc trí nhớ của từng người.'),
('- 干 gàn: hai nét ngang rồi sổ.','- 干 gān (khô): hai nét ngang rồi sổ; chữ này còn có cách đọc gàn trong từ khác.'),
('- 小 xiǎo (nhỏ): sổ giữa trước, rồi hai chấm hai bên.','- 小 xiǎo (nhỏ): sổ móc giữa trước, rồi chấm trái và chấm phải; không bỏ móc khi chép theo mẫu.'),
('- Nét xuyên qua chữ thường viết cuối: 中 zhōng (giữa): khung 口 rồi nét sổ xuyên qua; 女 nǚ: viết các nét theo thứ tự chuẩn: phẩy chấm, phẩy, ngang.','- Quy tắc có phạm vi: 中 zhōng (giữa) viết phần 口 rồi nét sổ xuyên qua. 女 nǚ (nữ) theo thứ tự phẩy chấm, phẩy, ngang. Không dùng một khẩu quyết “mọi nét xuyên đều cuối” cho mọi chữ.'),
('- 我 wǒ (tôi): phẩy, ngang, sổ móc, hất, phẩy, chấm (lưu ý nét hất ở bên trái).','- 我 wǒ (tôi) có **7 nét**: phẩy, ngang, sổ móc, hất, **móc xiên**, phẩy, chấm. Danh sách sáu nét bỏ móc xiên là thiếu. Đối chiếu mã thứ tự 3121534 trên từ điển và hoạt hình từng nét, không đếm các đoạn gấp thành nét mới.'),
],
}
EXERCISES={
'ba-sentences':'''Trước khi dùng 把, nhận ra 关上 guān shang (đóng lại), 写完 xiě wán (viết xong), 放在 fàng zài (đặt ở). 上/完 nói kết quả; 在 mở cụm vị trí, không tự có nghĩa hoàn thành. Nhìn sách và túi trên bàn, đề nghị cất cuốn sách vào túi: 请把这本书放进包里。 Qǐng bǎ zhè běn shū fàng jìn bāo lǐ. (Làm ơn cất quyển sách này vào túi.) Tự chấm: đối tượng nhận diện được, hành động/đích rõ; không chỉ thêm 把 vào mọi câu có tân ngữ. Nếu chưa hiểu phần theo sau động từ, ôn các cụm chuẩn bị trước khi viết câu mới.''',
'bi-comparisons':'''Với giá giả định A = 12,50 tệ và B = 15 tệ cho cùng loại vở, cửa hàng nào rẻ hơn và chênh bao nhiêu? Đáp: A, chênh 2,50 tệ. Viết câu theo mẫu trên rồi đổi sang “B không rẻ bằng A”: 那家店的本子没有这家店的便宜。 Nà jiā diàn de běnzi méiyǒu zhè jiā diàn de piányi. (Vở ở cửa hàng kia không rẻ bằng cửa hàng này.) Đạt nếu giữ đúng hướng so sánh và giá chênh; không chỉ thay 比 bằng 没有 mà giữ mọi vai trò.''',
'numbers-and-money':'''Hóa đơn giả định: hai quyển vở giá 12,50 tệ/quyển và 两斤苹果 liǎng jīn píngguǒ (hai 斤 táo), giá 5 tệ/斤 theo đơn vị đại lục. Bạn đưa 100 tệ. Tính trước khi xem đáp án: vở 25 tệ, táo 10 tệ (1 kg), tổng 35 tệ, tiền thừa 65 tệ. Mẫu câu 一共三十五块钱。 Yígòng sānshíwǔ kuài qián. (Tổng cộng 35 tệ.) Đạt nếu không biến hai 斤 thành 2 kg và không nhầm 12,50 với 12,05. Đây là dữ liệu luyện tập, không hướng dẫn mua tại một cửa hàng thật.''',
'time-and-dates':'''Lịch giả định: thứ Hai 07/12/2026, nhóm học từ 15:00 đến 16:30; bạn đến lúc 14:55. Viết giờ bắt đầu, cách nói giờ đến và thời lượng. Đáp án: 下午三点 xiàwǔ sān diǎn (3 giờ chiều); 差五分三点 chà wǔ fēn sān diǎn (3 giờ kém 5); 一个半小时 yí ge bàn xiǎoshí (một tiếng rưỡi). Kiểm: đến trước 5 phút, buổi học dài 90 phút. Nếu kẹt, đổi cả hai mốc sang số phút từ đầu ngày rồi trừ; đừng cộng theo kiểu số thập phân 15,00 và 16,30.''',
'pinyin-initials-finals':'''Ghi nǚ (nữ), qù (đi), liù (sáu), huì (biết/sẽ) và giải thích dấu nằm trên nguyên âm nào. Đáp: nǚ giữ hai chấm vì sau n; qù viết u nhưng nguyên âm là ü sau q; liù đặt dấu trên u, huì trên i. Một số bộ gõ dùng v cho ü, nhưng nv/nu không tự là pinyin đầy đủ nǚ. Viết đúng không chứng minh phát âm đúng: thu âm cặp nǚ/nǔ rồi nhờ đối chiếu nếu chưa nghe ra khác biệt.''',
'stroke-order-rules':'''Che mẫu, viết 我 wǒ (tôi), 十 shí (mười), 小 xiǎo (nhỏ), 国 guó (nước), rồi đối chiếu hoạt hình từng nét. Đáp số nét lần lượt 7, 2, 3, 8; ở 我, nét thứ năm là móc xiên, ở 国 nét cuối đóng đáy khung. Tự chấm ba mục riêng: đủ nét, đúng thứ tự, nhận ra hình chữ. Một ảnh gõ hay mã nét chỉ kiểm mẫu tham chiếu; không thay việc xem đường bút viết tay của bạn.''',
}

def prepare():
 rows=[]
 for slug,pairs in CHANGES.items():
  p=R/'library'/(slug+'.md');before=p.read_text(encoding='utf-8');after=before
  for old,new in pairs:
   assert after.count(old)==1,(slug,old)
   after=after.replace(old,new,1)
  exercise=EXERCISES[slug]
  if slug=='ba-sentences':
   prep,exercise=exercise.split('Nhìn sách',1)
   after=after.replace('## 1. Công thức','## Chuẩn bị: nhận các cụm sau động từ\n\n'+prep+'\n\n## 1. Công thức',1)
   exercise='Nhìn sách'+exercise
  after+='\n## Tự kiểm trong tình huống\n\n'+exercise+'\n'
  rows.append({'slug':slug,'before':before,'reviewed':after,'words':len(after.split()),'corrections':[{'old':a,'new':b} for a,b in pairs]})
 return rows

if __name__=='__main__':
 assert not P.exists()
 rows=prepare()
 for row in rows:
  p=E/'final-library-drafts'/(row['slug']+'.md');p.parent.mkdir(exist_ok=True);p.write_text(row['reviewed'],encoding='utf-8')
 P.write_text(json.dumps({'status':'reviewed-drafts-not-applied','scope':'Manual review of six remaining language/character articles;HSK article follows separately','rows':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({r['slug']:r['words'] for r in rows}))
