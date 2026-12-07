"""Append eight original B5 contexts with distinct,source-grounded reading tasks."""
from pathlib import Path
import copy,hashlib,json,yaml
from question_review_state import verified_bank
from add_b1_questions import item
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence';T=[]
POSITIONS=[0,2,1,3,2,0,3,1,1,3,0,2,3,1,2,0,0,3,2,1,2,1,0,3,1,0,3,2,3,2,1,0]
PASSAGES={
'G':'Im Nachbarschaftshaus können Sie am Dienstag von 16 bis 18 Uhr Werkzeuge ausleihen. Die Rückgabe ist am Mittwoch von 8 bis 10 Uhr nur am Seiteneingang möglich. Am Haupteingang nimmt niemand Werkzeuge an. Am Mittwoch gibt es keine Ausleihe. Wenn Sie die Werkzeuge am Mittwoch nicht zurückbringen können, rufen Sie bis Dienstag, 18 Uhr, Frau Lehmann an. Am Telefon vereinbaren Sie einen anderen Rückgabetermin. Es ist keine Rückgabe, wenn Sie die Werkzeuge nur vor die Tür legen.',
'H':'Für das Treffen am Samstag bereitet Hanna den Vortrag vor. Milo trägt den Beamer in den Raum, aber er hält den Vortrag nicht. Die Rezepte schickt Hanna am Freitag per E-Mail. Der Einkauf ist Leas Aufgabe. Milo kann Lea beim Tragen helfen, wenn er am Freitag nach 16 Uhr Zeit hat. Lea hat noch keine Zusage von Milo. Das Essen beginnt am Samstag um 12 Uhr. Die Helfer kommen um 11 Uhr. Die Gäste müssen nichts mitbringen.',
'I':'Beim einfachen Fahrradkurs am Sonntag können Personen ab zwölf Jahren allein teilnehmen. Kinder von acht bis elf Jahren kommen mit einem Erwachsenen. Für Kinder unter acht Jahren gibt es in diesem Kurs keinen Platz. Einen Helm bringen alle mit. Ein Fahrrad kann man am Ort bekommen, aber nur nach vorheriger Anmeldung. Die Anmeldung für ein Fahrrad ist bis Freitag, 12 Uhr, möglich. Für eigene Fahrräder braucht man diese Zusatzanmeldung nicht. Der Kursleiter weiß noch nicht, wie viele Leihfahrräder frei werden.',
'J':'Für das Nachbarschaftsfest füllen Sie ein Onlineformular aus. Mit Speichern bleibt Ihr Text als Entwurf gespeichert; er ist noch nicht beim Büro. Mit Absenden geht das Formular an das Büro. Danach kommt eine automatische E-Mail, die nur den Eingang bestätigt. Das Team prüft, ob die Tische frei sind. Erst eine zweite E-Mail nennt, ob Sie die Tische bekommen. Wenn Sie nach dem Absenden etwas ändern möchten, antworten Sie auf die erste E-Mail. Ein neuer Entwurf ersetzt die Informationen beim Büro nicht.',
'K':'Der Lesenachmittag ist für Samstag im Park geplant. Bei Regen oder starkem Wind treffen wir uns in der Bibliothek. Wenn es nicht regnet und es keinen starken Wind gibt, bleiben wir im Park. Am Freitag um 18 Uhr veröffentlichen wir den Ort für Samstag auf der Webseite. Die E-Mail vom Montag mit dem Ort Park ist nur der alte Plan. Bitte fragen Sie am Samstag nicht im Café nach; das Café organisiert die Veranstaltung nicht. Für den Bibliotheksraum können wir höchstens zwanzig Personen einlassen.',
'L':'Nachricht von Rita am Montag: Am Sonntag bauen wir die Tische um 9 Uhr im Hof auf. Samir holt vorher die Getränke ab. Nachricht von Rita am Donnerstag: Samir kann am Sonntag nicht kommen. Sophia holt jetzt die Getränke ab. Der Aufbau beginnt eine Stunde später, also um 10 Uhr. Der Ort bleibt der Hof. Die alte Nachricht mit 9 Uhr gilt nicht mehr. Wenn Sie nur die Getränke bringen, müssen Sie nicht beim Aufbau helfen. Die Gäste kommen um 12 Uhr.',
'M':'Zwei Kursteilnehmer beschreiben ihren Lernort. Ida: Zu Hause kann ich mich gut konzentrieren, wenn die Kinder in der Schule sind. Abends ist es zu Hause laut. Deshalb lerne ich abends in der Bibliothek. Dort darf man nicht telefonieren. Paul: In der Bibliothek finde ich gute Bücher. Weil ich beim Lernen laut sprechen muss, lerne ich abends lieber im Kursraum, wenn er frei ist. Ich weiß noch nicht, ob ich ihn am Dienstag nutzen kann. Beide wollen am Dienstag lernen. Sie haben noch keinen gemeinsamen Lernort vereinbart.',
'N':'Für die Hausaufgabe geben Sie einen kurzen Text und ein Bild ab. Den Text schreiben Sie selbst. Für das Bild dürfen Sie eigene Fotos oder die Bilder aus dem Kursordner benutzen. Bilder aus anderen Internetquellen sind in dieser Aufgabe nicht erlaubt. Schreiben Sie unter das Bild, woher es kommt. Beide Teile müssen bis Mittwoch, 18 Uhr, per E-Mail bei Frau Wagner sein. Wenn Sie nur einen Text schicken, haben Sie die Aufgabe nicht vollständig abgegeben. Sie können den Text direkt in die E-Mail schreiben. Das Bild schicken Sie als Anhang. Bringen Sie keine Papierkopie zum Unterricht mit.',
}
GLOSSES={
'G':'Nachbarschaftshaus = trung tâm khu dân cư; Werkzeuge = dụng cụ; Ausleihe = việc cho mượn; Rückgabe = việc trả; Seiteneingang/Haupteingang = cửa bên/cửa chính; vor die Tür legen = đặt trước cửa.',
'H':'Vortrag = bài trình bày; einen Vortrag halten = trình bày bài nói; Beamer = máy chiếu; Rezepte = công thức nấu ăn; Zusage = lời nhận lời.',
'I':'Erwachsener = người lớn; Helm = mũ bảo hiểm; eigene = của mình; Leihfahrrad = xe đạp cho mượn; Zusatzanmeldung = đăng ký bổ sung.',
'J':'ein Formular ausfüllen = điền biểu mẫu; Onlineformular = biểu mẫu trực tuyến; Speichern = Lưu; Entwurf = bản nháp; Absenden = Gửi; Eingang = việc nhận được; ersetzen = thay thế.',
'K':'Lesenachmittag = buổi đọc sách chiều; veröffentlichen = công bố; Veranstaltung = sự kiện; höchstens = tối đa; einlassen = cho vào.',
'L':'aufbauen/Aufbau = dựng hoặc sắp bàn/công việc dựng hoặc sắp bàn; Hof = sân; gilt nicht mehr = không còn áp dụng.',
'M':'sich konzentrieren = tập trung; nutzen = sử dụng; gemeinsam = chung.',
'N':'abgeben = nộp; Kursordner = thư mục tài liệu khóa học; vollständig = đầy đủ; Anhang = tệp đính kèm; Papierkopie = bản in giấy.',
}

def task(group,level,prompt,correct,wrong,why,target,novelty):
    answer=POSITIONS[len(T)];options=list(wrong);options.insert(answer,correct)
    stem=f'Văn bản giả {group}:\n{PASSAGES[group]}\nChú giải: {GLOSSES[group]}\n\n{prompt}'
    entry=item(level,stem,options,answer,why,'reading-practice',target,'library/reading-evidence-and-short-texts.md',novelty)
    entry['primary_stage']='B5';entry['passage_group']=group;T.append(entry)

task('G',2,'Một người tới thứ Tư lúc 9 giờ. Trong khung này, dịch vụ nào được nêu là có thể làm và tại cửa nào?',
     'Trả dụng cụ tại cửa bên; không phải đến mượn dụng cụ mới.',
     ['Mượn dụng cụ mới tại cửa chính.','Cả mượn lẫn trả đều thực hiện ở cửa chính.','Trả dụng cụ ở bất kỳ cửa nào vì đang trong giờ.'],
     'Thứ Tư8–10 là Rückgabe chỉ tại Seiteneingang; đoạn nói rõ thứ Tư không có Ausleihe. Đúng khung giờ chưa đủ nếu chọn sai dịch vụ hoặc cửa. Đây là lịch giả của văn bản, không phải quy trình chung của mọi trung tâm.',
     'Phân biệt giờ cho từng dịch vụ và địa điểm tiếp nhận, không gộp giờ thành mọi dịch vụ',
     'R4/R5 cũ lấy giờ mở và thời hạn mượn ở thư viện. Câu này cần phối hợp loại dịch vụ, ngày và cửa trong hai quy trình khác nhau, không đổi số giờ của cùng câu mở cửa.')
task('G',2,'Nếu đã biết không thể trả dụng cụ vào thứ Tư, người mượn được yêu cầu liên hệ thế nào?',
     'Gọi Frau Lehmann chậm nhất18giờ thứ Ba để thỏa thuận một lịch trả khác.',
     ['Chờ qua10giờ thứ Tư rồi để dụng cụ trước cửa.','Chỉ viết tên lên dụng cụ và tự chọn ngày trả mới.','Gọi bất kỳ người nào ở cửa chính vào thứ Tư để mượn thêm.'],
     'Rufen Sie bis Dienstag,18Uhr,...an nêu cách và hạn liên hệ. Mục đích là vereinbaren...einen anderen Rückgabetermin: thỏa thuận lịch trả khác. Không biến việc có ngoại lệ cần thỏa thuận thành tự đổi lịch hoặc đặt đồ trước cửa.',
     'Đọc hành động liên hệ trước hạn để xử lý việc không làm được ở mốc sau',
     'R25 cũ lấy hạn trả lời lời mời. Câu này cần thấy hạn liên hệ nằm trước ngày trả và gắn với việc thỏa thuận ngoại lệ, không chỉ nhận một mốc đồng hồ.')
task('G',3,'Chọn kế hoạch tuân thủ đủ ngày, dịch vụ và lối tiếp nhận mà không cần xin ngoại lệ.',
     'Mượn thứ Ba17giờ; trả thứ Tư9giờ tại cửa bên.',
     ['Mượn thứ Tư9giờ; trả ngay tại cửa chính.','Mượn thứ Ba17giờ; để trước cửa chính thứ Tư9giờ.','Mượn thứ Ba17giờ; tự trả thứ Năm9giờ vì mọi ngày đều mở.'],
     '17giờ thứ Ba thuộc16–18 dành cho mượn. 9giờ thứ Tư thuộc8–10 dành cho trả và phải ở cửa bên. Để trước cửa không đủ; thứ Năm chưa là lịch đã thỏa thuận. Phương án đúng kết hợp cả hai công đoạn, không chỉ tìm một giờ có trong bảng.',
     'Áp dụng hai quy trình liên tiếp với cửa tiếp nhận và điều kiện không cần ngoại lệ',
     'R42 cũ chọn cách sắp xếp vào nhà để sửa chữa. Ở đây hai công đoạn mượn/trả có lịch và cửa riêng, không phải một câu đổi tên chìa khóa trong cùng hướng dẫn vào nhà.')
task('G',3,'Quy định gọi điện xin lịch trả khác cho phép suy ra điều nào về việc mượn dụng cụ mới vào thứ Tư?',
     'Không có mở rộng đó; ngoại lệ đang nói về lịch trả, còn thứ Tư vẫn được ghi không cho mượn.',
     ['Mọi cuộc gọi đều tự mở thêm giờ mượn vào thứ Tư.','Đã có ngoại lệ trả thì mọi dịch vụ đều chuyển sang cửa chính.','Không ai được trả dụng cụ vào thứ Tư vì đã có cách gọi điện.'],
     'Anderen Rückgabetermin giới hạn đối tượng ngoại lệ ở việc trả. Nó không xóa Am Mittwoch gibt es keine Ausleihe. Đồng thời lịch trả thường thứ Tư vẫn tồn tại; việc có lựa chọn liên hệ không cấm lịch thường.',
     'Giữ phạm vi ngoại lệ ở đúng dịch vụ, không mở rộng hoặc xóa quy trình khác',
     'Các câu giờ cũ chưa kiểm ngoại lệ áp cho một dịch vụ trong khi dịch vụ khác có lệnh không cung cấp rõ. Mục tiêu khác câu trước chọn một kế hoạch thường hợp lệ.')

task('H',2,'Ai cần đến11giờ và mốc12giờ gắn với hoạt động nào theo đoạn?',
     'Người hỗ trợ đến11giờ; bữa ăn bắt đầu12giờ.',
     ['Mọi khách đều bắt buộc đến11giờ để ăn.','Bữa ăn bắt đầu11giờ còn người hỗ trợ đến12giờ.','Hanna gửi email công thức lúc12giờ thứ Bảy.'],
     'Die Helfer kommen um11Uhr gắn giờ với nhóm hỗ trợ; Das Essen beginnt...um12Uhr gắn giờ với bữa ăn. Không lấy một mốc áp cho mọi người hoặc chuyển thành giờ gửi công thức.',
     'Gắn hai mốc với nhóm người và hoạt động tương ứng',
     'R58 gắn giờ kết thúc làm của Lea khác giờ đến chưa biết. Ở đây hai mốc đều có hoạt động rõ, cần phân loại vai nhóm hỗ trợ và bữa ăn, không tính một giờ đến thiếu dữ kiện.')
task('H',2,'Việc Milo mang máy chiếu có làm Milo trở thành người trình bày theo thông báo không?',
     'Không; Hanna chuẩn bị bài trình bày, còn đoạn nói Milo không trình bày.',
     ['Có; cứ mang máy chiếu thì phải là diễn giả.','Có; Milo vừa trình bày vừa là người duy nhất gửi công thức.','Không ai được giao việc liên quan bài trình bày.'],
     'Hanna bereitet den Vortrag vor; Milo...hält den Vortrag nicht. Có việc hỗ trợ thiết bị không tự đồng nghĩa đảm nhận nội dung nói. Không chỉ bỏ qua một suy luận chưa nêu: đoạn có phủ định trực tiếp vai trình bày của Milo.',
     'Phân biệt công việc thiết bị với vai trình bày và đọc phủ định vai trực tiếp',
     'R13 cũ hỏi vật cần mang theo. Câu này đã nêu vật và người mang, cần bác bỏ việc đồng nhất vai hỗ trợ với vai trình bày, không hỏi lại tên đồ vật.')
task('H',2,'Công thức được ai gửi, bằng cách nào và vào ngày nào?',
     'Hanna gửi qua email vào thứ Sáu.',
     ['Lea phát bản giấy sau bữa ăn thứ Bảy.','Milo đọc qua điện thoại vào thứ Sáu.','Khách tự lấy ở cửa vào11giờ thứ Bảy.'],
     'Die Rezepte schickt Hanna am Freitag per E-Mail giữ ba trường người/ngày/kênh. Thứ Bảy thuộc buổi gặp, không thay cho ngày gửi; việc Lea mua đồ không đổi người gửi công thức.',
     'Theo dõi người, thời điểm và kênh của một việc chuẩn bị khác buổi gặp',
     'Chưa có câu đọc gán đủ ba trường của việc gửi công thức trước buổi gặp. Không lấy lại một câu hỏi giờ bữa ăn hoặc đồ cần mang bằng cách đổi danh từ.')
task('H',3,'Chọn tóm tắt giữ đúng người chịu trách nhiệm mua đồ và trạng thái Milo có giúp mang hay không.',
     'Lea chịu trách nhiệm mua đồ; Milo chỉ có thể giúp nếu rảnh sau16giờ thứ Sáu, và chưa có lời nhận lời của Milo.',
     ['Milo đã thay Lea chịu trách nhiệm mua đồ và đã hứa chắc đến.','Lea không mua gì vì khách không cần mang đồ.','Hanna phải mang mọi thứ vì gửi công thức qua email.'],
     'Einkauf ist Leas Aufgabe nêu trách nhiệm chính. Wenn...Zeit hat giới hạn việc Milo giúp, còn noch keine Zusage nói rõ chưa có lời nhận. Quy định khách không phải mang đồ không xóa nhiệm vụ mua của Lea hoặc chuyển nó cho Hanna.',
     'Tách trách nhiệm chính, hỗ trợ có điều kiện và trạng thái chưa nhận lời',
     'V109 tách tri thức/khả năng/ý muốn trong phiếu quá khứ. Câu này là phân công giữa ba vai và một điều kiện thời gian, có câu phủ định nhận lời rõ; không chỉ thay gốc modal trong cùng phiếu.')

task('I',2,'Theo riêng quy định giả, bạn10tuổi và người17tuổi tham gia với điều kiện người đi cùng thế nào?',
     'Người10tuổi cần đi cùng người lớn; người17tuổi có thể tham gia một mình.',
     ['Cả hai đều bắt buộc đi một mình.','Người10tuổi được một mình, người17tuổi mới cần người lớn.','Cả hai đều bị loại vì chỉ đúng12tuổi được tham gia.'],
     'Von acht bis elf gồm10, nên cần người lớn đi cùng. Ab zwölf gồm17, không chỉ đúng12. Đây là điều kiện của lớp giả trong văn bản, không phải quy định pháp lý chung về tuổi.',
     'Áp dụng hai khoảng tuổi có giới hạn bao gồm đầu mốc',
     'Ngân hàng chưa có đọc phân loại điều kiện đi cùng theo hai khoảng tuổi. Không lặp so số giờ hoặc mức giá bằng cách đổi con số thành tuổi.')
task('I',2,'Người tham gia mang xe của mình có thể bỏ điều gì, và điều gì vẫn phải mang?',
     'Không cần đăng ký bổ sung để mượn xe, nhưng vẫn phải mang mũ bảo hiểm.',
     ['Không cần mang mũ vì đã có xe riêng.','Không cần làm bất cứ đăng ký nào của khóa học trong mọi trường hợp.','Bắt buộc xin xe mượn dù đã có xe riêng.'],
     'Diese Zusatzanmeldung giới hạn ở việc xin xe mượn. Câu đó không xóa Einen Helm bringen alle mit và cũng không mô tả mọi thủ tục đăng ký khóa học. Không mở rộng một miễn trừ hẹp thành không cần bất kỳ đăng ký nào.',
     'Giới hạn một miễn trừ bổ sung mà không xóa yêu cầu chung',
     'R8/R33 cũ kiểm điều bị cấm trong quảng cáo phòng, không có yêu cầu chung cộng ngoại lệ hẹp. Đây là phân biệt hai lớp yêu cầu trong cùng quy trình.')
task('I',3,'Một trẻ10tuổi đi cùng người lớn, có mũ, xin xe mượn vào thứ Năm. Chỉ từ đoạn này, đã bảo đảm có xe mượn cho em chưa?',
     'Chưa; các điều kiện tuổi/đi cùng/mũ và hạn xin phù hợp, nhưng số xe mượn còn trống chưa biết.',
     ['Đã bảo đảm vì đăng ký trước hạn luôn tạo thêm một xe.','Không được tham gia chỉ vì10nhỏ hơn12, dù có người lớn.','Không cần mũ nếu đang xin xe mượn.'],
     'Thứ Năm trước hạn thứ Sáu12giờ; trẻ thuộc nhóm cần người lớn và đã có người đi cùng/mũ. Nhưng Kursleiter weiß noch nicht,wie viele Leihfahrräder frei werden không cho bảo đảm một xe. Đúng điều kiện xin không tự tạo ra tài nguyên còn trống.',
     'Phối hợp điều kiện tham gia, hạn xin và giới hạn dữ kiện về số xe còn trống',
     'R55 đối chiếu một phòng phù hợp nhưng chưa rõ trống. Câu này có ba lớp tuổi/đi cùng/trang bị và thủ tục xin tài nguyên riêng, không là quảng cáo phòng đổi giá/diện tích.')
task('I',3,'Chọn bộ kết luận đúng cả ba trường hợp:12tuổi có xe riêng,10tuổi,7tuổi.',
     '12tuổi có thể một mình và không cần đăng ký xin xe mượn;10tuổi cần người lớn;7tuổi không có chỗ trong lớp này.',
     ['12tuổi cần người lớn;10tuổi được một mình;7tuổi luôn có chỗ nếu mang mũ.','Cả ba được một mình vì đều có thể mang xe riêng.','7tuổi chỉ cần người lớn;12tuổi không được tham gia vì đã qua11.'],
     'Ab zwölf nhận đúng12; tám đến11 cần người lớn; unter acht loại7 khỏi lớp này. Xe riêng chỉ bỏ thủ tục xin xe mượn, không sửa khoảng tuổi. Mũ vẫn là yêu cầu chung dù phương án tóm tắt không lặp lại mọi quy định.',
     'Giữ ranh giới tuổi và phạm vi xe riêng khi đối chiếu nhiều trường hợp',
     'Câu trước xét một người đủ điều kiện xin nhưng chưa bảo đảm xe. Câu này kiểm ranh giới12/nhóm8–11/dưới8 và không dùng xe riêng để xóa điều kiện tuổi; hai nhiệm vụ không cùng kết luận.')

task('J',2,'Người dùng mới chọn Speichern mà chưa chọn Absenden. Biểu mẫu ở trạng thái nào theo hướng dẫn giả?',
     'Là bản nháp, chưa được gửi tới văn phòng.',
     ['Đã được văn phòng phê duyệt toàn bộ.','Đã gửi vì hai nút đều có cùng nghĩa.','Tự bị xóa ngay nên không có bản nháp nào.'],
     'Speichern giữ Text als Entwurf; er ist noch nicht beim Büro nói chưa ở văn phòng. Absenden mới là bước gửi. Bài mô tả quy trình giả, không khẳng định mọi website thật đều có cùng hành vi.',
     'Phân biệt hai thao tác lưu nháp và gửi trong quy trình được định nghĩa',
     'V105 giới hạn chuẩn bị bữa ăn với các bước sau; đây là đọc hai nút có hành vi được mô tả cụ thể, không gán nghĩa gửi cho mọi thao tác lưu.')
task('J',2,'Sau khi đã Absenden, người dùng muốn sửa nội dung thì hướng dẫn yêu cầu dùng kênh nào?',
     'Trả lời email đầu tiên.',
     ['Chỉ lưu một nháp mới và coi hồ sơ đã gửi tự thay thế.','Không cần liên hệ vì đội xét duyệt sẽ đoán thay đổi.','Gửi giấy tờ tới quầy thư viện của văn bản khác.'],
     'Nach dem Absenden...antworten Sie auf die erste E-Mail chỉ đúng giai đoạn và kênh sửa. Ein neuer Entwurf ersetzt...nicht bác bỏ cách chỉ lưu nháp mới. Không mang địa điểm/quy trình từ văn bản khác sang.',
     'Chọn kênh chỉnh sửa theo giai đoạn sau khi gửi',
     'R9 cũ lấy giờ gọi xem nhà. Câu này chọn thao tác sau một bước đã thực hiện, có cách sửa khác trước khi gửi; không đổi giờ liên hệ của cùng yêu cầu.')
task('J',3,'Email đầu tiên đã xác nhận điều gì, và chưa đủ để kết luận điều gì về các bàn được yêu cầu?',
     'Đã xác nhận văn phòng nhận biểu mẫu; chưa cho biết người gửi sẽ được cấp các bàn.',
     ['Đã xác nhận chắc chắn được mọi bàn, nhưng chưa nhận biểu mẫu.','Không có bất kỳ xác nhận nào vì email tự động không thể chứa thông tin.','Đã tự hủy yêu cầu bàn vì còn có email thứ hai.'],
     'Nur den Eingang bestätigt giới hạn đối tượng xác nhận ở việc nhận biểu mẫu. Ob Sie die Tische bekommen thuộc email thứ hai sau kiểm tra. Không phủ nhận phần đã xác nhận, cũng không mở rộng nó sang kết quả phân bàn.',
     'Tách xác nhận tiếp nhận khỏi kết quả xử lý, giữ đúng đối tượng của bestätigt',
     'V97 có xác nhận đặt phòng nhưng lệch các trường yêu cầu. Ở đây hai thông báo có đối tượng xác nhận khác nhau; không hỏi lại loại phòng hoặc khẳng định mọi xác nhận đều chưa tồn tại.')
task('J',3,'Một người đã gửi biểu mẫu cũ, sau đó lưu nháp có nội dung sửa. Họ chưa trả lời email đầu tiên. Kết luận nào khớp quy trình?',
     'Nháp mới chưa thay biểu mẫu cũ đã gửi; muốn sửa cần trả lời email đầu tiên.',
     ['Văn phòng chắc chắn đã nhận nội dung sửa vì nháp mới được lưu.','Biểu mẫu cũ tự biến mất nên không cần làm gì thêm.','Lưu nháp mới tự là kết quả cấp bàn được xác nhận.'],
     'Quy tắc cuối nói bản nháp mới không thay biểu mẫu đã gửi. Lưu thành công và sửa hồ sơ ở văn phòng là hai việc khác. Với trình tự đã cho, bước liên hệ sau gửi còn thiếu; không được suy đồng bộ tự động.',
     'Áp dụng quy trình để theo dõi hai phiên bản và phát hiện bước sửa còn thiếu',
     'Câu kênh sửa chỉ nhận diện một hướng dẫn. Câu này có hồ sơ đã gửi và một phiên bản nháp mới cùng tồn tại, cần giữ phiên bản nào đang ở văn phòng; không hỏi lại định nghĩa một nút riêng lẻ.')

task('K',2,'Theo nhánh thời tiết của văn bản, nếu không mưa nhưng có gió mạnh thì nơi gặp là đâu?',
     'Thư viện.',
     ['Công viên vì bắt buộc phải vừa mưa vừa gió mạnh mới đổi nơi.','Quán cà phê vì nơi này tự thay ban tổ chức.','Không có quy tắc cho trường hợp gió mạnh.'],
     'Regen oder starkem Wind dùng hoặc: một trong hai điều kiện đủ để chuyển thư viện. Không đổi oder thành und. Đây là điều kiện của sự kiện giả, không phải dữ liệu dự báo thời tiết thật.',
     'Đọc oder trong điều kiện chuyển địa điểm, khác yêu cầu đồng thời',
     'V78 chọn bảng đáp ứng đồng thời thời tiết và lịch rảnh. Ở đây một trong hai yếu tố kích hoạt nhánh thay nơi, nên không lặp bài lựa chọn đủ ba điều kiện.')
task('K',2,'Nguồn nào được nêu để biết địa điểm cho thứ Bảy sau email kế hoạch cũ thứ Hai?',
     'Thông báo trên website lúc18giờ thứ Sáu.',
     ['Chỉ email thứ Hai vì mọi kế hoạch cũ luôn giữ nguyên.','Quán cà phê vào thứ Bảy vì họ tổ chức sự kiện.','Bất kỳ bảng giá phòng của một bài đọc khác.'],
     'Đoạn nêu Freitag18Uhr công bố nơi trên Webseite; email thứ Hai chỉ là alte Plan. Không lấy ngày gửi cũ làm bằng chứng ưu tiên hơn thông báo cập nhật đã được chỉ rõ.',
     'Chọn nguồn và mốc công bố được chỉ định thay cho kế hoạch cũ',
     'W9 yêu cầu tự viết theo một thông báo mới đã cho. Câu này đọc hướng dẫn để biết phải xem nguồn nào khi cần cập nhật địa điểm, không chép lại ba trường của cùng lịch học.')
task('K',2,'Vai trò của quán cà phê trong việc tổ chức sự kiện được nêu thế nào?',
     'Không tổ chức sự kiện; văn bản nhắc không hỏi nơi này vào thứ Bảy.',
     ['Là ban tổ chức và nơi công bố địa điểm chính thức.','Là nơi bắt buộc nhận mọi khách khi có gió.','Đã nhận đặt chỗ cho nhóm tối đa20người.'],
     'Das Café organisiert die Veranstaltung nicht bác bỏ vai ban tổ chức. Không tự đổi một nơi được nhắc trong câu không nên hỏi thành nơi tiếp nhận hoặc nguồn xác nhận sự kiện.',
     'Đọc phủ định vai tổ chức thay vì suy vai từ việc một địa điểm được nhắc tên',
     'R18 cũ chọn dịch vụ miễn phí ở khách sạn. Ở đây cần loại một tổ chức khỏi vai cung cấp thông tin, không lấy mọi danh từ địa điểm trong đoạn làm nơi tổ chức.')
task('K',3,'Một nhóm21người muốn ghi chắc chắn cả nhóm đều được vào nếu sự kiện chuyển sang phòng thư viện. Có thể kết luận như vậy không?',
     'Không; phòng thư viện được giới hạn20người. Văn bản chưa cho giới hạn tương ứng của công viên.',
     ['Có vì tối đa20 nghĩa là ít nhất20 và có thể thêm tùy ý.','Có vì giới hạn chỉ áp khi không có mưa.','Không ai được vào công viên vì mọi địa điểm đều có cùng giới hạn20.'],
     'Höchstens zwanzig là tối đa20 cho Bibliotheksraum, nên không hỗ trợ cả21người trong nhánh đó. Phạm vi phòng thư viện không tự thành giới hạn của công viên. Cần giữ cả bất đẳng thức và nơi quy tắc áp dụng.',
     'Kết hợp giới hạn tối đa với phạm vi địa điểm có điều kiện',
     'R69 xét số xe mượn còn chưa biết; ở đây có giới hạn số rõ nhưng chỉ cho một địa điểm. Không đổi tài nguyên xe thành một số người chưa được văn bản nêu.')

task('L',2,'Sau tin thứ Năm, ai đang được giao lấy đồ uống?',
     'Sophia.',['Samir vẫn là người lấy vì tin thứ Hai đứng trước.','Mọi khách được giao mua thêm đồ uống.','Không có ai được giao việc này nữa.'],
     'Sophia holt jetzt die Getränke ab thay phân công cũ của Samir, người được báo không đến Chủ nhật. Jetzt chỉ phiên bản đang áp dụng, không cộng cả hai người thành hai nhiệm vụ bắt buộc.',
     'Theo dõi người nhận nhiệm vụ sau cập nhật thay người',
     'R64 tách vai thiết bị với vai trình bày trong một thông báo. Câu này cần đối chiếu hai phiên bản để xác định phân công hiện hành, không chọn vai chỉ từ cùng một dòng hiện tại.')
task('L',2,'Chi tiết nào được tin thứ Năm nói rõ vẫn giữ nguyên?',
     'Địa điểm ở sân.',
     ['Giờ bắt đầu dựng bàn vẫn9giờ.','Samir vẫn chắc chắn đến lấy đồ uống.','Không có người thay đổi bất kỳ nhiệm vụ nào.'],
     'Der Ort bleibt der Hof giữ địa điểm; thời gian đã thành10giờ và người lấy đồ uống đã đổi. Không cho rằng nhận một tin mới thì mọi trường đều phải đổi hoặc mọi trường đều giữ nguyên.',
     'Nhận diện trường được giữ nguyên giữa các trường đã cập nhật',
     'R12 cũ chỉ lấy giờ họp mới. Câu này kiểm dấu bleibt để giữ một trường không đổi khi hai trường khác thay, không lấy lại câu hỏi giờ mới với con số khác.')
task('L',3,'Với người chỉ có nhiệm vụ mang đồ uống, cụm müssen Sie nicht beim Aufbau helfen cho phép hiểu điều nào?',
     'Không bắt buộc giúp dựng bàn; câu đó không tự cấm họ tự nguyện giúp.',
     ['Bị cấm giúp dựng bàn trong mọi trường hợp.','Bắt buộc phải dựng bàn rồi mới được giao đồ uống.','Không cần mang đồ uống nữa vì có nicht.'],
     'Müssen Sie nicht phủ định nghĩa bắt buộc ở hành động helfen, không tương đương dürfen Sie nicht và không xóa nhiệm vụ Getränke bringen. Đọc đúng phạm vi phủ định trước khi chuyển thành quy tắc cho người giao đồ uống.',
     'Tách miễn nghĩa vụ của một hành động khỏi lệnh cấm và khỏi nhiệm vụ khác',
     'G60 sản xuất bộ modal theo quy định. Đây là đọc một miễn nghĩa vụ trong phân công cập nhật có hai hành động khác nhau; không chỉ chọn một dạng modal vào ô trống.')
task('L',3,'Sau việc dời công đoạn dựng bàn một giờ, có cần tự dời giờ khách đến thành13giờ không?',
     'Không; dựng bàn đổi sang10giờ, còn tin hiện hành vẫn ghi khách đến12giờ.',
     ['Có; mọi hoạt động trong ngày tự cộng thêm một giờ.','Có; khách và nhóm dựng bàn luôn phải đến cùng giờ.','Không, nhưng dựng bàn vẫn9giờ vì khách chưa đổi giờ.'],
     'Eine Stunde später bổ nghĩa Der Aufbau và đoạn đã nêu10giờ. Câu Gäste kommen um12Uhr vẫn là mốc riêng trong tin hiện hành. Không lan một cập nhật cho một công đoạn sang mọi hoạt động khác.',
     'Giữ phạm vi cập nhật thời gian của một công đoạn khi các nhóm có mốc riêng',
     'V98 cập nhật Ankunft của một tàu mà không đổi tàu khác. Câu này theo phiên bản công việc và nhóm khách trong cùng thông báo, không tính lại trễ chuyến hoặc khoảng nối tàu.')

task('M',2,'Ida nêu lý do nào cho việc học ở thư viện vào buổi tối?',
     'Buổi tối ở nhà ồn nên Ida chuyển việc học tới thư viện.',
     ['Ở nhà lúc nào cũng không thể tập trung dù mọi điều kiện khác nhau.','Thư viện bắt buộc có trẻ em ở trường.','Paul đã xác nhận học chung ở thư viện.'],
     'Abends ist es zu Hause laut và deshalb lerne ich...in der Bibliothek giữ lý do theo khung buổi tối. Câu trước còn cho một điều kiện Ida tập trung tốt ở nhà, nên không khái quát thành nhà luôn không thể học.',
     'Đọc lý do theo khung thời gian mà không xóa điều kiện khác có kết quả khác',
     'R50 nêu lý do không chụp ảnh theo lệnh cấm địa điểm. Ở đây cần giữ hai hoàn cảnh nhà yên/nhà ồn khác nhau, không đổi một lý do địa điểm thành sở thích bất biến.')
task('M',2,'Phát biểu của Paul thể hiện nhu cầu và ưu tiên nào?',
     'Cần nói thành tiếng khi học và thích học tối ở phòng học hơn nếu phòng trống.',
     ['Không thích bất kỳ quyển sách nào ở thư viện.','Đã được xác nhận phòng học trống thứ Ba.','Chỉ muốn học ở nhà Ida và đã hẹn chắc.'],
     'Weil...laut sprechen muss nêu nhu cầu; lieber im Kursraum,wenn er frei ist giữ ưu tiên có điều kiện. Paul vẫn nói thư viện có sách tốt; việc thích nơi khác không phủ định nhận xét ấy hoặc xác nhận phòng trống.',
     'Tách đánh giá tài liệu, nhu cầu học và ưu tiên có điều kiện của cùng người',
     'V100 kiểm thứ tự sở thích và năng lực hoạt động. Câu này đọc một lập luận có lý do và điều kiện sử dụng nơi học, không xếp hạng các hoạt động giải trí.')
task('M',3,'Có thể ghi hai người đã chốt một nơi học chung cho thứ Ba không?',
     'Chưa; họ có lý do/ưu tiên riêng, Paul chưa rõ dùng được phòng, và đoạn nói chưa thỏa thuận nơi chung.',
     ['Có; cùng muốn học thứ Ba tự là đồng ý một nơi chung.','Có; Ida chọn thư viện nên Paul chắc chắn cũng chọn thư viện.','Không bao giờ có thể học cùng vì hai ưu tiên khác nhau là lệnh cấm vĩnh viễn.'],
     'Noch keinen gemeinsamen Lernort vereinbart phủ định việc đã thỏa thuận nơi chung. Sở thích của từng người và điều kiện chưa biết của Paul không tự tạo đồng thuận. Cũng không có dữ kiện cấm mọi thỏa thuận trong tương lai.',
     'Phân biệt ưu tiên cá nhân, khả năng sử dụng còn chưa biết và thỏa thuận của nhóm',
     'R55 giữ việc phòng trống chưa biết cho một người chọn phòng. Ở đây còn cần một thỏa thuận chung giữa hai người có lý do riêng; không chỉ thay giá của một phòng đang xét.')
task('M',3,'Nhận định Thư viện cấm mọi kiểu học thành tiếng có được đoạn hỗ trợ không?',
     'Chưa đủ; đoạn chỉ ghi cấm gọi điện, không nêu quy định cho mọi kiểu học thành tiếng.',
     ['Có; telefonieren nghĩa là tất cả mọi cách phát ra tiếng.','Không, và đoạn bảo đảm mọi kiểu học thành tiếng đều được phép.','Có; Paul là người có quyền ban hành toàn bộ nội quy.'],
     'Nicht telefonieren chỉ hành động gọi điện. Không được tự mở rộng thành cấm mọi kiểu học thành tiếng từ kiến thức đời thường, cũng không đảo việc chưa nêu thành bảo đảm cho phép tất cả. Đây là đọc thông tin trong văn bản giả, không thông báo nội quy thư viện thật.',
     'Giới hạn nội dung quy tắc và phân biệt chưa nêu với khẳng định được phép',
     'R41 cũ thiếu dữ kiện chi phí. Câu này kiểm việc mở rộng một lệnh cấm hẹp sang một tập hành động rộng và không tự suy kết luận ngược, khác việc tìm một con số còn thiếu.')

task('N',2,'Hai nguồn hình ảnh nào được chấp nhận theo riêng bài tập giả?',
     'Ảnh tự chụp hoặc ảnh trong thư mục tài liệu khóa học.',
     ['Bất kỳ ảnh từ mọi website ngoài nào vì đều là ảnh.','Chỉ bản chụp màn hình văn bản của bạn khác.','Chỉ ảnh đã in giấy và mang vào lớp.'],
     'Eigene Fotos oder die Bilder aus dem Kursordner nêu hai lựa chọn. Andere Internetquellen bị loại trong nhiệm vụ này. Đây là yêu cầu bài tập giả, không phải kết luận pháp luật về quyền dùng mọi ảnh trên Internet.',
     'Đọc tập lựa chọn được phép và phần bị loại theo phạm vi nhiệm vụ',
     'R21 cũ đọc thứ đã gồm trong giá lớp. Đây là nguồn tư liệu được phép dùng cho một sản phẩm, không hỏi lại cấu phần phí bằng cách đổi danh từ.')
task('N',2,'Thông tin xuất xứ của hình cần đặt ở đâu theo hướng dẫn?',
     'Dưới hình.',
     ['Chỉ trong chữ ký gửi email, dù không gắn với hình.','Chỉ trong một tin nhắn cho bạn khác.','Không cần ghi vì dùng ảnh trong thư mục là tự miễn yêu cầu nguồn.'],
     'Schreiben Sie unter das Bild,woher es kommt yêu cầu ghi dưới hình. Quyền chọn một nguồn ảnh được phép không xóa yêu cầu cho biết nguồn. Không tự đặt một ngoại lệ chưa nêu cho ảnh trong thư mục.',
     'Giữ yêu cầu ghi xuất xứ độc lập với việc nguồn hình có được phép hay không',
     'Ngân hàng chưa có đọc vị trí thông tin nguồn hình và quan hệ với lựa chọn nguồn được phép. Câu này không hỏi lại hai loại ảnh ở câu trước.')
task('N',3,'Thứ Tư17giờ, một người chỉ gửi phần văn bản trong email rồi định mang hình in giấy vào lớp thứ Năm. Đã hoàn thành yêu cầu nộp đúng hạn và đúng cách chưa?',
     'Chưa; còn thiếu hình đính kèm trong email trước hạn18giờ thứ Tư, và bản giấy không thay yêu cầu đó.',
     ['Đã đủ vì gửi bất kỳ một phần trước18giờ là hoàn thành cả nhiệm vụ.','Đã đủ vì phần văn bản được viết trong email nên hình tự là tùy chọn.','Đã đủ nếu hình giấy đẹp, dù gửi sau hạn và khác kênh.'],
     'Beide Teile phải tới qua email trước hạn. Text trong thân email được phép,nhưng Bild phải là Anhang; bài còn nói không mang bản in giấy tới lớp. Gửi đúng hạn một phần không biến phần còn lại thành tùy chọn hoặc được nộp khác cách.',
     'Phối hợp đủ hai thành phần, hạn nộp và kênh nộp riêng của từng phần',
     'R59 phân biệt dịch vụ/giờ/cửa tiếp nhận của dụng cụ. Đây là tính đầy đủ của một sản phẩm hai phần với thân thư/tệp đính kèm, không phải một lịch trả đồ đổi địa điểm.')
task('N',3,'Một người dùng ảnh từ thư mục khóa học và ghi nguồn đúng, nhưng phần văn bản do người khác viết được chép lại. Chọn đánh giá theo hướng dẫn.',
     'Phần ảnh đáp ứng các yêu cầu đã nêu, nhưng phần văn bản không đúng yêu cầu tự viết.',
     ['Cả hai tự hợp lệ vì quyền dùng ảnh mở rộng sang chép mọi văn bản.','Cả hai chắc chắn sai vì không được dùng ảnh trong thư mục.','Không cần xét văn bản vì chỉ ảnh là bắt buộc.'],
     'Den Text schreiben Sie selbst là quy tắc riêng của phần văn bản. Việc cho dùng ảnh của thư mục không cấp ngoại lệ chép phần chữ; ngược lại, không được kết luận ảnh sai khi nguồn đó được cho phép và đã ghi đúng. Đánh giá từng thành phần theo điều kiện của nó.',
     'Giữ phạm vi quyền dùng tư liệu của phần ảnh, không chuyển sang phần chữ cần tự viết',
     'V110 theo dõi thử/mua hai áo. Ở đây hai thành phần có quy tắc nguồn gốc khác nhau; không phải phép thay đối tượng trong cùng bảng hành động quá khứ.')

def main():
    from apply_b5_path import clean
    receipt=E/'b5-reading-question-additions.json';assert not receipt.exists(),'Already applied'
    before,_=verified_bank();assert sum(len(d['questions']) for d in before.values())==258
    after=copy.deepcopy(before);qs=after['questions/reading.yaml']['questions'];rows=[];files=[]
    stems={' '.join(q['stem'].casefold().split()) for d in before.values() for q in d['questions']}
    for entry in T:
        q={k:clean(v) if isinstance(v,str) else [clean(x) for x in v] if k=='options' else v for k,v in entry['question'].items()}
        key=' '.join(q['stem'].casefold().split());assert key not in stems;stems.add(key)
        assert len(q['options'])==len(set(q['options']))==4
        sid='s_'+hashlib.sha1(('de\0reading\0'+q['stem'].strip()).encode()).hexdigest()[:16]
        rows.append(dict(domain='reading',index=len(qs),row=len(qs)+1,id=sid,question=q,**{k:v for k,v in entry.items() if k!='question'}));qs.append(q)
    assert len(rows)==32 and [sum(r['question']['difficulty']==i for r in rows) for i in [1,2,3]]==[0,18,14]
    for name,doc in after.items():
        p=R/name;text=p.read_text(encoding='utf-8');sha=hashlib.sha256(p.read_bytes()).hexdigest()
        if doc!=before[name]:p.write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=105),encoding='utf-8')
        files.append(dict(path=name,before_text=text,after_text=p.read_text(encoding='utf-8'),before_sha256=sha,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    log=dict(status='applied-append-only-no-seed',files=files,rows=rows,questions_before=258,questions_after=290,questions_added=32,original_rows_changed=0,original_ids_changed=0,new_ids=[r['id'] for r in rows],new_reading=32,new_passages=PASSAGES,passage_glosses=GLOSSES,added_difficulty=[0,18,14],full_track_complete=False,seeded=False,deployed=False)
    receipt.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Added32 reading tasks/eight contexts;258 prior rows/IDs retained;290 questions.')
if __name__=='__main__':main()
