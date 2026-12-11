"""Review four original foundation articles, retaining IDs and recording every change."""
from pathlib import Path
import hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
EDITS={
'pronunciation-spelling':[
('Tiếng Đức đọc khá đúng theo mặt chữ. Khi đã nắm một nhóm quy tắc nhỏ, bạn có thể đọc được hầu hết từ mới mà không cần tra phiên âm.', 'Chính tả tiếng Đức có nhiều quan hệ chữ–âm hữu ích, nhưng không đủ để suy chắc phát âm mọi từ mới, nhất là từ mượn. Hãy dùng IPA và mẫu nghe để kiểm độ dài, chất lượng nguyên âm và trọng âm.'),
('| ä | giống "e" mở, như trong "bè" |', '| ä | có âm ngắn /ɛ/ và âm dài thường /ɛː/; có biến thể phát âm, không đồng nhất với một âm Việt |'),
('Ở Thụy Sĩ người ta luôn viết ss, nhưng bài thi Goethe theo chuẩn Đức.', 'Chính tả chuẩn ở Thụy Sĩ và Liechtenstein dùng ss thay ß. Bài học này dùng dạng có ß; đây không phải tuyên bố Goethe loại mọi biến thể chuẩn khác.'),
('hoặc đứng trước một phụ âm đơn:', 'hoặc thường trong nhóm từ đứng trước một phụ âm đơn, nhưng không phải luật tuyệt đối:'),
('Nguyên âm **ngắn** khi đứng trước hai phụ âm:', 'Nguyên âm thường **ngắn** trước phụ âm viết đôi; hai chữ phụ âm khác nhau chưa đủ để suy chắc độ dài. Các ví dụ ngắn ở đây:'),
('Cặp **ie** luôn là /iː/ dài:', 'Cặp **ie** trong nhóm từ cơ bản sau biểu diễn /iː/ dài; không áp thành luật mọi từ mượn:'),
('**sch** = /ʃ/ như "s" của miền Bắc nói nhanh:', '**sch** = /ʃ/, âm xát cần nghe mẫu; không đồng nhất với một cách đọc s tiếng Việt:'),
('**sp, st ở đầu từ** đọc /ʃp/, /ʃt/', '**sp, st ở đầu gốc từ** thường đọc /ʃp/, /ʃt/ trong các từ cơ bản đang học'),
('**ch** có hai âm.', '**ch** có hai cách đọc trọng tâm trong các từ thuần Đức dưới đây; từ mượn và tổ hợp khác còn có cách đọc khác.'),
('Sau các nguyên âm còn lại và sau l, n, r đọc /ç/', 'Sau nhóm nguyên âm trước và sau l, n, r trong các ví dụ đọc /ç/'),
('*ich, nicht, Milch, Mädchen*.', '*ich* (tôi), *nicht* (không), *Milch* (sữa). Hậu tố **-chen** trong *Mädchen* (cô gái) dùng /ç/; không suy từ âm ngay trước thành quy tắc duy nhất. *sechs* (sáu) có chs đọc /ks/, không áp hai mẫu trên.'),
('**-ig** ở cuối từ đọc /ɪç/:', '**-ig** trong cách đọc chuẩn thường dùng ở Đức có /ɪç/; /ɪk/ xuất hiện trong các biến thể vùng, không gọi mọi cách đó là sai:'),
('Với người học Việt Nam, không cần hoàn hảo: miễn không cuộn lưỡi mạnh là đã dễ nghe.', 'Âm r rung đầu lưỡi cũng là một biến thể được dùng; không lấy việc r có rung hay không làm tiêu chí đúng/sai duy nhất. Chọn một mẫu dễ hiểu và giữ ổn định, không ép mọi r sau nguyên âm đều mất hoàn toàn.'),
('*ARbeiten, FREUnd*.', '*ARbeiten* (làm việc), *WOHnen* (sống). Chữ viết hoa ở đây chỉ chỗ nhấn để học, không phải chính tả của động từ.'),
],
'gender-plural':[
('Số nhiều luôn dùng **die**.', 'Ở **Nominativ và Akkusativ**, mạo từ xác định số nhiều là **die**; Dativ dùng den, không phải mọi cách đều die.'),
('ngày trong tuần, tháng, mùa, thời tiết:', 'nhiều tên ngày trong tuần, tháng và mùa:'),
('*der Montag, der Juli, der Winter, der Regen*; rượu bia: *der Wein*;', '*der Montag* (thứ Hai), *der Juli* (tháng Bảy), *der Winter* (mùa đông). Không suy mọi từ thời tiết hay đồ uống có cồn đều giống đực: *die Sonne* (mặt trời), *das Wetter* (thời tiết), *das Bier* (bia), trong khi *der Regen* (mưa), *der Wein* (rượu vang);'),
('| -um, -ment | das | das Museum, das Medikament |', '| -um, -ment trong nhiều từ mượn | thường das, phải tra | das Museum (bảo tàng), das Medikament (thuốc); ngoại lệ: der Moment (khoảnh khắc), der Reichtum (sự giàu có) |'),
('| -s | từ mượn nước ngoài |', '| -s | nhiều từ mượn và một số từ khác, không chỉ từ mượn |'),
('## Danh từ không có số nhiều hoặc chỉ có số nhiều', '## Số nhiều phụ thuộc nghĩa và cách dùng'),
('- Không có số nhiều: *das Obst, die Milch, der Reis, das Wetter, die Polizei*.', '- Thường dùng như danh từ khối/tập hợp ở nghĩa cơ bản: *das Obst* (trái cây), *die Milch* (sữa), *der Reis* (gạo), *das Wetter* (thời tiết). Không từ đó kết luận mọi nghĩa chuyên biệt đều cấm số nhiều. *die Polizei* (cảnh sát) thường là tập hợp; nghĩa nhiều cơ quan có dạng *Polizeien*, nên bỏ khỏi danh sách “không bao giờ có số nhiều”.'),
('- Chỉ có số nhiều: *die Eltern, die Geschwister, die Ferien, die Leute*.', '- Những từ số nhiều cần học ở đây: *die Eltern* (bố mẹ), *die Ferien* (kỳ nghỉ), *die Leute* (mọi người). Với nghĩa anh chị em nói chung, *die Geschwister* dùng số nhiều; từ điển còn có dạng số ít chuyên biệt/vùng, không dùng chữ “chỉ” cho mọi nghĩa.'),
('Số nhiều ở Dativ thêm **-n**: *mit den Kindern*.', 'Ở Dativ, nhiều dạng số nhiều thêm **-n**: *mit den Kindern* (với các trẻ em). Đã tận cùng -n thì không thêm nữa: *mit den Frauen* (với những người phụ nữ); số nhiều -s giữ nguyên: *mit den Autos* (bằng các ô tô).'),
('Số nhiều -s chỉ dùng cho từ mượn.', 'Số nhiều -s không chỉ dùng cho từ mượn: *die Oma → die Omas* (bà → các bà) là một đối chiếu. Học số nhiều cùng từ, không chọn đuôi chỉ theo nguồn gốc.'),
],
'present-sein-haben':[
('và cả kế hoạch gần:', 'và việc tương lai khi ngữ cảnh nêu rõ thời gian:'),
('Tiếng Đức không có thì tiếp diễn, nên một dạng chia duy nhất thay cho cả "đang làm" và "làm".', 'Präsens không có đối lập hình thái kiểu hiện tại đơn/hiện tại tiếp diễn của tiếng Anh; ngữ cảnh và từ như jetzt (bây giờ) cho biết việc đang diễn ra. Không suy rằng mọi cách diễn đạt tiếp diễn trong tiếng Đức đều không tồn tại.'),
('Bỏ đuôi **-en** của nguyên mẫu để lấy gốc (Stamm), rồi thêm đuôi theo ngôi.', 'Với nhóm nguyên mẫu tận cùng **-en** như machen (làm), bỏ -en để lấy gốc (Stamm) rồi thêm đuôi. Động từ tận cùng -eln/-ern cần xem cách chia riêng; không cắt hai chữ cuối tùy ý cho mọi động từ.'),
('Gốc kết thúc bằng -t, -d hoặc cụm phụ âm', 'Gốc cần nguyên âm đệm và gốc có âm xát'),
('Thêm **-e-** trước đuôi -st, -t để dễ đọc:', 'Nhóm gốc -t/-d và một số cụm phụ âm + n/m cần **-e-** trước đuôi -st, -t; không phải mọi cụm phụ âm đều thêm. So *du lernst* (bạn học), không phải lernest trong mẫu cơ bản. Ví dụ cần âm đệm:'),
('| a → ä | fahren, schlafen, laufen, tragen | fährst, schläfst | fährt, schläft |', '| a → ä | fahren (đi xe), schlafen (ngủ), tragen (mang) | fährst, schläfst, trägst | fährt, schläft, trägt |\n| au → äu | laufen (chạy/đi bộ) | läufst | läuft |'),
('*Er liest ein Buch. Du fährst nach Hause. Sie spricht gut Deutsch.*', '*Er liest ein Buch.* (Anh ấy đọc một cuốn sách.) *Du fährst nach Hause.* (Bạn đi xe về nhà.) *Sie spricht gut Deutsch.* (Cô ấy nói tiếng Đức tốt.)'),
('*Woher bist du?* (Bạn từ đâu đến?) Sau **sein** tên nghề không có mạo từ: *Ich bin Lehrer.*', '*Wo bist du?* (Bạn đang ở đâu?) Sau **sein**, tên nghề **không có bổ nghĩa** thường không dùng mạo từ: *Ich bin Lehrer.* (Tôi là giáo viên.) Khi miêu tả/đánh giá, có thể có mạo từ: *Er ist ein guter Lehrer.* (Anh ấy là một giáo viên giỏi.)'),
('Dùng **Sie** với người lạ, người lớn tuổi, khách hàng, cấp trên khi chưa được đề nghị dùng du.', 'Dùng **Sie** trong nhiều quan hệ trang trọng như giao tiếp khách hàng hoặc người chưa thống nhất dùng du. Tuổi tác không tự quyết định toàn bộ cách xưng hô; ở trường, công ty hoặc nhóm bạn, quy ước có thể khác.'),
('Ngữ cảnh và chữ hoa giúp phân biệt.', 'Ngữ cảnh và dạng động từ giúp phân biệt; riêng chữ hoa ở đầu câu không đủ: Sie kommt là cô ấy đến, còn Sie kommen có thể là họ đến hoặc ông/bà đến tùy ngữ cảnh.'),
],
'verb-position':[
('động từ chia luôn đứng ở **vị trí số 2**.', 'động từ chia đứng ở **vị trí số 2 theo thành phần câu**, không nhất thiết là từ thứ hai.'),
('Nếu vị trí 1 không phải chủ ngữ, chủ ngữ đứng ngay sau động từ.', 'Với các câu mẫu đơn giản ở đây, khi đưa thời gian lên đầu, chủ ngữ đứng sau động từ. Không biến thành luật mọi chủ ngữ luôn phải liền ngay sau động từ trong mọi kiểu câu.'),
('Trật tự thông thường của các thành phần sau động từ:', 'Gợi ý nhập môn cho các trạng ngữ đang xét, không phải luật cứng cho mọi tân ngữ, đại từ và trọng tâm thông tin:'),
('nguyên mẫu / Partizip II (cuối)', 'nguyên mẫu / Partizip II (khung phải)'),
('Ngôi du bỏ -st; ngôi Sie có đuôi -en và đại từ Sie sau động từ.', 'Không chỉ lấy dạng du rồi xóa -st cho mọi động từ: *du bist → Sei bitte ruhig!* (Hãy yên lặng!), *du liest → Lies bitte!* (Hãy đọc!), *du öffnest → Öffne bitte die Tür!* (Hãy mở cửa!). Một số dạng có đổi nguyên âm hoặc cần -e. Với ihr: *Öffnet bitte die Tür!* (Các bạn hãy mở cửa!). Với cách xưng Sie: *Öffnen Sie bitte die Tür!* (Xin ông/bà mở cửa!). Với lời đề nghị cùng làm: *Öffnen wir das Fenster!* (Chúng ta hãy mở cửa sổ!). Chọn theo người nhận và quan hệ giao tiếp, không coi các ngôi khác là sai ngữ pháp.'),
('Các trạng từ nối **deshalb, deswegen, trotzdem, dann, danach** đứng ở vị trí 1 nên động từ ngay sau chúng:', 'Khi các trạng từ nối **deshalb, deswegen, trotzdem, dann, danach** được đặt ở vị trí 1 như các mẫu dưới, động từ theo sau. Chúng cũng có thể ở vị trí khác; không bắt mọi lần xuất hiện đều mở đầu câu:'),
('và phần còn lại **ở cuối câu**.', 'và phần động từ còn lại đóng **khung phải** trong các mẫu cơ bản. Sau khung vẫn có thể có thành phần bổ sung, nên “cuối” không luôn là từ cuối cùng tuyệt đối.'),
],
}
PRACTICE={
'pronunciation-spelling':'''## Thực hành: đọc đúng tên và chỉ dẫn

Bạn chuẩn bị đến một lớp học giả định. Viết một phiếu gồm năm từ: *Straße* (đường), *Schule* (trường), *Tür* (cửa), *Bücher* (sách số nhiều), *sechs* (sáu). Đánh dấu nhóm âm phải kiểm, tra IPA/mẫu nghe rồi ghi âm từng từ hai lần. Không tự suy rằng nghe giống tiếng Việt là đạt.

Thử câu *Die Schule ist in dieser Straße.* (Trường nằm trên con đường này.) Sau đó đọc *Öffnen Sie bitte die Tür.* (Xin ông/bà mở cửa.) Mục tiêu là giữ cụm âm và trọng âm nghe được; cách chia lời yêu cầu sẽ học ở bài vị trí động từ, chưa cần tự biến đổi câu này.

Tự kiểm: năm từ có nguồn nghe, hai lượt thu và ít nhất một chỗ sửa được nêu rõ. Phân biệt lỗi chữ với lỗi âm: viết thiếu Umlaut không giống đọc thiếu độ tròn môi. Bản ghi âm có tồn tại không chứng minh người nghe hiểu đúng; nếu có bạn học, nhờ họ nghe mà không nhìn danh sách rồi ghi từ họ nhận ra.

Nếu vẫn nhầm, chỉ luyện cặp *schon* (đã) / *schön* (đẹp), nghe rồi thu lại. Không tập đồng thời tất cả quy tắc trong một lượt. Từ mới có ngoại lệ cần tra riêng thay vì mở rộng mẹo thành luật tuyệt đối.
''',
'gender-plural':'''## Thực hành: danh mục đồ dùng lớp học

Lớp giả định cần ba cái bàn, sáu cái ghế, hai quyển sách và một cái đèn. Lập bảng bốn dòng: từ số ít kèm mạo từ, dạng số nhiều, số lượng cần mua, nghĩa Việt. Mẫu: *der Tisch → die Tische; drei Tische* (cái bàn → những cái bàn; ba cái bàn). Không thêm ein ở trước danh từ số nhiều.

Đáp án các từ còn lại: *der Stuhl → die Stühle* (ghế); *das Buch → die Bücher* (sách); *die Lampe → die Lampen* (đèn). Khi nói một món, chọn *eine Lampe* (một cái đèn). Khi nói hai món dùng *zwei Lampen* (hai cái đèn). Số nhiều không cho biết giống gốc của danh từ: nhìn die Bücher vẫn phải học das Buch.

Viết tiếp *Die Tische sind neu.* (Những cái bàn mới.) Ở câu này die là Nominativ số nhiều, không phải bằng chứng Tisch đổi sang giống cái. Sau khi học Dativ, đối chiếu *mit den Stühlen* (với các cái ghế): thêm n sau Stühle, không thêm một đuôi mới lên mọi từ bất kể dạng sẵn có.

Tự kiểm bốn dòng đủ dữ kiện, không nhầm mạo từ số ít với số nhiều và giữ Umlaut. Khi kẹt, tra danh từ hoàn chỉnh; mẹo đuôi chỉ giúp dự đoán trước khi kiểm. Không dùng bảng mua sắm này như bài kiểm Dativ nếu chưa học cách đó.
''',
'present-sein-haben':'''## Thực hành: giới thiệu người cùng lớp

Dùng hồ sơ giả: Mai, 28 tuổi, sống ở Bonn, nghề kỹ sư, có một con mèo và học tiếng Đức buổi tối. Viết năm câu ở ngôi sie, rồi đổi hai câu sang ich. Chỉ thay thông tin cần thiết, giữ thì hiện tại; chưa cần Perfekt.

Mẫu kiểm: *Mai ist 28 Jahre alt.* (Mai 28 tuổi.) *Sie wohnt in Bonn.* (Cô ấy sống ở Bonn.) *Sie ist Ingenieurin.* (Cô ấy là kỹ sư.) *Sie hat eine Katze.* (Cô ấy có một con mèo.) *Am Abend lernt sie Deutsch.* (Buổi tối cô ấy học tiếng Đức.) Hai câu đổi ngôi có thể là *Ich bin 28 Jahre alt.* (Tôi 28 tuổi.) và *Ich habe eine Katze.* (Tôi có một con mèo.)

Đánh dấu động từ chia trong cả bảy câu. Ở sie ist, sie chỉ Mai chứ không phải cách xưng Sie; động từ ist là dấu hiệu. So *Sie sind Ingenieurin.* (Bà là kỹ sư.) Trong ngữ cảnh xưng hô này, Sie đi với sind dù chỉ một người.

Tự kiểm bảy động từ đúng ngôi, tuổi dùng sein, sở hữu dùng haben, danh từ viết hoa. Nếu sai, ôn đúng hàng trong bảng rồi làm lại với thông tin khác. Câu có thời gian đầu câu sẽ được giải thích ở bài vị trí động từ; chưa tự kết luận động từ luôn là chữ thứ hai.
''',
'verb-position':'''## Thực hành: thông báo lịch học

Lớp giả định học vào thứ Hai tại Bonn. Bắt đầu bằng *Wir lernen am Montag in Bonn.* (Chúng tôi học ở Bonn vào thứ Hai.) Đưa *Am Montag* ra đầu: *Am Montag lernen wir in Bonn.* (Vào thứ Hai, chúng tôi học ở Bonn.) Am Montag có hai từ nhưng chỉ là một thành phần trước động từ lernen.

Hỏi xác nhận: *Lernen wir am Montag in Bonn?* (Chúng ta học ở Bonn vào thứ Hai phải không?) Hỏi địa điểm: *Wo lernen wir am Montag?* (Thứ Hai chúng ta học ở đâu?) Dữ kiện không đổi, nhưng loại câu và thông tin người nghe cần trả lời thay đổi.

Thêm lý do bằng hai cách: *Wir lernen zu Hause, weil es regnet.* (Chúng tôi học ở nhà vì trời mưa.) và *Es regnet, deshalb lernen wir zu Hause.* (Trời mưa nên chúng tôi học ở nhà.) Gạch dưới regnet/lernen và xác định mệnh đề chứa chúng trước khi đếm vị trí. Dạng weil động từ cuối ở đây là mẫu viết chuẩn; không từ một cách nói khẩu ngữ mà bỏ mục tiêu bài luyện viết.

Tự kiểm sáu câu đủ dữ kiện, không đặt lernen ở vị trí ba sau Am Montag, không đảo theo deshalb vào mẫu weil. Cuối cùng viết một lời nhờ cho một bạn bằng du và một lời nhờ cho giáo viên bằng Sie; đọc phần mệnh lệnh phía trên để chọn ngôi. Hai câu nhờ này là bước chuyển giao, không phải yêu cầu nhét vào thông báo sáu câu.
''',
}
TAILS={
'pronunciation-spelling':('pronunciation-consonants-practice','Phụ âm, trọng âm và luyện đọc tiếng Đức','Âm ch, sch, r, âm cuối và cách tự kiểm bằng bản thu có mẫu đối chiếu.'),
'gender-plural':('plural-meaning-and-practice','Số nhiều, nghĩa danh từ và thực hành','Chọn số nhiều theo từ và nghĩa, nhận ngoại lệ và lập danh mục đồ dùng lớp học.'),
'present-sein-haben':('sein-haben-and-introductions','sein, haben và giới thiệu bản thân','Chọn sein/haben theo thông tin cần nói, xưng hô và tự kiểm hồ sơ người cùng lớp.'),
'verb-position':('sentence-frames-and-requests','Khung câu, câu phụ và lời yêu cầu','Phân biệt từ nối, khung phải và lời yêu cầu theo du/ihr/Sie/wir.'),
}
def main():
    target=E/'foundation-library-review.json';assert not target.exists(),'Already applied'
    rows=[];path=R/'path.yaml';pathbefore=path.read_text(encoding='utf-8');writes=[]
    for slug,edits in EDITS.items():
        p=R/'library'/(slug+'.md');before=p.read_text(encoding='utf-8');reviewed=before
        for old,new in edits:
            assert reviewed.count(old)==1,(slug,old,reviewed.count(old));reviewed=reviewed.replace(old,new)
        reviewed=reviewed.rstrip()+'\n\n'+PRACTICE[slug].strip()+'\n'
        front=reviewed.split('---',2)[1];body=reviewed.split('---',2)[2];meta=yaml.safe_load(front)
        tail,title,summary=TAILS[slug];candidates=[]
        for match in re.finditer(r'^## ',body,re.M):
            head=body[:match.start()];rest=body[match.start():]
            n1=len(head.split());n2=len(rest.split())
            if 410<=n1<=820 and 410<=n2<=820:candidates.append((abs(n1-n2),match.start()))
        assert candidates,(slug,len(body.split()));_,cut=min(candidates)
        head,rest=body[:cut],body[cut:]
        first='---'+front+'---'+head.rstrip()+f'\n\nĐọc tiếp: [{title}](/library/de/{tail}).\n'
        tailmeta={**meta,'title':title,'summary':summary,'minutes':7,'order':meta['order']+0.1}
        # order is an existing numeric field; no new schema keys.
        second='---\n'+yaml.safe_dump(tailmeta,allow_unicode=True,sort_keys=False).strip()+'\n---\n\n# '+title+f'\n\nBài này nối tiếp [{meta["title"]}](/library/de/{slug}); đọc phần trước nếu chưa biết các thuật ngữ đang dùng.\n\n'+rest.rstrip()+'\n'
        q=R/'library'/(tail+'.md');assert not q.exists()
        for text in [first,second]:assert 400<=len(text.split())<=900,(slug,len(text.split()))
        # Add continuation to every existing lesson already linking the original.
        pattern=r'(?P<line>^[ ]+url: /library/de/'+re.escape(slug)+r'\s*$)'
        def link(m):
            indent=re.match(r' *',m.group()).group();return m.group().rstrip()+'\n'+indent[:-2]+'- title: '+json.dumps(title,ensure_ascii=False)+'\n'+indent+'url: /library/de/'+tail
        pathbeforeupdated=pathbefore;pathbefore=re.sub(pattern,link,pathbefore,flags=re.M)
        assert pathbefore!=pathbeforeupdated,slug
        writes.extend([(p,first),(q,second)])
        rows.append({'slug':slug,'before':before,'edits':[{'old':a,'new':b} for a,b in edits],'reviewed':reviewed,'head':head,'tail_text':rest,'continuation':tail,'outputs':[{'slug':s,'text':t,'words':len(t.split())} for s,t in [(slug,first),(tail,second)]]})
    yaml.safe_load(pathbefore)
    for file,text in writes:file.write_text(text,encoding='utf-8')
    for row in rows:
        for out in row['outputs']:out['sha256']=hashlib.sha256((R/'library'/(out['slug']+'.md')).read_bytes()).hexdigest()
    oldpath=path.read_text(encoding='utf-8');path.write_text(pathbefore,encoding='utf-8')
    target.write_text(json.dumps({'status':'applied-original-slugs-preserved','rows':rows,'path_before':oldpath,'path_after':pathbefore,'seeded':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'original_articles_reviewed':4,'current_articles_in_batch':8,'total_library':len(list((R/'library').glob('*.md'))),'words':{o['slug']:o['words'] for r in rows for o in r['outputs']},'seeded':False},ensure_ascii=False))
if __name__=='__main__':main()
