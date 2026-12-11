"""Review the four existing verb articles,with complete pre/post records and lossless splits."""
from pathlib import Path
import hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
EDITS={
'modal-verbs':[
('Chúng được chia theo ngôi, còn động từ chính đứng ở **cuối câu ở dạng nguyên mẫu**.', 'Trong mẫu câu chính nhập môn, modal chia theo ngôi, động từ đi kèm ở **nguyên mẫu không zu tại khung phải**. Câu hỏi đổi vị trí modal; có trường hợp không nêu động từ đi kèm khi nghĩa đã rõ.'),
('## Bảng chia ở Präsens', '## Bảng dạng chia dùng trong bài'),
('Điểm cần nhớ: ở **ich** và **er/sie/es** modalverb **không có đuôi** (*ich kann, er kann*). Nguyên âm đổi giữa số ít và số nhiều (*kann/können, muss/müssen*).', 'Sáu cột können/müssen/wollen/sollen/dürfen/mögen là **Präsens Indikativ**. Trong nhóm này, ich và er/sie/es cùng dạng, không thêm -e/-t: *ich kann, er kann* (tôi/anh ấy có thể). Cột möcht- dùng dạng Konjunktiv II: **ich möchte, er möchte**, có e; không áp mẹo “không đuôi” cho nó. So *kann/können, muss/müssen* (có thể/phải ở các ngôi); không phải mọi modal đổi nguyên âm theo cùng một mẫu.'),
('Nó lịch sự hơn *wollen*: *Ich will einen Kaffee* nghe cộc lốc, nên dùng *Ich möchte...* khi gọi món.', 'Khi gọi món, *Ich möchte einen Kaffee.* (Tôi muốn một cà phê.) thường là lựa chọn nhã nhặn hơn *Ich will einen Kaffee.* (Tôi muốn một cà phê.) Wollen không luôn bất lịch sự; với ý định riêng như *Ich will Deutsch lernen.* (Tôi muốn học tiếng Đức.) nó rất bình thường.'),
('Modalverb ở vị trí số 2, động từ nguyên mẫu ở **cuối**:', 'Trong câu trần thuật cơ bản, modal ở ô 2 theo **thành phần**, nguyên mẫu ở khung phải; không phải mọi câu đều đặt modal ở chữ thứ hai:'),
('*Ich muss heute lange arbeiten.*', '*Ich muss heute lange arbeiten.* (Hôm nay tôi phải làm việc lâu.)'),
('*Heute muss ich lange arbeiten.*', '*Heute muss ich lange arbeiten.* (Hôm nay tôi phải làm việc lâu.)'),
('*Kannst du morgen kommen?* (câu hỏi Ja/Nein:', '*Kannst du morgen kommen?* (Mai bạn đến được không? Câu hỏi Ja/Nein:'),
('*Was möchten Sie trinken?* (từ hỏi +', '*Was möchten Sie trinken?* (Ông/bà muốn uống gì? Từ hỏi +'),
('*Ich muss früh aufstehen.* Với **mögen/möchten** có thể bỏ động từ chính: *Ich möchte einen Tee. Ich mag keinen Fisch.*', '*Ich muss früh aufstehen.* (Tôi phải dậy sớm.) Các mẫu như **Ich mag keinen Fisch.** (Tôi không thích cá.) hoặc **Ich möchte einen Tee.** (Tôi muốn một trà.) không cần tự thêm nguyên mẫu. Có mẫu lược theo ngữ cảnh, không kết luận mọi động từ trong bảng đều bắt buộc đi với động từ thứ hai ở mọi cách dùng.'),
('Đây là điểm hay xuất hiện trong đề thi. Một mẹo: *nicht müssen* = *nicht brauchen zu*.', 'Dịch theo ý nghĩa, không biến “không phải” thành “bị cấm”. Mẫu diễn đạt không cần khác: *Du brauchst nicht zu kommen.* (Bạn không cần đến.) brauchen ở mẫu này có zu; quy tắc modal + nguyên mẫu không zu không áp máy móc cho mọi động từ có nghĩa gần nhau.'),
('Ở quá khứ, người Đức thường dùng **Präteritum** của modalverb thay vì Perfekt. Đuôi giống thì quá khứ có quy tắc, bỏ Umlaut:', 'Phần sau để nhận diện trước; học cách tạo thì quá khứ ở bài Präteritum rồi quay lại. Modal trong nhiều tình huống hội thoại dùng **Präteritum**, nhưng lựa chọn thì còn tùy vùng/ngữ cảnh. Học các gốc trong bảng thay vì cắt đuôi nguyên mẫu rồi luôn thêm te:'),
('## Lịch sự: Könnten Sie ...?', 'Để nói mong muốn trước đây, mẫu nhập môn dùng *Ich wollte kommen.* (Tôi đã muốn đến.) Không tự tạo möchtete; *ich mochte* thường là “tôi đã thích”, không phải bản đổi thì cơ học của mọi câu *ich möchte* (tôi muốn).\n\n## Lịch sự: Könnten Sie ...?'),
('*Würden Sie bitte das Fenster schließen?* Thường dùng trong bài thi nói và viết thư trang trọng.', '*Würden Sie bitte das Fenster schließen?* (Ông/bà vui lòng đóng cửa sổ được không?) Đây là mẫu nhờ lịch sự; könnten/würden không phải Präteritum kể sự việc thực tế. Chưa cần tự chia toàn bộ Konjunktiv II để dùng hai mẫu này.'),
('3. Đặt nguyên mẫu ở giữa câu: *Ich will nach Berlin fahren morgen* → *Ich will morgen nach Berlin fahren.*', '3. Với câu viết trung tính, dùng *Ich will morgen nach Berlin fahren.* (Ngày mai tôi muốn đi Berlin.) Không kết luận mọi thành phần sau khung phải đều sai: tiếng Đức có Nachfeld hoặc phần bổ sung trong hội thoại. Trước hết luyện mẫu trung tính rõ ràng.'),
],
'separable-verbs':[
('Khi chia ở thì hiện tại trong câu chính, tiền tố **tách ra và đứng ở cuối câu**.', 'Ở mẫu câu chính có động từ hữu hạn dạng V1/V2 đang học, phần tiền tố tách nằm ở **khung phải**; nguyên mẫu và động từ hữu hạn trong mệnh đề phụ có cách viết khác.'),
('Phần gốc **stehe** chia và ở vị trí số 2, tiền tố **auf** đứng cuối.', 'Trong câu trần thuật mẫu, **stehe** đã chia ở ô 2 theo thành phần, tiền tố **auf** đóng khung phải.'),
('Động từ đổi nguyên âm vẫn đổi: *fernsehen → er sieht fern*; *abfahren → er fährt ab*; *einladen → er lädt ein*.', 'Nếu động từ gốc đổi nguyên âm ở ngôi đang xét, dạng tách vẫn đổi: *fernsehen → er sieht fern* (xem tivi → anh ấy xem tivi); *abfahren → er fährt ab* (khởi hành → nó khởi hành); *einladen → er lädt ein* (mời → anh ấy mời).'),
('*Kommst du mit?* (hỏi Ja/Nein:', '*Kommst du mit?* (Bạn đi cùng không? Hỏi Ja/Nein:'),
('*Ich bleibe zu Hause, weil ich früh aufstehen muss.*', '*Ich bleibe zu Hause, weil ich früh aufstehen muss.* (Tôi ở nhà vì phải dậy sớm.) Cách đặt mệnh đề với dass/weil học kỹ sau; ở đây nhận diện rằng không phải động từ hễ đã chia là luôn tách tiền tố.'),
('Partizip II chèn **-ge-** giữa tiền tố và gốc, viết liền thành một từ:', 'Partizip II là dạng phân từ dùng cùng trợ động từ để tạo Perfekt trong các mẫu này; học cấu trúc đầy đủ ở bài Perfekt. **Khi gốc nhận ge-**, nó nằm giữa tiền tố tách và gốc, viết liền. Không phải mọi động từ tách đều thêm ge: *ausprobieren → ausprobiert* (thử → đã thử) không có ge vì gốc probieren thuộc nhóm -ieren.'),
('Các tiền tố **be-, ver-, ent-, er-, ge-, zer-, miss-** không bao giờ tách, và Partizip II **không có ge-**:', 'Các tiền tố không tách trong nhóm nhập môn **be-, emp-, ent-, er-, ge-, ver-, zer-, miss-** không nhận ge- bổ sung ở các mẫu dưới. Phân biệt chúng với cả chuỗi chữ chỉ tình cờ giống tiền tố hoặc cấu tạo từ phức hơn:'),
('| bezahlen | Ich bezahle die Rechnung. | bezahlt |', '| bezahlen (thanh toán) | Ich bezahle die Rechnung. (Tôi thanh toán hóa đơn.) | bezahlt |'),
('| verstehen | Ich verstehe dich nicht. | verstanden |', '| verstehen (hiểu) | Ich verstehe dich nicht. (Tôi không hiểu bạn.) | verstanden |'),
('| besuchen | Wir besuchen Oma. | besucht |', '| besuchen (thăm) | Wir besuchen Oma. (Chúng tôi thăm bà.) | besucht |'),
('| bekommen | Er bekommt eine E-Mail. | bekommen |', '| bekommen (nhận) | Er bekommt eine E-Mail. (Anh ấy nhận email.) | bekommen |'),
('*umziehen* (chuyển nhà, tách: *Wir ziehen um*), *wiederholen* (lặp lại, không tách: *Ich wiederhole die Frage*).', '*umziehen* (chuyển nhà, tách: *Wir ziehen um.* — Chúng tôi chuyển nhà.), *wiederholen* (lặp lại, không tách: *Ich wiederhole die Frage.* — Tôi nhắc lại câu hỏi.). Trọng âm và nghĩa giúp phân biệt; tra từng từ, không coi một tiền tố quyết định mọi nghĩa.'),
('có dấu chấm: *an|kommen*.', 'ký hiệu phân tách như *an|kommen* (đến nơi). Dấu | ở đây không phải dấu chấm và không viết vào câu bình thường.'),
('2. Quên -ge- ở Partizip II:', '2. Với chính mẫu einkaufen, cần ge- giữa tiền tố/gốc; không áp cho mọi từ tách:'),
],
'perfekt':[
('**Perfekt** là thì quá khứ thông dụng nhất trong **văn nói và tin nhắn, thư từ**. Trong bài thi Goethe A2, nội dung viết về chuyện đã xảy ra (cuối tuần, kỳ nghỉ) chủ yếu dùng Perfekt.', '**Perfekt** rất thường gặp khi kể việc đã qua trong hội thoại, tin nhắn và thư cá nhân. Bài này luyện kể cuối tuần; không quy định mọi thư từ hay bài thi đều phải dùng một thì duy nhất. Präteritum cũng xuất hiện, nhất là với sein/haben/modal và theo vùng/phong cách.'),
('**haben / sein** (chia ở vị trí 2) + **Partizip II** (cuối câu)', '**haben / sein** chia ở ô 2 trong câu trần thuật cơ bản + **Partizip II** ở khung phải. Ô 2 đếm thành phần, không đếm chữ; câu hỏi có mẫu khác.'),
('Câu hỏi và liên từ: Partizip II luôn ở cuối mệnh đề. *Ich weiß, dass er gestern gekommen ist.* (Trợ động từ xuống cuối cùng, sau Partizip II.)', 'Ở câu hỏi Ja/Nein, trợ động từ mở đầu, như ví dụ trên. Trong mệnh đề phụ có dass: *Ich weiß, dass er gestern gekommen ist.* (Tôi biết hôm qua anh ấy đã đến.) gekommen đứng trước ist, nên không gọi Partizip II luôn là từ cuối mọi mệnh đề. Phần mệnh đề phụ sẽ học riêng; chưa yêu cầu tự tạo câu phức tại đây.'),
('| Động từ tách | tiền tố + ge + gốc |', '| Động từ tách có gốc nhận ge- | tiền tố + ge + gốc/phần đuôi phù hợp |'),
('Bất quy tắc phải **học thuộc**', 'Các dạng bất quy tắc cần **học cùng từ và kiểm từ điển**'),
('Bộ thẻ "50 động từ quan trọng" trong ứng dụng đã liệt kê sẵn Partizip II.', 'Deck de-verbs-50 giữ tên cũ nhưng hiện có 55 thẻ; dùng trường dạng động từ để ôn, không suy số trong tên là số thẻ thực.'),
('Dùng **sein** cho hai nhóm:', 'Mẹo chọn **sein** có ích cho các mẫu không có tân ngữ Akkusativ và biểu thị chuyển nơi/đổi trạng thái dưới đây; phải xét cả nghĩa và cấu trúc, không chỉ nhãn “có chuyển động”: '),
('Ngoài ra **sein, bleiben, passieren** cũng dùng sein: *Wir sind zu Hause geblieben. Ich bin müde gewesen.*', 'Ngoài ra các mẫu đang học có *sein/bleiben* và *passieren* với nghĩa “xảy ra”: *Wir sind zu Hause geblieben.* (Chúng tôi đã ở lại nhà.) *Ich bin müde gewesen.* (Tôi đã mệt.) *Das ist gestern passiert.* (Việc đó đã xảy ra hôm qua.)'),
('Động từ có **tân ngữ Akkusativ** (*kaufen, essen, sehen, machen*) gần như luôn dùng **haben**. Nếu không chắc, dùng haben, trừ khi là chuyển động hoặc đổi trạng thái.', 'Các mẫu **có tân ngữ Akkusativ** như kaufen/essen/sehen/machen (mua/ăn/thấy/làm) dùng **haben**. So *Ich bin nach Bonn gefahren.* (Tôi đã đi xe tới Bonn.) với *Ich habe den Bus gefahren.* (Tôi đã lái chiếc xe buýt.) Cùng fahren nhưng cấu trúc khác; khi chưa chắc, tra cả động từ theo nghĩa/cấu trúc thay vì đoán haben. Giống vậy, từ tách có gốc -ieren không thêm ge: *ausprobieren → ausprobiert* (thử → đã thử).'),
('Trợ động từ ở vị trí 2, Partizip II ở cuối. Mọi thứ khác nằm giữa:', 'Trong mẫu câu trần thuật trung tính, trợ động từ ở ô 2 và Partizip II ở khung phải; nhiều thành phần ở giữa. Cũng có Nachfeld/phần bổ sung sau khung, nên không cấm mọi thứ xuất hiện sau phân từ:'),
('*Ich habe das nicht verstanden.* *kein* thay cho mạo từ: *Ich habe keine Zeit gehabt.*', '*Ich habe das nicht verstanden.* (Tôi đã không hiểu điều đó.) *kein* dùng trong mẫu danh từ: *Ich habe keine Zeit gehabt.* (Tôi đã không có thời gian.) Vị trí nicht theo phạm vi phủ định; không chỉ nhớ một vị trí cho mọi câu.'),
('2. Quên chèn -ge- ở động từ tách:', '2. Với mẫu einkaufen, cần ge-; gốc -ieren là trường hợp khác:'),
('4. Đặt Partizip II không ở cuối câu: *Ich habe gelesen ein Buch* → *Ich habe ein Buch gelesen.*', '4. Luyện câu viết trung tính: *Ich habe ein Buch gelesen.* (Tôi đã đọc một quyển sách.) Trật tự có danh từ ở phần bổ sung sau phân từ có thể xuất hiện theo ngữ cảnh; không lấy mọi cách bổ sung ấy làm lỗi ngữ pháp tuyệt đối.'),
],
'praeteritum-sein-haben-modal':[
('Ở A2 bạn không phải chia Präteritum của mọi động từ. Nhưng với **sein, haben và các modalverb**, người Đức dùng Präteritum ngay cả khi nói, vì dạng Perfekt (*ich bin gewesen, ich habe gehabt*) nặng nề.', 'Trong lộ trình này, ưu tiên các dạng Präteritum thông dụng của **sein, haben và modal** trước khi mở rộng động từ khác. Chúng hay xuất hiện cả khi nói; các dạng Perfekt *ich bin gewesen, ich habe gehabt* (tôi đã là/ở, tôi đã có) vẫn hợp lệ. Sự lựa chọn còn tùy vùng, văn cảnh và trọng tâm, không phải mọi người nói tiếng Đức đều thấy Perfekt “sai” hoặc kém tự nhiên.'),
('## Modalverb: bỏ Umlaut, thêm -te', '## Các gốc Präteritum của modalverb'),
('Chú ý quy tắc: **Umlaut biến mất**', 'Mẹo cho các dạng đang học: **Umlaut biến mất**'),
('Nguyên mẫu động từ chính vẫn ở cuối câu:', 'Học gốc konnte/musste/wollte/sollte/durfte trong bảng rồi gắn đuôi theo ngôi; không chỉ bỏ -en và tự thêm -te cho mọi động từ. Trong mẫu câu chính, nguyên mẫu đi kèm vẫn ở khung phải:'),
('| Nói về trạng thái: sein, haben | Präteritum | *Ich war müde. Ich hatte Hunger.* |', '| Nói về trạng thái: sein, haben | thường ưu tiên Präteritum trong mẫu ôn này | *Ich war müde. Ich hatte Hunger.* (Tôi đã mệt. Tôi đã đói.) |'),
('| Modalverb | Präteritum | *Ich musste warten.* |', '| Modalverb | Präteritum thường gặp | *Ich musste warten.* (Tôi đã phải chờ.) |'),
('| Hành động khác khi nói chuyện hằng ngày | Perfekt | *Ich habe Pizza gegessen.* |', '| Hành động khác khi nói chuyện hằng ngày | Perfekt thường gặp, không bắt buộc mọi trường hợp | *Ich habe Pizza gegessen.* (Tôi đã ăn pizza.) |'),
('| Kể chuyện, tin tức, văn viết | Präteritum | *Er ging nach Hause und schlief sofort ein.* |', '| Kể chuyện, nhiều văn bản viết | Präteritum thường gặp | *Er ging nach Hause und schlief sofort ein.* (Anh ấy về nhà rồi ngủ ngay.) |'),
('Ở A2 chỉ cần **nhận ra** những dạng này khi đọc, không bắt buộc phải viết.', 'Mục tiêu của phần này là **nhận ra** các dạng khi đọc; đây là lựa chọn thứ tự học trong khóa, không tuyên bố mọi bài thi A2 đều miễn yêu cầu viết chúng.'),
('3. Dùng *ich habe gehabt* hoặc *ich bin gewesen* trong văn nói thông thường: nên dùng *ich hatte, ich war.*', '3. *Ich habe gehabt* hoặc *ich bin gewesen* không tự là sai. Trong mẫu kể ngắn của bài, có thể chọn *ich hatte, ich war* cho gọn; khi đọc/nghe biến thể khác, xét cả vùng và ngữ cảnh.'),
],
}
PRACTICE={
'modal-verbs':'''## Thực hành: ba loại thông báo cho khách

Tình huống giả ở một lớp học: khách không bắt buộc mang máy tính, không được hút thuốc và có thể hỏi trợ giúp. Viết ba thông báo rồi dịch: *Sie müssen keinen Laptop mitbringen.* (Ông/bà không cần mang máy tính xách tay.) *Sie dürfen hier nicht rauchen.* (Ông/bà không được hút thuốc ở đây.) *Sie können uns fragen.* (Ông/bà có thể hỏi chúng tôi.) Câu đầu phủ định sự bắt buộc mang máy, không cấm khách mang theo.

Thêm lời nhờ: *Könnten Sie bitte langsamer sprechen?* (Ông/bà có thể nói chậm hơn không ạ?) Nêu khác biệt giữa khả năng, cho phép và yêu cầu từ người khác; không thay können/dürfen/sollen cho nhau chỉ vì bản dịch có chữ “có thể/nên”.

Tự kiểm bốn câu có đúng người nhận, động từ chia, nguyên mẫu và phạm vi phủ định. Chỉ dùng thông báo giả cho bài học, không coi đó là quy định của một nơi thi thật. Nếu kẹt, đổi từng câu về chủ ngữ ich rồi đối chiếu lại bảng, nhất là ich möchte có e còn ich muss không thêm e.
''',
'separable-verbs':'''## Thực hành: lịch trực cửa hàng

Dùng lịch giả: mở cửa lúc chín giờ, gọi khách lúc mười giờ và dọn cửa hàng buổi tối. Mẫu: *Ich mache den Laden um neun Uhr auf.* (Tôi mở cửa hàng lúc chín giờ.) *Um zehn Uhr rufe ich den Kunden an.* (Lúc mười giờ tôi gọi khách hàng.) *Am Abend räume ich den Laden auf.* (Buổi tối tôi dọn cửa hàng.) Gạch phần chia và tiền tố, không gõ dấu | trong câu.

Đổi câu gọi khách thành yêu cầu với modal: *Ich muss den Kunden anrufen.* (Tôi phải gọi khách hàng.) Nguyên mẫu vẫn một từ; không viết *Ich muss den Kunden rufen an*. Sau khi học Perfekt, trở lại viết *Ich habe den Kunden angerufen.* (Tôi đã gọi khách hàng.) Phần này giúp nối bài, không bắt kể cả quá khứ khi mới học tách ở Präsens.

Tự kiểm ba câu lịch và một câu modal: ngôi ich đúng, tiền tố đúng vị trí theo loại câu, thời điểm không đổi. Với từ mới, tra nghĩa, trọng âm và khả năng tách trước khi chọn mẫu; không tự chèn ge vào mọi từ chỉ vì thấy tiền tố tách.
''',
'perfekt':'''## Thực hành: báo cáo một chuyến công tác giả

Hồ sơ giả: hôm qua Lan đi Bonn bằng tàu, gọi một khách hàng và thử một phần mềm mới. Viết *Lan ist gestern mit dem Zug nach Bonn gefahren.* (Hôm qua Lan đã đi tàu tới Bonn.) *Sie hat einen Kunden angerufen.* (Cô ấy đã gọi một khách hàng.) *Sie hat eine neue Software ausprobiert.* (Cô ấy đã thử một phần mềm mới.) So gefahren/angerufen/ausprobiert: không phải dạng nào cũng có ge ở cùng một chỗ.

Thay nhân vật thành wir để kiểm trợ động từ theo ngôi. Ghi rõ ist→sind và hat→haben; các phân từ giữ nguyên trong mẫu này. Không thay haben/sein chỉ bằng cách nhìn “chuyến đi” trong tiêu đề: việc gọi khách/thử phần mềm vẫn dùng haben.

Tự kiểm ba câu ban đầu và ba câu đổi ngôi có cùng dữ kiện, đúng trợ động từ và phân từ. Chưa cần mệnh đề phụ. Nếu quên dạng, tra nguyên mẫu kèm nghĩa và trợ động từ, rồi viết lại với một mốc giờ khác thay vì sao chép nguyên câu mẫu.
''',
'praeteritum-sein-haben-modal':'''## Thực hành: giải thích vì sao đổi lịch

Hồ sơ giả: tối qua Minh mệt, không có thời gian và phải làm việc; hôm nay Minh muốn giải thích ngắn. Mẫu: *Gestern war ich müde. Ich hatte keine Zeit. Ich musste arbeiten.* (Hôm qua tôi mệt. Tôi không có thời gian. Tôi đã phải làm việc.) Đây là ba câu kể sự việc thực tế; đừng đổi musste thành müsste nếu không muốn chuyển sang nghĩa giả định/đề nghị.

Thêm một sự việc bằng Perfekt: *Danach habe ich meine Kollegin angerufen.* (Sau đó tôi đã gọi đồng nghiệp nữ.) Hai thì cùng xuất hiện không làm câu chuyện tự sai; lựa chọn theo từ và ngữ cảnh, không áp một thì duy nhất cho cả đoạn.

Đổi toàn bộ sang wir và kiểm war→waren, hatte→hatten, musste→mussten, habe→haben. Tự kiểm bốn câu của mỗi ngôi giữ đúng mốc quá khứ và không ghép *habe war/habe hatte*. Những câu Perfekt có gewesen/gehabt vẫn có thể đúng trong ngữ cảnh khác, không dùng bài này để cấm chúng trong mọi hội thoại.
''',
}
TAILS={
'modal-verbs':('modal-meaning-and-practice','Nghĩa modal, phủ định và lời nhờ lịch sự','Phân biệt không bắt buộc với bị cấm, nhận dạng quá khứ/lời nhờ và viết thông báo giả.'),
'separable-verbs':('separable-forms-and-practice','Dạng động từ tách, ngoại lệ ge và thực hành','Nhận dạng phân từ, tiền tố không tách và lập lịch trực cửa hàng với đúng khung câu.'),
'perfekt':('perfekt-auxiliary-and-practice','Chọn haben/sein và kể một chuyến đi','Chọn trợ động từ theo nghĩa và cấu trúc, sắp khung câu và kiểm bản báo cáo giả.'),
'praeteritum-sein-haben-modal':('past-tense-choice-and-practice','Chọn thì quá khứ và giải thích đổi lịch','Phân biệt ưu tiên nhập môn với quy tắc tuyệt đối, kết hợp hai thì và đổi ngôi trong đoạn ngắn.'),
}
def main():
    target=E/'verbs-library-review.json';assert not target.exists(),'Already applied'
    rows=[];writes=[];path=R/'path.yaml';pathbefore=path.read_text(encoding='utf-8');pathafter=pathbefore
    for slug,edits in EDITS.items():
        p=R/'library'/(slug+'.md');before=p.read_text(encoding='utf-8');reviewed=before
        for old,new in edits:assert reviewed.count(old)==1,(slug,old,reviewed.count(old));reviewed=reviewed.replace(old,new)
        reviewed=reviewed.rstrip()+'\n\n'+PRACTICE[slug].strip()+'\n';_,front,body=reviewed.split('---',2);meta=yaml.safe_load(front);tail,title,summary=TAILS[slug]
        candidates=[]
        for m in re.finditer(r'^#{2,3} ',body,re.M):
            n1,n2=len(body[:m.start()].split()),len(body[m.start():].split())
            if 410<=n1<=835 and 410<=n2<=835:candidates.append((abs(n1-n2),m.start()))
        assert candidates,(slug,len(body.split()));_,cut=min(candidates);head,rest=body[:cut],body[cut:]
        first='---'+front+'---'+head.rstrip()+f'\n\nĐọc tiếp: [{title}](/library/de/{tail}).\n'
        tailmeta={**meta,'title':title,'summary':summary,'minutes':8,'order':meta['order']+0.1}
        second='---\n'+yaml.safe_dump(tailmeta,allow_unicode=True,sort_keys=False).strip()+'\n---\n\n# '+title+f'\n\nNối tiếp [{meta["title"]}](/library/de/{slug}); học phần trước rồi dùng các mẫu trong phần này theo ngữ cảnh.\n\n'+rest.rstrip()+'\n'
        q=R/'library'/(tail+'.md');assert not q.exists()
        for text in [first,second]:assert 400<=len(text.split())<=900,(slug,len(text.split()))
        pattern=r'^[ ]+url: /library/de/'+re.escape(slug)+r'\s*$'
        def link(m):
            indent=re.match(r' *',m.group()).group();return m.group().rstrip()+'\n'+indent[:-2]+'- title: '+json.dumps(title,ensure_ascii=False)+'\n'+indent+'url: /library/de/'+tail
        updated=re.sub(pattern,link,pathafter,flags=re.M);assert updated!=pathafter;pathafter=updated
        writes.extend([(p,first),(q,second)])
        rows.append({'slug':slug,'before':before,'edits':[{'old':a,'new':b} for a,b in edits],'practice':PRACTICE[slug].strip(),'reviewed':reviewed,'head':head,'tail_text':rest,'continuation':tail,'outputs':[{'slug':s,'text':t,'words':len(t.split())} for s,t in [(slug,first),(tail,second)]]})
    yaml.safe_load(pathafter)
    for p,text in writes:p.write_text(text,encoding='utf-8')
    for row in rows:
        for o in row['outputs']:o['sha256']=hashlib.sha256((R/'library'/(o['slug']+'.md')).read_bytes()).hexdigest()
    path.write_text(pathafter,encoding='utf-8');target.write_text(json.dumps({'status':'applied-original-slugs-preserved','rows':rows,'path_before':pathbefore,'path_after':pathafter,'seeded':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'reviewed_originals':4,'current_articles':8,'total_library':len(list((R/'library').glob('*.md'))),'words':{o['slug']:o['words'] for row in rows for o in row['outputs']},'seeded':False},ensure_ascii=False))
if __name__=='__main__':main()
