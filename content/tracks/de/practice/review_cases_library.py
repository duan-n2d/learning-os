"""Review four existing case/negation articles;build and verify the full batch before writing."""
from pathlib import Path
import hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
EDITS={
'cases-overview':[
('Cách thể hiện ở **mạo từ** (và đôi khi ở đuôi danh từ), không phải ở thứ tự từ như tiếng Việt. Ở trình độ A1-A2 bạn cần ba cách.', 'Cách có thể thể hiện ở **mạo từ, đại từ, tính từ** và một số đuôi danh từ; thứ tự từ vẫn có vai trò, không phải bị thay thế hoàn toàn. Tiếng Đức có cả Genitiv; bài nhập môn này tập trung ba cách Nominativ, Akkusativ, Dativ.'),
('| Dativ | tân ngữ gián tiếp | Wem? (Cho ai? Với ai?) |', '| Dativ | thường là người nhận trong mẫu geben; cũng do động từ/giới từ yêu cầu | Wem? (hỏi tân ngữ Dativ) |'),
('chia giống hệt **ein**:', 'theo mẫu đuôi **ein** trong các cụm đang xét; euer thường thành eure/euren khi thêm đuôi:'),
('Điều dễ nhớ: ở **Akkusativ chỉ giống đực thay đổi**', 'Điều dễ nhớ **khi so mạo từ trong hai bảng với Nominativ**: ở Akkusativ chỉ cột giống đực thay đổi'),
('Giống cái, giống trung và số nhiều giữ nguyên như Nominativ.', 'Các cột mạo từ cái/trung/số nhiều trong hai bảng giữ dạng như Nominativ; không suy mọi đại từ, tính từ hoặc danh từ đều không đổi.'),
('1. Sau hầu hết động từ có tân ngữ trực tiếp: *haben, sehen, kaufen, essen, trinken, brauchen, lesen, suchen*.', '1. Khi dùng tân ngữ trực tiếp của nhóm *haben, sehen, kaufen, essen, trinken, brauchen, lesen, suchen* (có, thấy, mua, ăn, uống, cần, đọc, tìm). Học động từ cùng mẫu cách; nghĩa Việt “ai/cái gì” không tự quyết định Akkusativ, vì helfen (giúp) dùng Dativ.'),
('2. Sau giới từ **für, ohne, durch, gegen, um, bis**: *für den Chef, ohne die Tasche*.', '2. Sau giới từ **für, ohne, durch, gegen, um** trong cách dùng đang học: *für den Chef* (cho người sếp), *ohne die Tasche* (không có túi). bis học thêm ở bài giới từ: *bis zum Bahnhof* (đến tận nhà ga) có Dativ do zu, không nhìn chữ bis rồi đổi mọi thứ thành Akkusativ.'),
('chỉ **chuyển động có hướng** (Wohin?): *Ich gehe in die Stadt*.', 'chỉ **đích đến của chuyển động** (Wohin?): *Ich gehe in die Stadt.* (Tôi đi vào thành phố.) Có chuyển động trong một nơi vẫn có Dativ: *Ich laufe im Park.* (Tôi chạy trong công viên.)'),
('*mit dem Bus, bei der Arbeit, zum Arzt*.', '*mit dem Bus* (bằng xe buýt), *bei der Arbeit* (ở chỗ làm), *zum Arzt* (đến bác sĩ). Dù zum Arzt nói hướng đến, zu vẫn dùng Dativ; quy tắc Wo/Wohin không áp cho mọi giới từ.'),
('*Das Essen schmeckt mir. Das Buch gehört meinem Bruder.*', '*Das Essen schmeckt mir.* (Món ăn hợp khẩu vị tôi.) *Das Buch gehört meinem Bruder.* (Sách thuộc về anh/em trai tôi.) Không phải mọi Dativ đều là người nhận một vật.'),
('*Ich schicke meiner Mutter eine Karte.*', '*Ich schicke meiner Mutter eine Karte.* (Tôi gửi mẹ một tấm thiệp.) Vật được gửi là Akkusativ, người nhận là Dativ; đừng đổi vật thành Nominativ chỉ vì câu có Dativ.'),
('*Ich bin in der Stadt*.', '*Ich bin in der Stadt.* (Tôi ở trong thành phố.)'),
('Nếu cả hai tân ngữ là danh từ, Dativ thường đứng trước Akkusativ:', 'Trong trật tự trung tính, nếu cả hai tân ngữ là danh từ, Dativ thường đứng trước Akkusativ:'),
('Nếu Akkusativ là đại từ, nó đứng trước: *Ich gebe ihn dem Kind.*', 'Nếu Akkusativ là đại từ không nhấn, thường đặt trước danh từ Dativ: *Ich gebe ihn dem Kind.* (Tôi đưa nó, tức quả táo đã nói, cho đứa trẻ.) Trọng tâm/ngữ cảnh có thể đổi thứ tự, nên đây là mẫu nhập môn, không phải luật mọi câu.'),
('## Danh từ đặc biệt: nhóm -n', '## Dativ số nhiều và nhóm danh từ -n'),
('Một số danh từ giống đực có đuôi', 'Dativ số nhiều thường thêm n vào dạng số nhiều chưa tận cùng n/s: *die Kinder → mit den Kindern* (những đứa trẻ → với những đứa trẻ). Đã có n thì không thêm: *mit den Frauen* (với những người phụ nữ); đuôi s giữ nguyên: *mit den Autos* (bằng các ô tô).\n\nKhác với quy tắc số nhiều, một số danh từ giống đực có đuôi'),
('*der Student → den Studenten → dem Studenten*; *der Tourist → den Touristen*; *der Junge → den Jungen*.', '*der Student → den Studenten → dem Studenten* (sinh viên nam ở Nom./Akk./Dat. số ít); *der Tourist → den Touristen* (du khách nam); *der Junge → den Jungen* (cậu bé).'),
('*Ich helfe dem Mann* (helfen + Dativ).', '*Ich helfe dem Mann* (Tôi giúp người đàn ông; helfen + Dativ).'),
('*mit den Freunden*.', '*mit den Freunden* (với những người bạn); không thêm n nữa vào Frauen hoặc Autos.'),
],
'personal-pronouns':[
('Điều đáng nhớ: **er** chỉ đổi ở Akkusativ (ihn) và Dativ (ihm). **sie, es, wir, ihr, sie** ở Akkusativ không đổi hoặc đổi rất ít.', 'So với Nominativ, ở Akkusativ **ich → mich, du → dich, er → ihn, wir → uns, ihr → euch** đều đổi dạng. sie (cô ấy/họ), es và Sie giữ dạng trong cột Akkusativ. Không học mẹo “chỉ er đổi” hoặc coi wir/ihr gần như không đổi.'),
('Đại từ khớp **giống ngữ pháp** của danh từ, không phải giới tính thật:', 'Với các đồ vật trong ví dụ, đại từ theo **giống ngữ pháp** của danh từ đã nhắc. Với người và diễn ngôn dài còn có lựa chọn theo người được nói tới; không biến thành luật cấm mọi cách quy chiếu theo giới tính tự nhiên:'),
('*Die Lampe ist schön. **Sie** kostet 20 Euro.*', '*Die Lampe ist schön. **Sie** kostet 20 Euro.* (Cái đèn đẹp. Nó giá 20 euro; giá giả định để luyện câu.)'),
('*Das Buch ist gut. **Es** ist spannend.*', '*Das Buch ist gut. **Es** ist spannend.* (Cuốn sách hay. Nó hấp dẫn.)'),
('*Ich sehe die Lampe. Ich sehe **sie**.*', '*Ich sehe die Lampe. Ich sehe **sie**.* (Tôi thấy cái đèn. Tôi thấy nó.)'),
('một hoặc nhiều người cần lịch sự (người lạ, cấp trên, khách hàng).', 'một hoặc nhiều người trong cách xưng hô lịch sự; chọn theo quan hệ và quy ước, không chỉ tuổi hoặc chức vụ.'),
('*Wie heißt du?* (với bạn) / *Wie heißen Sie?* (với người lạ). *Habt ihr Zeit?* (với nhóm bạn) / *Haben Sie Zeit?*', '*Wie heißt du?* (Bạn tên gì?) / *Wie heißen Sie?* (Ông/bà tên gì?). *Habt ihr Zeit?* (Các bạn có thời gian không?) / *Haben Sie Zeit?* (Ông/bà/các vị có thời gian không?). Chữ hoa đầu câu chưa đủ để phân biệt Sie/sie; dùng cả động từ và ngữ cảnh.'),
('1. **Danh từ + danh từ**: Dativ trước Akkusativ: *Ich gebe dem Kind einen Apfel.*', 'Các mẫu sau là **thứ tự trung tính**, đặc biệt khi đại từ không nhấn; không chấm mọi thứ tự khác sai tuyệt đối.\n\n1. **Danh từ + danh từ**: Dativ thường trước Akkusativ: *Ich gebe dem Kind einen Apfel.* (Tôi đưa đứa trẻ một quả táo.)'),
('*Ich gebe ihn ihm.*', '*Ich gebe ihn ihm.* (Tôi đưa nó cho anh ấy; ihn chỉ quả táo đã nói, ihm chỉ người nhận nam.)'),
('*Ich gebe ihm einen Apfel.* / *Ich gebe ihn dem Kind.*', '*Ich gebe ihm einen Apfel.* (Tôi đưa anh ấy một quả táo.) / *Ich gebe ihn dem Kind.* (Tôi đưa quả táo đã nói cho đứa trẻ.)'),
('Với động từ phản thân như **sich freuen, sich beeilen, sich verspäten**:', 'Phần mở rộng này học sau bảng cách và động từ cơ bản. Với **sich freuen, sich beeilen, sich verspäten** (vui, vội, đến muộn):'),
('*Ich freue mich. Du freust dich. Er freut sich. Wir freuen uns.*', '*Ich freue mich.* (Tôi vui.) *Du freust dich.* (Bạn vui.) *Er freut sich.* (Anh ấy vui.) *Wir freuen uns.* (Chúng tôi vui.)'),
('Đại từ phản thân giống Akkusativ, trừ ngôi er/sie/es/Sie/sie là **sich**.', 'Các mẫu phản thân trên dùng Akkusativ; không phải mọi phản thân đều Akkusativ. So *Ich wasche mich.* (Tôi tắm/rửa người.) với *Ich wasche mir die Hände.* (Tôi rửa tay; mir ở Dativ, die Hände ở Akkusativ). Ngôi thứ ba và Sie dùng sich cho các mẫu phản thân; ngôi ich/du có thể cần mich/dich hoặc mir/dir theo cấu trúc. Câu Perfekt phía trên chỉ để nhận diện nếu chưa học thì này.'),
('Chia đuôi như ein:', 'Từ sở hữu trước danh từ chia theo mẫu ein; euer thường thành eure/euren khi thêm đuôi:'),
('*mein Bruder – meine Schwester – meinen Bruder – meinem Bruder*.', '*mein Bruder – meine Schwester – meinen Bruder – meinem Bruder* (anh/em trai tôi – chị/em gái tôi – anh/em trai tôi ở Akkusativ – ở Dativ).'),
('*Sein* nghĩa "của anh ấy" chứ không phải động từ sein.', '*sein* trước danh từ có thể nghĩa “của anh ấy/của nó” theo chủ sở hữu; phân biệt với động từ sein (là/ở) bằng chức năng trong câu.'),
],
'prepositions':[
('Mỗi giới từ trong tiếng Đức **đòi một cách** cho danh từ theo sau.', 'Giới từ chi phối cách của cụm danh từ/đại từ đi kèm; một số giới từ có thể dùng với nhiều cách tùy nghĩa/cấu trúc, nên không phải mỗi giới từ chỉ có đúng một cách trong mọi lần dùng.'),
('Nhớ theo cụm **für, ohne, durch, gegen, um, bis**.', 'Nhớ nhóm cơ bản **für, ohne, durch, gegen, um**. bis cần đọc theo cấu trúc: *bis 17 Uhr* (đến 17 giờ), nhưng *bis zum Bahnhof* (đến tận nhà ga) có zu + Dativ. Không nhìn bis rồi bắt mạo từ trong mọi cụm phía sau đổi sang Akkusativ.'),
('*Ich gehe zum Bahnhof. Ich bin im Büro. Wir gehen ins Kino. Am Montag arbeite ich beim Kunden.*', '*Ich gehe zum Bahnhof.* (Tôi đi tới nhà ga.) *Ich bin im Büro.* (Tôi ở văn phòng.) *Wir gehen ins Kino.* (Chúng tôi đi vào rạp/xem phim.) *Am Montag arbeite ich beim Kunden.* (Thứ Hai tôi làm việc tại chỗ khách hàng.)'),
('**Wo?** (ở đâu, vị trí đứng yên)', '**Wo?** (ở đâu, gồm cả nơi diễn ra một chuyển động)'),
('**Wohin?** (đi đâu, chuyển động có hướng)', '**Wohin?** (tới đâu, đích đến/thay đổi vị trí được cụm giới từ biểu thị)'),
('*Das Buch liegt auf dem Tisch.* | *Ich lege das Buch auf den Tisch.*', '*Das Buch liegt auf dem Tisch.* (Sách nằm trên bàn.) | *Ich lege das Buch auf den Tisch.* (Tôi đặt sách lên bàn.)'),
('*Das Bild hängt an der Wand.* | *Ich hänge das Bild an die Wand.*', '*Das Bild hängt an der Wand.* (Tranh treo trên tường.) | *Ich hänge das Bild an die Wand.* (Tôi treo tranh lên tường.)'),
('*Das Auto steht vor dem Haus.* | *Ich fahre das Auto vor das Haus.*', '*Das Auto steht vor dem Haus.* (Ô tô ở trước nhà.) | *Ich fahre das Auto vor das Haus.* (Tôi lái ô tô tới trước nhà.)'),
('*Die Post ist neben der Bank.* | *Er stellt sich neben die Tür.*', '*Die Post ist neben der Bank.* (Bưu điện ở cạnh ngân hàng.) | *Er stellt sich neben die Tür.* (Anh ấy tới đứng cạnh cửa.)'),
('Bài tập mẹo: nếu câu có thể hỏi', 'Chỉ áp dụng cặp câu hỏi này cho **nghĩa không gian của giới từ hai chiều**. *Ich laufe im Park.* (Tôi chạy trong công viên.) vẫn Dativ vì công viên là nơi chạy; *Ich laufe in den Park.* (Tôi chạy vào công viên.) là Akkusativ vì cụm chỉ đích đến.\n\nBài tập mẹo trong phạm vi đó: nếu câu có thể hỏi'),
('- **an + Dativ** thời gian: *am Montag, am Abend, am Wochenende.*', '- **an + Dativ** thời gian: *am Montag, am Abend, am Wochenende* (thứ Hai, buổi tối, cuối tuần).'),
('*im Juli, im Winter, in einer Woche* (một tuần nữa).', '*im Juli, im Winter, in einer Woche* (tháng Bảy, mùa đông, một tuần nữa).'),
('*Wir sprechen über das Wetter.*', '*Wir sprechen über das Wetter.* (Chúng tôi nói về thời tiết.)'),
('*Ich warte auf den Bus.*', '*Ich warte auf den Bus.* (Tôi đợi xe buýt.) Đang đứng yên vẫn có Akkusativ trong cụm cố định này; không dùng Wo/Wohin cho mọi nghĩa.'),
('*am Montag, am 5. Mai, am Morgen*', '*am Montag, am 5. Mai, am Morgen* (thứ Hai, ngày 5 tháng Năm, buổi sáng; riêng ban đêm thường in der Nacht)'),
('*um acht Uhr*', '*um acht Uhr* (lúc tám giờ)'),
('*im Januar, im Sommer*', '*im Januar, im Sommer* (tháng Một, mùa hè)'),
('*von 9 bis 17 Uhr*', '*von 9 bis 17 Uhr* (từ 9 đến 17 giờ)'),
('*seit einem Monat*', '*seit einem Monat* (từ một tháng trước đến mốc đang nói, thường đến nay)'),
('*Ich fahre nach Berlin. Ich wohne in Berlin.*', '*Ich fahre nach Berlin. Ich wohne in Berlin.* (Tôi đi Berlin. Tôi sống ở Berlin.)'),
('*Ich gehe zum Arzt. Ich bin beim Arzt.*', '*Ich gehe zum Arzt. Ich bin beim Arzt.* (Tôi đến bác sĩ. Tôi đang ở chỗ bác sĩ.)'),
('*Ich gehe nach Hause. Ich bin zu Hause.*', '*Ich gehe nach Hause. Ich bin zu Hause.* (Tôi về nhà. Tôi ở nhà.)'),
('*Ich gehe ins Kino. Ich bin im Kino.*', '*Ich gehe ins Kino. Ich bin im Kino.* (Tôi đi vào rạp/xem phim. Tôi ở trong rạp.)'),
('3. *Ich gehe in der Stadt* → *Ich gehe in die Stadt* (hướng đi).', '3. Nếu muốn nói **đi vào** thành phố, dùng *Ich gehe in die Stadt.* (Tôi đi vào thành phố.) Không tự chấm *Ich gehe in der Stadt.* sai: nó có thể miêu tả đi bộ bên trong thành phố. Hãy đọc nghĩa cần nói trước khi chọn cách.'),
],
'negation':[
('Chọn đúng là một trong những điểm chấm điểm quen thuộc ở trình độ A1.', 'Mục tiêu đầu tiên là nói rõ điều bị phủ định trong một tình huống cụ thể, không chỉ áp mẹo “danh từ hay không phải danh từ”.'),
('Mẹo ngắn: nếu câu khẳng định có', 'Mẹo cho **phủ định trung tính** trong các mẫu này: nếu câu khẳng định có'),
('*Ich arbeite nicht. Er ist nicht müde.*', '*Ich arbeite nicht. Er ist nicht müde.* (Tôi không làm việc. Anh ấy không mệt.)'),
('**kein** chia giống mạo từ **ein**:', '**kein** dùng mẫu đuôi như ein ở số ít, đồng thời có dạng số nhiều eigene như bảng; ein không có dạng số nhiều tương ứng:'),
('eigene như bảng', 'riêng như bảng'),
('Phủ định **cả câu**: *nicht* đứng **cuối câu** (trước Partizip II/động từ tách nếu có).', 'Phủ định **cả câu**: vị trí không chỉ là chữ cuối cùng. Trong hai mẫu ngắn dưới, nicht đứng cuối; với bổ ngữ nơi chốn, tính từ vị ngữ hoặc khung động từ, nó thường đứng trước phần đó: *Ich wohne nicht in Berlin.* (Tôi không sống ở Berlin.)'),
('*Das Auto ist nicht neu. Ich komme nicht oft.*', '*Das Auto ist nicht neu. Ich komme nicht oft.* (Ô tô không mới. Tôi không đến thường xuyên.)'),
('*Ich fahre nicht nach Berlin, sondern nach Köln.*', '*Ich fahre nicht nach Berlin, sondern nach Köln.* (Tôi không đi Berlin mà đi Köln.)'),
('*Ich habe ihn gestern nicht gesehen.* *Ich rufe dich nicht an.* *Ich kann heute nicht kommen.*', '*Ich habe ihn gestern nicht gesehen.* (Hôm qua tôi không thấy anh ấy.) *Ich rufe dich nicht an.* (Tôi không gọi bạn.) *Ich kann heute nicht kommen.* (Hôm nay tôi không thể đến.) Nếu chưa học Perfekt/modal/tách, chỉ nhận vị trí không tự chia các dạng này.'),
('## nicht ... sondern', '## Phủ định trung tính và đối chiếu'),
('**sondern** (mà là) đi sau phủ định', 'Với nghề không bổ nghĩa, câu trung tính thường là *Er ist kein Lehrer.* (Anh ấy không phải giáo viên.) Nhưng *Er ist nicht Lehrer, sondern Arzt.* (Anh ấy không phải giáo viên mà là bác sĩ.) có ngữ cảnh đối chiếu; không chấm nicht Lehrer sai tuyệt đối. Tương tự, nicht có thể tập trung vào một lượng hoặc một lựa chọn; bảng nhập môn không liệt kê mọi cách nhấn.\n\n**sondern** (mà là) đi sau phủ định'),
('*Ich finde meinen Schlüssel nirgends.*', '*Ich finde meinen Schlüssel nirgends.* (Tôi không tìm thấy chìa khóa ở đâu cả.)'),
('Khi đã có một từ phủ định như *nie, nichts, kein*, không thêm một từ phủ định nữa: nói *Ich habe nichts gesagt* (Tôi không nói gì), không nói *Ich habe nicht nichts gesagt*.', 'Nếu chỉ muốn phủ định một lần, không thêm nicht để “nhấn mạnh” sau *nie, nichts, kein* (không bao giờ, không gì, không có). *Ich habe nichts gesagt.* (Tôi không nói gì.) khác *Ich habe nicht nichts gesagt.* (Không phải tôi không nói gì; tôi có nói gì đó.) Phủ định kép có thể có nghĩa riêng; đây không phải cấm mọi câu chứa hai yếu tố phủ định.'),
('Câu hỏi *Hast du keinen Hunger?* được trả lời', 'Câu hỏi *Hast du keinen Hunger?* (Bạn không đói à?) có thể được trả lời rõ ràng'),
('1. *Ich habe nicht Zeit* → *Ich habe keine Zeit.*', '1. Khi chỉ nói không có thời gian một cách trung tính, chọn *Ich habe keine Zeit.* (Tôi không có thời gian.) Câu đối chiếu tập trung có thể dùng nicht; đừng biến mẫu ôn này thành lệnh cấm mọi nicht trước danh từ trống mạo từ.'),
],
}
PRACTICE={
'cases-overview':'''## Thực hành: bàn giao bưu kiện

Trong tình huống giả, cô nhân viên đưa một bưu kiện cho một khách hàng nam. Dùng *die Mitarbeiterin* (nhân viên nữ), *der Kunde* (khách hàng nam), *das Paket* (bưu kiện). Mẫu: *Die Mitarbeiterin gibt dem Kunden das Paket.* (Nhân viên nữ đưa bưu kiện cho khách hàng.) Mitarbeiterin là chủ ngữ, dem Kunden là người nhận, das Paket là vật được đưa; Kunde thuộc nhóm danh từ có thêm n ngoài Nominativ số ít.

Đổi người nhận thành mẹ: *Die Mitarbeiterin gibt der Mutter das Paket.* (Nhân viên nữ đưa bưu kiện cho người mẹ.) Đổi vật thành một lá thư: *Die Mitarbeiterin gibt der Mutter einen Brief.* (Nhân viên nữ đưa người mẹ một lá thư.) Hỏi riêng *Wem?* (Cho ai?) và *Was?* (Cái gì?) rồi đánh dấu mạo từ, không quyết định cách chỉ bằng thứ tự đứng.

Tự kiểm ba câu có người nhận Dativ và vật Akkusativ; chủ ngữ vẫn Nominativ. Nếu chưa học danh từ nhóm n, dùng mẫu dem Mann (người đàn ông) trước rồi quay lại khách hàng. Đây là luyện cấu trúc, không phải quy trình giao nhận pháp lý hay dữ liệu khách thật.
''',
'personal-pronouns':'''## Thực hành: tránh lặp danh từ trong tin nhắn

Ba đồ vật đã biết: *der Ordner* (bìa hồ sơ), *die Maus* (chuột máy tính), *das Heft* (vở). Viết lần lượt *Der Ordner ist hier. Ich brauche ihn.* (Bìa hồ sơ ở đây. Tôi cần nó.) *Die Maus ist hier. Ich brauche sie.* (Chuột ở đây. Tôi cần nó.) *Das Heft ist hier. Ich brauche es.* (Vở ở đây. Tôi cần nó.) Đại từ dựa vào danh từ và cách cần dùng, không dịch mọi “nó” thành es.

Nhờ một bạn giúp: *Kannst du mir helfen?* (Bạn có thể giúp tôi không?) Nhờ nhiều bạn: *Könnt ihr uns helfen?* (Các bạn có thể giúp chúng tôi không?) Sau helfen, ich/wir chuyển mir/uns; cách chia können chỉ là mẫu để nhận diện nếu chưa học modal.

Tự kiểm năm lượt đủ tiền ngữ rõ và không đổi ngôi người được giúp. Viết thêm một câu xưng Sie nếu đúng quan hệ giao tiếp; giữ dạng viết hoa trong lời nhắn lịch sự. Nếu đại từ không rõ chỉ vật nào, nhắc lại danh từ; tránh lặp từ không quan trọng bằng việc người đọc hiểu đúng.
''',
'prepositions':'''## Thực hành: ghi lại đường đi, không đoán theo động từ

Tình huống giả có ba chặng: đi tới nhà ga, đi vào công viên, rồi chạy bên trong công viên. Mẫu: *Ich gehe zum Bahnhof.* (Tôi đi tới nhà ga.) *Dann gehe ich in den Park.* (Sau đó tôi đi vào công viên.) *Ich laufe im Park.* (Tôi chạy trong công viên.) Chặng một có đích đến nhưng zu dùng Dativ; hai chặng sau dùng in với hai ý nghĩa khác nhau.

Thêm địa điểm chờ: *Ich warte an der Haltestelle auf den Bus.* (Tôi đợi xe buýt tại điểm dừng.) an der Haltestelle chỉ nơi chờ, auf den Bus là cụm đối tượng chờ cố định. Người đang đứng yên vẫn dùng Akkusativ trong auf den Bus.

Tự kiểm bốn câu: gạch từng cụm giới từ, ghi giới từ, cách, nghĩa nơi/đích/cụm cố định và dạng rút gọn nếu có. Không dùng chữ “có đi” hay “đứng yên” làm đáp án thay cho phân tích. Khi kẹt, tra cả cụm warten auf chứ không chỉ tra auf riêng.
''',
'negation':'''## Thực hành: sửa hiểu nhầm về một cuộc hẹn

Hồ sơ giả: Lea chưa ăn, vẫn đói, không có ô tô; cuộc hẹn ở Köln chứ không phải Berlin. Viết bốn câu phù hợp: *Lea hat noch nicht gegessen.* (Lea chưa ăn.) *Sie hat Hunger.* (Cô ấy đói.) *Sie hat kein Auto.* (Cô ấy không có ô tô.) *Der Termin ist nicht in Berlin, sondern in Köln.* (Cuộc hẹn không ở Berlin mà ở Köln.) Dạng gegessen chỉ dùng theo mẫu nếu chưa học Perfekt.

Bạn hỏi *Hast du keinen Hunger?* (Bạn không đói à?). Trong vai Lea, đáp *Doch, ich habe Hunger.* (Có chứ, tôi đói.) Nếu đổi hồ sơ thành không còn đói, phải đổi cả đáp án và nội dung: *Nein, ich habe keinen Hunger mehr.* (Không, tôi không còn đói nữa.)

Tự kiểm bốn dữ kiện không mâu thuẫn và một lời đáp đúng vai. Giải thích vì sao noch nicht (chưa) khác nicht mehr (không còn), không hoán đổi chúng chỉ vì đều có nicht. Không gọi mọi cách dùng ja trong hội thoại là sai ngữ pháp; doch ở đây giúp phản bác phủ định rõ ràng.
''',
}
TAILS={
'cases-overview':('cases-patterns-and-practice','Chọn cách theo động từ và thực hành bàn giao','Động từ, giới từ và dạng danh từ giúp chọn cách; luyện câu có người nhận và vật được đưa.'),
'personal-pronouns':('pronoun-order-and-reflexives','Thứ tự đại từ, sở hữu và phản thân','Mẫu thứ tự trung tính, đại từ phản thân có hai cách và thực hành quy chiếu rõ ràng.'),
'prepositions':('prepositions-context-and-practice','Giới từ theo nghĩa không gian, thời gian và cụm cố định','Chọn cách theo nơi, đích đến và mẫu từ; chuyển sang bốn chặng của một hành trình giả.'),
'negation':('negation-scope-and-practice','Phạm vi phủ định, đối chiếu và lời đáp','Phân biệt phủ định trung tính với đối chiếu, phủ định kép có nghĩa riêng và cách trả lời rõ ràng.'),
}
def main():
    target=E/'cases-library-review.json';assert not target.exists(),'Already applied'
    rows=[];writes=[];path=R/'path.yaml';pathbefore=path.read_text(encoding='utf-8');pathafter=pathbefore
    for slug,edits in EDITS.items():
        p=R/'library'/(slug+'.md');before=p.read_text(encoding='utf-8');reviewed=before
        for old,new in edits:
            assert reviewed.count(old)==1,(slug,old,reviewed.count(old));reviewed=reviewed.replace(old,new)
        reviewed=reviewed.rstrip()+'\n\n'+PRACTICE[slug].strip()+'\n'
        _,front,body=reviewed.split('---',2);meta=yaml.safe_load(front);tail,title,summary=TAILS[slug]
        candidates=[]
        for m in re.finditer(r'^#{2,3} ',body,re.M):
            n1,n2=len(body[:m.start()].split()),len(body[m.start():].split())
            if 410<=n1<=835 and 410<=n2<=835:candidates.append((abs(n1-n2),m.start()))
        assert candidates,(slug,len(body.split()));_,cut=min(candidates);head,rest=body[:cut],body[cut:]
        first='---'+front+'---'+head.rstrip()+f'\n\nĐọc tiếp: [{title}](/library/de/{tail}).\n'
        tailmeta={**meta,'title':title,'summary':summary,'minutes':8,'order':meta['order']+0.1}
        second='---\n'+yaml.safe_dump(tailmeta,allow_unicode=True,sort_keys=False).strip()+'\n---\n\n# '+title+f'\n\nBài này nối tiếp [{meta["title"]}](/library/de/{slug}); học bảng và mẫu cơ bản ở phần trước rồi mới làm phần áp dụng.\n\n'+rest.rstrip()+'\n'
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
