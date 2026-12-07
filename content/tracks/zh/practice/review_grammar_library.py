"""Apply the manually reviewed six-article grammar batch, preserving original slugs."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
TARGET=E/'grammar-library-review.json'
CHANGES={
'word-order':[
('nên **trật tự từ** là phần ngữ pháp quan trọng nhất. Điểm tốt là cấu trúc cơ bản giống tiếng Việt','nên **trật tự từ** giúp nhận ra quan hệ trong câu. Cấu trúc cơ bản có nét giống tiếng Việt'),
('Từ chỉ thời gian đứng ngay sau chủ ngữ hoặc đầu câu, luôn **trước** động từ:','Với trạng ngữ nói lúc nào sự việc diễn ra, mẫu trung tính đặt thời gian sau chủ ngữ hoặc đầu câu, **trước** động từ:'),
('Tiếng Việt có thể đặt thời gian ở cuối ("Tôi đi Bắc Kinh ngày mai"). Tiếng Trung thì không: sai là 我去北京明天.','Không chuyển từng vị trí của câu Việt sang câu Trung. Khi chỉ báo lịch đi, dùng 我明天去北京, tránh chắp 我去北京明天 thành một câu trung tính. Hội thoại có thể có phần bổ sung sau chỗ ngắt; đó không phải mẫu đang luyện.'),
('Thời gian có thể đứng đầu câu để nhấn mạnh: 明天我去北京。','Thời gian cũng có thể làm khung câu: 明天我去北京。 Míngtiān wǒ qù Běijīng. (Ngày mai tôi đi Bắc Kinh.)'),
('Nếu nói **thời lượng** (kéo dài bao lâu) thì đứng sau động từ: 我学了两年汉语 (tôi đã học tiếng Trung hai năm). Hai kiểu này khác nhau: "lúc nào" thì trước động từ, "bao lâu" thì sau động từ.','Phân biệt **thời lượng** với thời điểm: 我学了两年汉语。 Wǒ xué le liǎng nián Hànyǔ. (Tôi đã học tiếng Trung hai năm.) Đây là một mẫu bổ ngữ thời lượng, không lệnh đặt mọi cụm có đơn vị thời gian sau động từ: 两年后我再来。 Liǎng nián hòu wǒ zài lái. (Hai năm nữa tôi lại đến.)'),
('Khi cả thời gian và địa điểm có mặt, **thời gian trước địa điểm**:','Khi cả thời gian và nơi diễn ra hành động có mặt, mẫu thường dùng là **thời gian trước địa điểm**:'),
('Công thức nhớ nhanh: **Ai + khi nào + ở đâu + làm gì**.','Công thức luyện câu trung tính: **Ai + khi nào + ở đâu + làm gì**. Đây không phải thứ tự duy nhất của mọi câu. Nơi đến hoặc vị trí kết quả có thể theo động từ: 我住在河内。 Wǒ zhù zài Hénèi. (Tôi sống ở Hà Nội.)'),
('Các phó từ như 很, 也, 都, 不, 没, 太, 就 đứng ngay trước động từ hoặc tính từ mà chúng bổ nghĩa:','Các phó từ như 很, 也, 都, 不, 没, 太, 就 thường đứng trong phần trước vị ngữ mà chúng tác động; không phải tất cả đều nằm ngay sát động từ:'),
('Thứ tự nhiều phó từ thường là: **也 / 都 → 不 → 很**. Ví dụ: 我们也都不累。 Wǒmen yě dōu bù lèi. (Chúng tôi cũng đều không mệt.) Câu này khó, bạn chỉ cần nhớ chung nguyên tắc: phó từ đứng trước động từ, không đứng sau.','Thứ tự còn quyết định phạm vi nghĩa: 我们都不去。 Wǒmen dōu bú qù. (Chúng tôi đều không đi.) Khác 我们不都去。 Wǒmen bù dōu qù. (Không phải tất cả chúng tôi đều đi.) Không dùng một hàng cố định “也/都 → 不 → 很” để tự ghép mọi câu. Ví dụ 我们也都不累。 Wǒmen yě dōu bù lèi. (Chúng tôi cũng đều không mệt.) chỉ minh họa một cách phối hợp.'),
('Phủ định: 不 đặt trước động từ/tính từ (我不去), 没 đặt trước 有 và động từ quá khứ (我没有时间, 我没去).','Phủ định thường dùng 不 cho ý định/thói quen hoặc tính chất; 没(有) cho không có hoặc việc chưa/không xảy ra. Không chọn 没 chỉ vì thấy mốc quá khứ: 昨天我不想去。 Zuótiān wǒ bù xiǎng qù. (Hôm qua tôi không muốn đi.)'),
('- Đặt thời gian hoặc địa điểm sau động từ: 我去北京明天, 我吃饭在家 (sai).\n- Dùng 是 với tính từ: 他是很高 (sai), phải nói 他很高.','- Khi báo lịch/nơi diễn ra hành động, dùng mẫu đã học thay vì chắp phần bổ sung vào cuối. Không suy thành cấm 住在 + nơi chốn.\n- Câu tả chiều cao trung tính: 他很高。 Tā hěn gāo. (Anh ấy cao.) 他是很高。 Tā shì hěn gāo. có thể nhấn xác nhận “anh ấy quả là cao”; không chấm sai mọi 是 trước tính từ.'),
],
'question-forms':[
('summary: Năm cách đặt câu hỏi cơ bản','summary: Các cách đặt câu hỏi cơ bản'),
('Tin tốt: tiếng Trung không cần đảo trật tự từ khi hỏi. Bạn giữ nguyên câu trần thuật rồi thêm trợ từ, lặp động từ hoặc thay thông tin cần hỏi bằng đại từ nghi vấn.','Mục tiêu: hỏi có/không, yêu cầu chọn phương án và hỏi một thông tin còn thiếu. Các mẫu cơ bản không đòi đảo trợ động từ lên đầu như tiếng Anh. Chọn mẫu theo điều muốn biết, thay vì chỉ nhìn dấu hỏi.'),
('Câu này **không thêm 吗**. Với 有 thì phủ định là 没有; với động từ quá khứ: 你去了没有？ (bạn đi chưa?).','Với câu chính-phản cơ bản này, **không thêm 吗**. 有 dùng 没有 ở vế phủ định. Hỏi một việc đã thực hiện chưa có thể dùng 你去了没有？ Nǐ qù le méiyǒu? (Bạn đã đi chưa?) Đây không phải phép chia động từ quá khứ.'),
('呢 cũng dùng để làm giọng nói tiến hành mềm mại: 他在看电视呢。 Xem [在 và 正在](/library/zh/zai-and-zhengzai).','呢 còn xuất hiện trong câu trần thuật nhấn tình huống đang diễn ra: 他在看电视呢。 Tā zài kàn diànshì ne. (Anh ấy đang xem tivi đấy.) Không tự dịch mọi 呢 thành dấu hỏi. Xem [在 và 正在](/library/zh/zai-and-zhengzai).'),
('Không dùng 或者 trong câu hỏi (或者 dùng trong câu trần thuật: 茶或者咖啡都可以).','Câu yêu cầu chọn A hay B dùng 还是. Nhưng 或者 không bị cấm trong mọi câu có dấu hỏi: 你想喝茶或者咖啡吗？ Nǐ xiǎng hē chá huòzhě kāfēi ma? (Bạn có muốn uống trà hoặc cà phê không?) hỏi có muốn một trong các đồ uống ấy không; khác yêu cầu chọn trà hay cà phê. Trong câu trần thuật: 茶或者咖啡都可以。 Chá huòzhě kāfēi dōu kěyǐ. (Trà hoặc cà phê đều được.)'),
('Đại từ nghi vấn **đứng đúng vị trí của thông tin cần hỏi**, không chuyển lên đầu câu như tiếng Anh. Không cần thêm 吗.','Đại từ nghi vấn thường **đứng ở vị trí thông tin cần hỏi**. Nếu nó là chủ ngữ, nó có thể ở đầu: 谁是老师？ Shéi shì lǎoshī? (Ai là giáo viên?) Câu hỏi trực tiếp “ăn gì” không thêm 吗; nhưng câu bao ngoài có thể dùng: 你知道他吃什么吗？ Nǐ zhīdào tā chī shénme ma? (Bạn có biết anh ấy ăn gì không?)'),
('- **几** dùng khi số nhỏ (dưới 10) và cần lượng từ: 你家有几口人？ (nhà bạn có mấy người?) 现在几点？ (bây giờ mấy giờ?)','- **几** thường dùng khi dự đoán số không lớn: 你家有几口人？ Nǐ jiā yǒu jǐ kǒu rén? (Nhà bạn có mấy người?) Không có ngưỡng tuyệt đối 10: 几十 jǐ shí là mấy chục; 几点 jǐ diǎn hỏi giờ.'),
('- **多少** dùng với số lớn hoặc không giới hạn, lượng từ không bắt buộc: 你们学校有多少学生？ (trường các bạn có bao nhiêu học sinh?)','- **多少** không ấn định số lớn hay nhỏ; có thể hỏi số lượng chưa rõ và thường đứng trực tiếp trước danh từ: 你们学校有多少学生？ Nǐmen xuéxiào yǒu duōshao xuésheng? (Trường các bạn có bao nhiêu học sinh?)'),
('- Dùng 几 cho số lớn: 你们学校有几学生？ (sai, dùng 多少).','- 你们学校有几学生 thiếu lượng từ của mẫu 几 + lượng từ + danh từ; nếu không dự đoán quy mô, dùng 多少学生. Không giải thích lỗi này chỉ bằng con số lớn.'),
('- Quên dùng 呢 khi hỏi lại thông tin: 我很好，你？ nghe cụt, nên nói 你呢？','- Khi mới luyện hỏi tiếp, dùng 你呢？ Nǐ ne? (Còn bạn?) cho rõ. Hội thoại có thể lược theo ngữ cảnh; 呢 không là chữ bắt buộc của mọi câu hỏi tiếp.'),
],
'le-particle':[
('Tiếng Trung không có thì như tiếng Anh. 了 báo hiệu một hành động **đã hoàn thành** hoặc một **tình huống đã thay đổi**.','Không thêm 了 cho mọi mốc quá khứ. Bài này phân biệt cách nhìn một sự việc như một lượt/sự kiện đã xảy ra với việc báo tình huống mới. Trợ từ 了 đọc nhẹ le, khác liǎo trong 了解 liǎojiě (hiểu).'),
('## 1. 了 sau động từ: hành động hoàn thành','## 1. 了 sau động từ: nhìn sự việc thành một lượt/sự kiện'),
('我昨天看了一个电影。 Wǒ zuótiān kàn le yí ge diànyǐng.','我昨天看了一部电影。 Wǒ zuótiān kàn le yí bù diànyǐng.'),
('- 我吃饭了。 Wǒ chī fàn le. (Tôi ăn cơm rồi.)','- 我吃饭了。 Wǒ chī fàn le. (Tôi ăn cơm rồi/tôi ăn cơm đây, tùy ngữ cảnh.) Câu có thể báo bữa ăn đã diễn ra hoặc việc chuyển sang ăn; riêng chữ 了 chưa quyết định hết bản dịch.'),
('Lưu ý: khi tân ngữ là một danh từ trơn (không có số lượng hay định ngữ), câu thường chưa "kết thúc" nếu chỉ có 了 sau động từ. Khi đó hoặc thêm thành phần, hoặc thêm câu nối, hoặc thêm 了 cuối câu:','Một câu ngắn với danh từ trơn có thể cần ngữ cảnh hoặc phần nối để người nghe hiểu thông báo. Không dùng số lượng làm công tắc bắt buộc thêm 了. Với câu kể chuyện, đây là các cách mở rộng hữu ích:'),
('了 ở cuối câu cho biết có thay đổi hoặc một việc đã xảy ra:','了 cuối câu có thể báo tình huống mới so với trước hoặc với dự kiến. Nó không tự chứng minh mọi hành động đã làm xong:'),
('## 4. Phủ định: 没 và bỏ 了','## 4. Phủ định một sự kiện và báo thay đổi'),
('Hành động chưa xảy ra hoặc đã không xảy ra dùng **没(有)** trước động từ và **bỏ 了**:','Khi phủ định sự kiện đã/chưa xảy ra ở mẫu này, dùng **没(有)** trước động từ và bỏ **了 sau động từ**:'),
('Nói **我没去了** là sai. Khi muốn nói "không còn nữa" mới dùng 不…了: 我不去了 (tôi không đi nữa).','Không dùng 我没去了 cho ý trung tính “tôi đã không đi”. Đổi ý không đi nữa: 我不去了。 Wǒ bú qù le. (Tôi không đi nữa.) Không cấm mọi câu có cả 没 và 了: 我没钱了。 Wǒ méi qián le. (Tôi hết tiền rồi.) 了 cuối câu ở đây báo thay đổi, không đánh dấu một hành động bị phủ định.'),
('## 5. Khi nào KHÔNG dùng 了','## 5. Khi nào không cần tự thêm 了'),
('- **Hành động thường xuyên hoặc thói quen** trong quá khứ: 去年我每天跑步 (năm ngoái tôi chạy bộ mỗi ngày): không cần 了.\n- **Trạng thái**: 我以前很忙 (trước đây tôi rất bận): không có 了 vì không phải hành động hoàn thành.\n- **Động từ như 是, 在, 有** thường không có 了 (昨天他在家, không nói 他在了家).\n- **Quá khứ + 过**: 我去过北京 (kinh nghiệm), xem [bài về 过](/library/zh/guo-experience).','- Thói quen: 去年我每天跑步。 Qùnián wǒ měi tiān pǎobù. (Năm ngoái ngày nào tôi cũng chạy.) Mốc quá khứ không tự buộc 了.\n- Trạng thái: 我以前很忙。 Wǒ yǐqián hěn máng. (Trước đây tôi bận.) Nhưng 最近我忙了。 Zuìjìn wǒ máng le. (Dạo này tôi trở nên bận.) có thể báo thay đổi.\n- Không chèn 了 vào vị ngữ nơi chốn thành 他在了家. Câu có 有 vẫn có thể chứa 了 như 我有手机了 ở trên.\n- Kinh nghiệm dùng 过 ở [bài riêng](/library/zh/guo-experience); không coi 过 và 了 luôn loại trừ nhau ở mọi cấu trúc.'),
('1. Hỏi: việc này đã xong hoặc thay đổi chưa? Nếu có, dùng 了.\n2. Có số lượng/định ngữ → 了 ngay sau động từ. Không có thì thường thêm 了 cuối câu.\n3. Phủ định: 没 + động từ, bỏ 了.','1. Xác định đang kể sự kiện hay báo thay đổi; không dịch từng tiếng “đã/rồi”.\n2. Số lượng không bắt buộc 了: 我每天看两本书。 Wǒ měi tiān kàn liǎng běn shū. (Ngày nào tôi cũng đọc hai quyển sách.)\n3. Khi phủ định sự kiện, bỏ 了 sau động từ; phân biệt 了 cuối câu.'),
('- Dùng 了 cho mọi câu quá khứ: 我去年在北京工作了三年 là đúng vì có thời lượng, nhưng 我昨天很忙了 là sai.','- Dùng 了 cho mọi câu quá khứ. 我在北京工作了三年。 Wǒ zài Běijīng gōngzuò le sān nián. (Tôi đã làm việc ở Bắc Kinh ba năm.) có thời lượng; không ghép mốc “năm ngoái” với toàn bộ thời lượng ba năm rồi bỏ qua ngữ cảnh.'),
('- Vừa dùng 没 vừa giữ 了.','- Giữ 了 sau động từ trong mẫu phủ định sự kiện, rồi nhầm quy tắc đó thành cấm mọi 了 cuối câu có 没.'),
('- Quên 了 khi đã có số lượng, khi nói việc hoàn thành.','- Dựa riêng vào số lượng để quyết định thêm 了, thay vì xét cách kể và ngữ cảnh.'),
],
'guo-experience':[
('trải nghiệm trong quá khứ, có thể không còn lặp lại','trải nghiệm trước mốc đang nói đến, không phải lời hứa chuyện đó sẽ không lặp lại'),
('你看过这个电影吗？ Nǐ kànguo zhège diànyǐng ma?','你看过这部电影吗？ Nǐ kànguo zhè bù diànyǐng ma?'),
('Nếu tân ngữ là đại từ (他, 她) thì số lần đặt sau tân ngữ: 我见过他一次。','Với đại từ chỉ người, mẫu thông dụng đặt số lần sau tân ngữ: 我见过他一次。 Wǒ jiànguo tā yí cì. (Tôi đã gặp anh ấy một lần.)'),
('| Trọng tâm | đã trải qua, có kinh nghiệm | đã hoàn thành, có kết quả |','| Trọng tâm | từng trải qua | nhìn một sự kiện như một lượt đã xảy ra, hoặc báo tình huống mới |'),
('- 我去年去了北京。 (một sự việc cụ thể trong quá khứ)\n- 我去过北京，没去过上海。 (kinh nghiệm chung)','- 我去年去了北京。 Wǒ qùnián qù le Běijīng. (Năm ngoái tôi đã đi Bắc Kinh: kể một sự kiện.)\n- 我去过北京，没去过上海。 Wǒ qùguo Běijīng, méi qùguo Shànghǎi. (Tôi từng đến Bắc Kinh, chưa từng đến Thượng Hải: đối chiếu kinh nghiệm.)'),
('- Việc xảy ra mỗi ngày như ăn cơm thì nói 我吃饭了 (tôi ăn cơm rồi), không cần 过.\n- 过 nhấn vào việc hiện tại không còn tiếp diễn. Nếu việc vẫn đang là sự thật thì không dùng 过: 我住在河内 (tôi đang sống ở Hà Nội), 我住过河内 (tôi từng sống ở Hà Nội, nay không còn).','- Chọn theo ý muốn kể: bữa ăn đã diễn ra có thể nói 我吃饭了。 Wǒ chī fàn le. (Tôi ăn cơm rồi.) Trải nghiệm món mới dùng 我吃过饺子。 Wǒ chīguo jiǎozi. (Tôi từng ăn sủi cảo.) Không cấm 过 chỉ vì động từ là ăn.\n- 住过 thường kể một giai đoạn cư trú như kinh nghiệm đã qua; không đủ để suy toàn bộ địa chỉ hiện tại hoặc tương lai. Có thể kể từng sống rồi chuyển về: 我以前在北京住过三年，去年又搬回来了。 Wǒ yǐqián zài Běijīng zhùguo sān nián, qùnián yòu bān huílai le. (Trước đây tôi từng sống ở Bắc Kinh ba năm, năm ngoái lại chuyển về.)'),
('- Dùng 过 cho sự việc xảy ra một lần cụ thể có thời gian rõ ràng và kết quả: 昨天我吃过早饭 không tự nhiên bằng 昨天我吃了早饭.','- Cấm 过 chỉ vì thấy 昨天/去年. 我去年去过北京。 Wǒ qùnián qùguo Běijīng. (Năm ngoái tôi từng đến Bắc Kinh.) nêu kinh nghiệm trong một khoảng xác định. Chọn 了 khi muốn kể lượt đi cụ thể, không chọn chỉ bằng việc câu có năm/tháng.'),
],
'de-structural-particles':[
('Cả ba chữ này đều đọc là **de** (khinh thanh), nên khi nghe và nói không phân biệt được. Nhưng khi viết, chúng có chức năng khác nhau. Ở trình độ HSK 1–2 bạn chủ yếu dùng **的** và **得**; **地** xuất hiện nhiều hơn từ HSK 3 nhưng nên hiểu ngay từ đầu.','Trong các chức năng trợ từ kết cấu ở bài này, ba chữ đều đọc **de** nhẹ. Có thể phân biệt chức năng nhờ cấu trúc/ngữ cảnh, dù âm riêng lẻ giống nhau. Bài không gán thứ tự học theo một phiên bản HSK chưa được chọn. Cùng chữ 得 còn đọc dé/děi; 地 đọc dì khi chỉ đất/nơi như 地方 dìfang.'),
('Tính từ một âm tiết bổ nghĩa danh từ thường không cần 的: 好朋友, 新手机, nhưng khi học có thể giữ 的 để an toàn.','Một số cụm tính từ ngắn dùng trực tiếp: 好朋友 hǎo péngyou (bạn tốt), 新手机 xīn shǒujī (điện thoại mới). Không tự chèn 的 vào mọi cụm để “an toàn”: học cả cụm và sắc thái, không chỉ đếm âm tiết.'),
('Nếu động từ có tân ngữ thì lặp động từ:','Khi có tân ngữ, một mẫu thông dụng là lặp động từ:'),
('Phủ định đặt trước phần tính từ: 他跑得不快 (anh ấy chạy không nhanh), chứ không phải 他不跑得快.','Cũng có thể đưa tân ngữ lên làm phần được nói đến: 他汉语说得很好。 Tā Hànyǔ shuō de hěn hǎo. (Anh ấy nói tiếng Trung rất giỏi.) Vì thế không bắt lặp động từ trong mọi câu có tân ngữ.\n\nPhủ định mức độ trong mẫu này: 他跑得不快。 Tā pǎo de bú kuài. (Anh ấy chạy không nhanh.) Không đổi thành 他不跑得快 nếu ý muốn phủ định tốc độ chứ không phải việc chạy.'),
('nhưng đó là chữ khác về nghĩa. Ở cấp độ này chỉ cần nhớ khi nó nằm giữa động từ và tính từ thì đọc nhẹ de.','đó là cùng một hình chữ với cách đọc/chức năng khác. Không chỉ nhìn hai từ liền kề: xem cả cấu trúc đang dùng.'),
('Trong khẩu ngữ và nhiều văn bản, người ta cũng hay dùng 的 thay 地, nhưng bài thi và văn viết chuẩn vẫn phân biệt rõ.','Khi viết bài này, phân biệt 地 đánh dấu trạng ngữ với 的/得. Một số trạng ngữ có thể không cần 地, như 慢慢走 mànmàn zǒu (đi chậm rãi); không biến mọi cách nói “một cách” trong tiếng Việt thành bắt buộc thêm 地.'),
('1. Nhìn từ đứng **sau** chữ de: là danh từ → 的; là tính từ làm kết quả → 得; là động từ → 地.\n2. Hỏi "de này nối động từ với gì?": nếu động từ đứng **trước** de thì thường là 得; nếu động từ đứng **sau** de thì 地.\n3. Thử thay bằng tiếng Việt: "của / mà" → 的; "đến mức" → 得; "một cách" → 地.','1. Xác định quan hệ: bổ nghĩa cho danh từ, bổ ngữ đánh giá hành động, hay trạng ngữ cách thức.\n2. Không dùng từ đứng ngay sau làm phép đo duy nhất: 我的朋友会唱歌。 Wǒ de péngyou huì chàng gē. (Bạn tôi biết hát.) khác 他唱得很好。 Tā chàng de hěn hǎo. (Anh ấy hát rất hay.)\n3. Bản dịch Việt chỉ gợi ý, không quyết định chữ: “một cách” có thể được diễn đạt bằng nhiều cấu trúc.'),
('- Bỏ 得 trong bổ ngữ: 他跑很快 (thiếu 得).','- Với mẫu đánh giá tốc độ đang luyện, ưu tiên 他跑得很快. Không kết luận mọi câu khẩu ngữ hoặc mọi cách dùng 跑很快 đều không thể có ngữ cảnh.'),
('- Quên 的 sau tính từ hai âm tiết: 漂亮的衣服 (không viết 漂亮衣服 khi mới học).','- Khi dùng mẫu định ngữ đang luyện, viết 漂亮的衣服 piàoliang de yīfu (quần áo đẹp); không suy quy tắc mọi tính từ hai âm tiết trong mọi tổ hợp đều bắt buộc 的.'),
],
'zai-and-zhengzai':[
('Hiểu rõ ba vai trò này giúp bạn tránh hầu hết lỗi trong câu có địa điểm và hành động đang diễn ra.','Mục tiêu là nhận ra vị ngữ nơi chốn, nơi diễn ra hành động và hành động đang tiến hành; một chữ 在 không luôn dịch giống nhau.'),
('Cụm 在 + địa điểm luôn đứng **trước** động từ. Sai: 我工作在公司. Khi có thời gian, thời gian trước địa điểm: 我今天在家休息 (hôm nay tôi nghỉ ở nhà). Xem thêm [trật tự từ](/library/zh/word-order).','Với nơi diễn ra hành động ở mẫu này, đặt 在 + nơi trước động từ: 我今天在家休息。 Wǒ jīntiān zài jiā xiūxi. (Hôm nay tôi nghỉ ở nhà.) Đây là trật tự trung tính thường dùng, không cấm mọi cụm 在 đứng sau động từ. Xem [trật tự từ](/library/zh/word-order).'),
('Khi câu có cả địa điểm và hành động đang diễn ra, dùng hai chữ 在:','Có địa điểm và ý đang diễn ra **không bắt buộc dùng hai chữ 在**:'),
('- 我在家看书呢。 Wǒ zài jiā kàn shū ne. (Tôi đang đọc sách ở nhà.) Chữ 在 trước 家 là giới từ chỉ nơi chốn; trạng thái "đang" được thể hiện bởi 呢 và ngữ cảnh. Muốn nhấn mạnh rõ hơn, dùng 我正在家里看书呢。','- 我在家看书呢。 Wǒ zài jiā kàn shū ne. (Tôi đang đọc sách ở nhà.) 在 trước 家 gắn với nơi chốn; 呢 và ngữ cảnh góp phần biểu đạt tình huống đang diễn ra.\n- 我在家里正在看书。 Wǒ zài jiā lǐ zhèngzài kàn shū. (Tôi đang đọc sách ở trong nhà.) Cụm 在家里 chỉ nơi; 正在 trước 看书 đánh dấu tiến hành. Chọn câu rõ theo ngữ cảnh, không đếm 在 để chấm đúng/sai.'),
('**正在** nhấn mạnh hành động đang diễn ra ngay lúc nói; **正** dùng được riêng: 他正吃饭 (anh ấy đang ăn). Cả ba đều dùng được:','**正在** nhấn hành động tại mốc đang xét, thường là lúc nói nhưng cũng có thể là một mốc quá khứ. **正** có thể dùng riêng: 他正吃饭呢。 Tā zhèng chī fàn ne. (Anh ấy đang ăn đấy.) Các cách sau đều có thể dùng theo ngữ cảnh:'),
('- 他在开会。 (đang họp)\n- 他正在开会。 (đang họp ngay lúc này)\n- 他开会呢。 (đang họp, giọng khẩu ngữ)','- 他在开会。 Tā zài kāihuì. (Anh ấy đang họp.)\n- 他正在开会。 Tā zhèngzài kāihuì. (Anh ấy đang họp ngay mốc đang xét.)\n- 他开会呢。 Tā kāihuì ne. (Anh ấy đang họp đấy, theo ngữ cảnh.)'),
('Không dùng 不在 để phủ định "đang": 我不在看电视 là sai (nghĩa sẽ thành "tôi không ở đó xem tivi").','Trong mẫu phủ định tiến hành trung tính đang luyện, dùng 没在看电视. Không tự gán 我不在看电视 thành nghĩa “tôi không ở đó xem tivi”: muốn nói không ở một nơi cần nêu/hiểu được nơi chốn, như 我不在家。 Wǒ bú zài jiā. (Tôi không ở nhà.)'),
('呢 đặt cuối câu để làm câu có tính tiến hành mềm mại, thường đi với 在/正在:','呢 có thể nhấn một tình huống đang diễn ra và sắc thái lời nói, thường gặp cùng 在/正在; nó không tự biến mọi động từ thành hiện tại tiếp diễn:'),
('| V + 了 | đã làm xong: 他吃了饭 |','| V + 了 | nhìn sự việc thành một lượt/sự kiện; không luôn đồng nghĩa làm xong mọi việc |'),
('- Đặt 在 + địa điểm sau động từ chính (我吃饭在家).','- Chắp nơi diễn ra ăn/uống vào cuối mẫu trung tính; dùng 我在家吃饭. Phân biệt với mẫu vị trí sau động từ như 住在河内.'),
],
}

EXERCISES={
'word-order':'''Sắp các mảnh 我 / 明天 / 在家 / 学习汉语 thành câu báo lịch trung tính, rồi đổi thành một câu lấy thời gian làm khung. Đáp án: 我明天在家学习汉语。 Wǒ míngtiān zài jiā xuéxí Hànyǔ. (Ngày mai tôi học tiếng Trung ở nhà.) 明天我在家学习汉语。 Míngtiān wǒ zài jiā xuéxí Hànyǔ. cùng nghĩa lịch; cả hai chấp nhận. Tự chấm: đủ mảnh, giữ chủ thể, thời gian/nơi gắn đúng hành động. Nếu kẹt, đặt động từ trước rồi hỏi ai/lúc nào/ở đâu.''',
'question-forms':'''Bạn chỉ cần biết người đối thoại có muốn uống gì không, hay cần họ chọn trà/cà phê? Viết một câu cho mỗi mục tiêu. Mẫu: 你想喝茶吗？ Nǐ xiǎng hē chá ma? (Bạn muốn uống trà không?) và 你喝茶还是喝咖啡？ Nǐ hē chá háishi hē kāfēi? (Bạn uống trà hay cà phê?) Trả lời 想 xiǎng (muốn) hợp câu đầu; chọn 茶 chá (trà) hợp câu sau. Tự chấm theo thông tin câu hỏi đòi hỏi, không theo việc có một đáp án cố định cho mọi hội thoại.''',
'le-particle':'''Từ tình huống “hôm qua không đi học”, viết câu phủ định sự kiện. Sau đó viết câu “bây giờ không đi nữa” khi đổi kế hoạch. Đáp án: 我昨天没去学校。 Wǒ zuótiān méi qù xuéxiào. (Hôm qua tôi không đến trường.) 我不去了。 Wǒ bú qù le. (Tôi không đi nữa.) Đạt nếu phân biệt được việc không xảy ra với thay đổi ý định; không chấm theo một bảng “quá khứ luôn 没, tương lai luôn 不”. Nếu kẹt, xác định 了 đang gắn sự kiện hay toàn câu.''',
'guo-experience':'''Viết hai câu giới thiệu: một trải nghiệm đã có, một trải nghiệm chưa có. Mẫu giả định: 我吃过饺子，没吃过北京烤鸭。 Wǒ chīguo jiǎozi, méi chīguo Běijīng kǎoyā. (Tôi từng ăn sủi cảo, chưa từng ăn vịt quay Bắc Kinh.) Tự chấm: dùng 过 sau động từ, giữ 过 khi phủ định, nói rõ món ăn. Có thể đổi món theo trải nghiệm thật; không tự nhận một kinh nghiệm chưa có. Nếu kể riêng bữa hôm qua, quay lại so 了/过 theo trọng tâm câu.''',
'de-structural-particles':'''Điền chữ theo quan hệ: 我的朋友说___很好 / 他认真___写字 / 我___书. Đáp án: 得, 地, 的. Đọc cả câu: Wǒ de péngyou shuō de hěn hǎo (bạn tôi nói rất giỏi); Tā rènzhēn de xiě zì (anh ấy chăm chú viết chữ); Wǒ de shū (sách của tôi). Đạt nếu giải thích được bổ ngữ đánh giá, trạng ngữ cách thức và sở hữu; không chỉ đoán vì chữ đứng sau là tính từ/danh từ. Nếu kẹt, tìm danh từ chính hoặc động từ chính trước.''',
'zai-and-zhengzai':'''Trả lời hai câu: 你在哪儿？ Nǐ zài nǎr? (Bạn ở đâu?) và 你在做什么？ Nǐ zài zuò shénme? (Bạn đang làm gì?) Mẫu: 我在家。 Wǒ zài jiā. (Tôi ở nhà.) 我在看书。 Wǒ zài kàn shū. (Tôi đang đọc sách.) Đổi câu sau sang phủ định: 我没在看书。 Wǒ méi zài kàn shū. (Tôi không đang đọc sách.) Đạt nếu phân biệt được thông tin nơi chốn và hoạt động, không dùng một bản dịch “ở/đang” duy nhất cho mọi 在.''',
}

def prepare():
 rows=[]
 for slug,pairs in CHANGES.items():
  p=R/'library'/(slug+'.md');before=p.read_text(encoding='utf-8');after=before
  for old,new in pairs:
   if old==new:continue
   assert after.count(old)==1,(slug,old)
   after=after.replace(old,new,1)
  if slug=='question-forms':
   pinyin={'你吃什么？':'Nǐ chī shénme?','他是谁？':'Tā shì shéi?','你去哪儿？':'Nǐ qù nǎr?','你是哪国人？':'Nǐ shì nǎ guó rén?','你几岁？':'Nǐ jǐ suì?','这个多少钱？':'Zhège duōshao qián?','这个字怎么读？':'Zhège zì zěnme dú?','今天天气怎么样？':'Jīntiān tiānqì zěnmeyàng?','你为什么不去？':'Nǐ wèishénme bú qù?','你多大？ 他多高？':'Nǐ duō dà? Tā duō gāo?'}
   lines=after.splitlines()
   for i,line in enumerate(lines):
    if line.startswith('|'):
     for text,reading in pinyin.items():
      if text+' (' in line:line=line.replace(text+' (',text+' '+reading+' (',1)
     lines[i]=line
   after='\n'.join(lines)+'\n'
  if slug=='question-forms':
   start=after.index('Chuyển các câu sau thành câu hỏi:');end=after.index('\n## Lỗi thường gặp',start)
   after=after[:start]+'Hỏi thông tin tên và giá, giữ nguyên người/vật đang được nói đến:\n\n1. 他叫王明。 Tā jiào Wáng Míng. (Anh ấy tên Vương Minh.) → 他叫什么名字？ Tā jiào shénme míngzi? (Anh ấy tên gì?)\n2. 这件衣服三百块。 Zhè jiàn yīfu sānbǎi kuài. (Chiếc áo này 300 tệ.) → 这件衣服多少钱？ Zhè jiàn yīfu duōshao qián? (Chiếc áo này bao nhiêu tiền?)\n'+after[end:]
   after=after.replace('## 7. Sai lầm điển hình','## 7. Lỗi chọn cấu trúc').replace('## Lỗi thường gặp','## Đáp và hỏi tiếp')
   after=after.replace('- Trả lời câu hỏi chính-phản bằng "是/不是" thay vì lặp động từ: 你去不去？ → 去 / 不去.','- Với 你去不去？ Nǐ qù bu qù? (Bạn đi không?), mẫu đáp rõ là 去 qù (đi) hoặc 不去 bú qù (không đi). Với câu hỏi 是不是, đáp 是/不是 lại phù hợp; không áp một cặp từ cho mọi câu hỏi.')
  if slug=='le-particle':after=after.replace('| Ý nghĩa | hoàn thành | từng trải qua |','| Ý nghĩa | nhìn sự kiện hoặc báo thay đổi | từng trải qua |')
  if slug=='zai-and-zhengzai':
   after=after.replace('Chữ **在** (zài) xuất hiện ngay trong những bài HSK 1','Chữ **在** (zài) xuất hiện trong các bài nhập môn')
   after=after.replace('门开着 (cửa đang mở)','门开着 Mén kāizhe (cửa đang mở)')
   after=after.replace('Khi trả lời câu hỏi "Bạn đang làm gì?"','Ví dụ tại mốc quá khứ: 昨天晚上八点，我正在看书。 Zuótiān wǎnshang bā diǎn, wǒ zhèngzài kàn shū. (Tám giờ tối qua, tôi đang đọc sách.)\n\nKhi trả lời câu hỏi "Bạn đang làm gì?"')
  if slug=='de-structural-particles':after=after.replace('三的书 (sai).','三的本书 (sai trong mẫu này); dùng 三本书 sān běn shū (ba quyển sách).')
  after+='\n## Tự kiểm theo tình huống\n\n'+EXERCISES[slug]+'\n'
  rows.append({'slug':slug,'before':before,'reviewed':after,'words':len(after.split()),'corrections':[{'old':a,'new':b} for a,b in pairs if a!=b]})
 return rows

if __name__=='__main__':
 assert not TARGET.exists()
 rows=prepare()
 # Stage reviewed drafts separately until article lengths and splits are checked.
 for row in rows:
  p=E/'grammar-drafts'/(row['slug']+'.md');p.parent.mkdir(exist_ok=True);p.write_text(row['reviewed'],encoding='utf-8')
 TARGET.write_text(json.dumps({'status':'reviewed-drafts-not-applied','scope':'Six original grammar articles manually reviewed;HSK labels retained pending framework choice','rows':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({r['slug']:r['words'] for r in rows}))
