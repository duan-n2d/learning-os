"""Append five two-source dossiers with ten source-scoped reading tasks."""
from add_b6_grammar_a_questions import apply_tasks

TASKS=[]
PACKETS={
    'O':[
        ('O-1','Konzert am Samstag um 19 Uhr: Im Internet gibt es keine Karten mehr. Der Onlineverkauf ist beendet. Das Konzert fällt nicht aus.'),
        ('O-2','Für dasselbe Konzert liegen fünf Karten an der Abendkasse. Diese Karten kann man nur dort kaufen. Die Kasse öffnet am Samstag um 18 Uhr.'),
    ],
    'P':[
        ('P-1','Unsere Lerngruppe hat zehn Mitglieder. Für die Umfrage haben nur sechs Personen ein Formular abgegeben. Vier von diesen sechs möchten am Vormittag lernen, zwei am Abend. Die anderen vier Mitglieder haben nicht geantwortet.'),
        ('P-2','Die Kursleiterin schreibt: Der nächste Kurstermin steht noch nicht fest. Am Freitag sprechen alle zehn Mitglieder über die Planung.'),
    ],
    'Q':[
        ('Q-1','Aushang des Kursbüros: Offenes Treffen am Freitag von 16 bis 17 Uhr in Raum 3. Bitte bringen Sie Ihr Kursbuch mit.'),
        ('Q-2','E-Mail des Kursbüros: Guten Tag, unser offenes Treffen ist am Freitag von 16 bis 17 Uhr in Raum 5. Bringen Sie bitte Ihr Kursbuch mit. Viele Grüße, Ihr Kursbüro.'),
    ],
    'R':[
        ('R-1','Eine Teilnehmerin berichtet: Ich habe jeden Tag zehn Wörter auf Karten geschrieben. Am Abend habe ich die Karten gelesen. Im Test habe ich trotzdem nicht alle Wörter gewusst. Das ist mein Bericht, keine Regel für den Kurs.'),
        ('R-2','Aufgabe für alle im Kurs in dieser Woche: Wählen Sie drei Wörter aus dem Text. Schreiben Sie zu jedem Wort einen neuen Satz. Bringen Sie die drei Sätze am Freitag mit.'),
    ],
    'S':[
        ('S-1','Nachricht von Tom: Hier sind die Mappe und die Lampe. Lege die Mappe bitte neben die Lampe. Sie ist für den Kurs am Montag. Bring sie bitte mit.'),
        ('S-2','Ben fragt: Meinst du die Mappe oder die Lampe? Tom antwortet: Die Mappe ist für den Kurs. Die Lampe bleibt hier. Bring bitte nur die Mappe mit.'),
    ],
}
META={
    'O':'Hai thông báo cùng buổi hòa nhạc, cùng mốc kiểm tra 12:00 thứ Năm; không có thay đổi thời gian giữa hai nguồn.',
    'P':'Bản tổng hợp phản hồi và tin của người hướng dẫn cùng nói về một nhóm mười thành viên.',
    'Q':'Hai nguồn nói cùng một buổi gặp, đều đề ngày thứ Năm; không có giờ cập nhật, quy định ưu tiên nguồn hoặc lời đính chính.',
    'R':'R-1 là lời kể của một người học; R-2 là nhiệm vụ gửi cho lớp. Đây là hai văn bản trong cùng hồ sơ, không phải hai phiên bản của một thông báo.',
    'S':'S-1 là tin đầu, S-2 là phần hỏi lại và trả lời sau đó. Trong S-1, sie được dùng để chỉ một trong hai đồ vật đã nêu. Câu hỏi sẽ chỉ rõ cần xét tin nào.',
}
GLOSSES={
    'O':'Onlineverkauf = việc bán trực tuyến; ist beendet = đã kết thúc; Abendkasse = quầy bán vé buổi tối tại sự kiện; fällt nicht aus = không bị hủy.',
    'P':'Lerngruppe = nhóm học; Mitglieder = thành viên; Umfrage = khảo sát; ein Formular abgeben = nộp phiếu; von diesen = trong số những người/đối tượng vừa được nhắc; Kurstermin steht noch nicht fest = lịch buổi học chưa chốt.',
    'Q':'Aushang = thông báo niêm yết; Kursbüro = văn phòng khóa học; offenes Treffen = buổi gặp mở; Raum = phòng.',
    'R':'Teilnehmerin = người tham gia nữ; berichtet = kể lại/báo cáo; trotzdem = vẫn, dù vậy; nicht alle = không phải tất cả; gewusst = đã biết; zu jedem Wort = cho mỗi từ.',
    'S':'die Mappe = bìa/tập hồ sơ; die Lampe = đèn; cả hai danh từ đều giống cái số ít; neben = bên cạnh; mitbringen = mang theo.',
}
TRANSLATIONS={
    'O':[
        'Buổi hòa nhạc thứ Bảy lúc 19 giờ: trên Internet không còn vé; việc bán trực tuyến đã kết thúc. Buổi hòa nhạc không bị hủy.',
        'Cùng buổi hòa nhạc đó có năm vé tại quầy bán buổi tối. Chỉ mua các vé này tại đó; quầy mở thứ Bảy 18 giờ.',
    ],
    'P':[
        'Nhóm có mười thành viên; chỉ sáu người nộp phiếu khảo sát. Bốn trong sáu người đó muốn học buổi sáng, hai muốn buổi tối. Bốn thành viên còn lại chưa trả lời.',
        'Người hướng dẫn nói lịch buổi học tiếp theo chưa chốt. Thứ Sáu cả mười thành viên sẽ nói về việc lên kế hoạch.',
    ],
    'Q':[
        'Thông báo của văn phòng khóa học: buổi gặp mở thứ Sáu 16–17 giờ ở phòng 3; mang sách khóa học.',
        'Email cùng văn phòng: buổi gặp mở thứ Sáu 16–17 giờ ở phòng 5; mang sách khóa học.',
    ],
    'R':[
        'Một người học kể: hằng ngày đã viết mười từ lên thẻ, tối đọc các thẻ. Trong bài kiểm vẫn chưa biết hết các từ. Đây là lời kể của cá nhân, không phải quy tắc của khóa học.',
        'Nhiệm vụ tuần này cho cả lớp: chọn ba từ từ văn bản, viết một câu mới cho mỗi từ; mang ba câu vào thứ Sáu.',
    ],
    'S':[
        'Tom nhắn: đây có bìa hồ sơ và đèn; đặt bìa cạnh đèn. Nó dành cho khóa học thứ Hai; hãy mang nó theo. Chỉ tin này chưa xác định chắc đại từ chỉ đồ vật nào.',
        'Ben hỏi bìa hồ sơ hay đèn. Tom trả lời: bìa hồ sơ dành cho khóa học; đèn ở lại đây; chỉ mang bìa hồ sơ.',
    ],
}


def task(group,level,prompt,correct,wrong,answer,why,target,novelty,assessed_sources=None):
    options=list(wrong);options.insert(answer,correct)
    body='\n'.join(label+': '+text for label,text in PACKETS[group])
    stem=f'Hồ sơ đọc giả {group}. {META[group]}\n{body}\nChú giải: {GLOSSES[group]}\n\n{prompt}'
    TASKS.append(dict(
        question=dict(type='single',difficulty=level,stem=stem,options=options,answer=answer,explanation=why),
        primary_stage='B6',remediation_lesson='reading-practice',target=target,
        source='library/reading-evidence-and-short-texts.md'+('; library/personal-pronouns.md; library/pronoun-order-and-reflexives.md' if group=='S' else ''),novelty=novelty,
        passage_group=group,source_text_ids=[label for label,_ in PACKETS[group]],
        assessed_source_ids=assessed_sources or [label for label,_ in PACKETS[group]]))


task('O',1,
     'Theo O-1, kênh nào không còn vé để mua?',
     'Kênh bán trên Internet.',
     ['Quầy buổi tối của sự kiện.','Mọi kênh bán ở mọi nơi, không có ngoại lệ.','Văn phòng khóa học của hồ sơ Q.'],2,
     'Im Internet gibt es keine Karten mehr giới hạn phát biểu ở kênh Internet. O-2 còn nêu '
     'năm vé tại Abendkasse, nên không chuyển câu về một kênh thành hết vé ở mọi nơi. Văn '
     'phòng khóa học thuộc hồ sơ khác, không phải nguồn bán vé được nêu ở đây. Không tự thêm '
     'lý do kết thúc bán trực tuyến.',
     'Trích đúng phạm vi kênh bán của một trạng thái hết vé',
     'R18 hỏi dịch vụ miễn phí, R69 hỏi bảo đảm xe mượn; chưa có tác vụ đọc trạng thái vé '
     'được giới hạn riêng kênh trực tuyến. Không chỉ đổi giờ hoặc tên một cửa tiếp nhận.',assessed_sources=['O-1'])

task('O',2,
     'Một bản ghi viết Hết vé online nghĩa là buổi hòa nhạc bị hủy và không còn vé ở đâu cả. Chọn cách sửa dùng đủ O-1/O-2.',
     'Buổi hòa nhạc không bị hủy; Internet không còn vé, nhưng có năm vé chỉ mua tại quầy buổi tối.',
     ['Buổi hòa nhạc bị hủy, dù O-1 ghi không bị hủy.','Năm vé ở O-2 có thể mua trên Internet vì mọi vé dùng chung một kênh.',
      'Chỉ cần đổi giờ hòa nhạc thành 18 giờ; cả hai kết luận hủy/hết mọi nơi vẫn đúng.'],0,
     'O-1 nói Das Konzert fällt nicht aus; O-2 cho biết năm vé tại Abendkasse và nur dort. '
     'Hai nguồn tương thích vì nói trạng thái của hai kênh, không phải thông báo sau hủy '
     'thông báo trước. 18 giờ là giờ mở quầy, 19 giờ là giờ hòa nhạc. Không tự bảo đảm một '
     'người cụ thể sẽ mua được vé vì chưa biết ai mua trước.',
     'Ghép hai nguồn tương thích theo phạm vi kênh, giữ riêng trạng thái sự kiện và giờ quầy',
     'R11 hỏi lý do một cuộc họp thật sự bị hủy, R82 giới hạn ảnh hưởng dời một công đoạn. '
     'Câu mới bác việc đồng nhất kết thúc một kênh bán với hủy sự kiện hoặc hết mọi kênh.')

task('P',2,
     'Cụm Vier von diesen sechs trong P-1 lấy nhóm nào làm phạm vi để nói bốn người muốn học sáng?',
     'Sáu người đã nộp phiếu, không phải toàn bộ mười thành viên.',
     ['Bốn thành viên chưa trả lời.','Mọi thành viên của khóa học khác.','Mười buổi học đã diễn ra.'],1,
     'Diesen sechs quay lại sáu người đã nộp phiếu ở câu trước. Trong sáu phản hồi đó, '
     'bốn muốn sáng và hai muốn tối. Bốn thành viên còn lại chưa trả lời nên không được '
     'gán sở thích sáng/tối từ nhóm đã trả lời. Đây là đọc phạm vi của số và đại từ chỉ '
     'định, không phải đánh giá khảo sát có đại diện cho một quần thể bên ngoài hay không.',
     'Giữ nhóm được quy chiếu bởi diesen sechs thay vì lấy tổng số thành viên',
     'R70 đọc ba nhóm tuổi theo điều kiện; V101 giao lịch nghỉ của ba người. Chưa có câu '
     'phân biệt tổng nhóm với nhóm đã phản hồi và phạm vi von diesen sechs.')

task('P',3,
     'Bản tóm tắt viết Cả nhóm đã chọn học sáng vì bốn người chọn sáng; bốn người không trả lời chắc chắn chọn tối. Đối chiếu cả P-1/P-2, nhận xét nào có căn cứ?',
     'Chưa có lịch chốt; bốn trong sáu phản hồi chọn sáng, sở thích của bốn người chưa trả lời còn chưa biết.',
     ['Đã chốt sáng vì bốn phản hồi tự là lời quyết định của cả mười người.',
      'Đã chốt tối vì mọi người im lặng đều được tính là chọn tối.',
      'Không ai chọn sáng vì nhóm chưa có lịch chốt.'],3,
     'P-1 phân biệt sáu người trả lời với bốn người chưa trả lời; im lặng không được ghi '
     'thành một lựa chọn tối. P-2 nói lịch chưa chốt và thứ Sáu sẽ bàn kế hoạch. Chưa chốt '
     'lịch cũng không xóa bốn phản hồi muốn sáng đã nêu. Chỉ ghi điều được hỗ trợ ở đúng '
     'cấp: phản hồi của một nhóm con khác quyết định chung.',
     'Tách lựa chọn đã quan sát, phần chưa phản hồi và trạng thái quyết định chung',
     'R85 chỉ ra hai người chưa thỏa thuận nơi học; ở đây cần giữ riêng nhóm đã trả lời, '
     'nhóm chưa trả lời và quyết định của cả nhóm. Không biến phản hồi thiếu thành phiếu phản đối.')

task('Q',2,
     'Thông tin nào được cả Q-1 và Q-2 cùng hỗ trợ, dù chúng chưa thống nhất về phòng?',
     'Buổi gặp thứ Sáu 16–17 giờ và người tham gia được nhờ mang sách khóa học.',
     ['Phòng3 là phòng duy nhất có thể đúng.','Phòng5 chắc chắn mới hơn vì nguồn đó là email.',
      'Buổi gặp bị hủy vì có hai số phòng khác nhau.'],0,
     'Cả hai nguồn đều ghi Freitag von16 bis17Uhr và mang Kursbuch. Điểm khác nhau là '
     'Raum3 so với Raum5. Mâu thuẫn về một trường không làm mọi trường còn lại mất căn '
     'cứ; cũng không tự chứng minh hủy sự kiện. Phần giới thiệu hồ sơ chưa cho phép xếp '
     'email mới hơn thông báo.',
     'Tách phần giao thông tin có căn cứ khỏi một trường mâu thuẫn giữa hai nguồn',
     'R80 xác định trường giữ nguyên sau một cập nhật có thứ tự rõ. Hồ sơ mới có hai '
     'nguồn cùng ngày không chỉ định ưu tiên; cần đọc sự tương thích theo từng trường.')

task('Q',3,
     'Bạn cần ghi nơi đến cho buổi gặp. Với riêng hai nguồn cùng ngày trong Q, cách xử lý nào giữ đúng mức chắc chắn?',
     'Giữ thứ Sáu 16–17 giờ và yêu cầu mang sách; hỏi văn phòng xác nhận phòng 3 hay 5, chưa tự chọn nguồn ưu tiên.',
     ['Tự chọn phòng 5 vì email luôn là bản cuối dù không có thông tin như vậy.',
      'Tự chọn phòng 3 vì thông báo niêm yết luôn đúng hơn email trong mọi trường hợp.',
      'Xóa cả giờ và yêu cầu mang sách vì một trường mâu thuẫn làm mọi dữ kiện chắc chắn sai.'],2,
     'Không có giờ cập nhật hoặc lời đính chính để xác định phòng nào đang có hiệu lực. '
     'Hai nguồn cùng văn phòng, cùng buổi gặp và cùng ngày; định dạng email/niêm yết không '
     'tự tạo quy tắc ưu tiên. Chỉ trường phòng cần hỏi lại. Giữ các trường trùng khớp đã '
     'có căn cứ, thay vì tự bịa một bản mới nhất hoặc xóa toàn hồ sơ.',
     'Nhận diện xung đột chưa được phân giải và giới hạn yêu cầu làm rõ ở đúng trường',
     'R76 có nguồn/mốc công bố đã được chỉ định, R79 có tin mới thay người phụ trách. '
     'Câu mới không có quy tắc ưu tiên, nên không được áp lại chiến lược chọn bản sau một cách máy móc.')

task('R',2,
     'Nguồn nào giao nhiệm vụ cho lớp và nêu sản phẩm cần mang thứ Sáu?',
     'R-2: ba câu mới, mỗi câu cho một trong ba từ đã chọn.',
     ['R-1: cả lớp bắt buộc mang mười thẻ từ vào mỗi thứ Sáu.',
      'R-2: chín câu, vì mỗi một trong ba từ phải có ba câu.',
      'Không có nguồn nào nêu sản phẩm cần mang.'],1,
     'R-2 có Aufgabe für alle im Kurs, chọn drei Wörter và viết zu jedem Wort einen '
     'neuen Satz, rồi mang die drei Sätze vào thứ Sáu. Mỗi từ một câu tạo ba câu, không '
     'phải ba câu cho mỗi từ. R-1 là lời kể ở ngôi ich về việc đã làm, không tự là nhiệm '
     'vụ áp cho cả lớp.',
     'Phân biệt văn bản giao nhiệm vụ với lời kể cá nhân và đọc phép phân phối mỗi từ một câu',
     'R89 kiểm đủ hai thành phần/kênh/hạn của một bài nộp đã có quy định. Câu mới xác '
     'định văn bản nào có chức năng giao nhiệm vụ và đọc mỗi từ một câu, không thay tên tệp đính kèm.')

task('R',3,
     'Một người ghi Quy định lớp là học mười từ mỗi ngày và cách đó bảo đảm biết hết từ trong bài kiểm. Chọn bản sửa dựa cả R-1/R-2.',
     'Mười từ mỗi ngày là thói quen trong lời kể cá nhân; nhiệm vụ đang nêu là ba từ/ba câu tuần này, và R-1 không báo đã biết hết từ.',
     ['Cả hai nguồn đều yêu cầu mười từ mỗi ngày và hứa kết quả hoàn hảo.',
      'Vì R-1 chưa biết hết nên không hề có nhiệm vụ của lớp trong R-2.',
      'Nicht alle chứng minh người kể không biết bất kỳ từ nào, nên cả lớp chắc chắn thất bại.'],3,
     'R-1 tự giới hạn Das ist mein Bericht, keine Regel và nói nicht alle Wörter '
     'gewusst. Không biến lời kể một thói quen thành quy định chung hoặc bảo đảm kết '
     'quả. R-2 là nhiệm vụ ba từ, mỗi từ một câu, của tuần này. Nicht alle chỉ bác việc '
     'biết hết, chưa cho biết chính xác biết bao nhiêu; không được đổi thành không biết '
     'bất kỳ từ nào hoặc suy kết quả của cả lớp.',
     'Giữ chức năng nguồn và phạm vi kết quả, không biến trải nghiệm thành quy tắc hoặc bảo đảm',
     'R86 giới hạn một lệnh cấm ở thư viện; câu mới phân biệt báo cáo cá nhân với nhiệm '
     'vụ lớp và lời hứa kết quả. Không dùng nguyên lý mọi thông tin đều là quy định hoặc mọi phủ định đều là số0.')

task('S',3,
     'Chỉ dùng S-1, trước khi lấy lời giải thích ở S-2 làm căn cứ: đã đủ để chắc chắn Sie trong Sie ist für den Kurs chỉ Mappe hay Lampe chưa?',
     'Chưa; trong mẫu chỉ đồ vật này cả Mappe và Lampe đều có thể là tiền ngữ, cần lời làm rõ thay vì chọn chắc chỉ từ S-1.',
     ['Chắc chắn Lampe, vì đại từ luôn chỉ danh từ gần nhất trong mọi câu.',
      'Chắc chắn Mappe ngay trong S-1, vì biết đáp án ở S-2 chứng minh S-1 đã tự nói rõ.',
      'Chắc chắn cả hai cùng lúc, vì ist ở đây là động từ số nhiều.'],1,
     'S-1 có hai danh từ giống cái số ít: die Mappe và die Lampe. Trong mẫu sie ist '
     'chỉ một đồ vật đã được giới hạn ở đề, nhưng S-1 không nói đủ để chắc chọn vật '
     'nào. Không có luật luôn chọn danh từ gần nhất. Lời giải thích ở S-2 giải quyết '
     'tham chiếu về sau, không làm S-1 tự có thêm thông tin lúc chỉ xét riêng nó. Ist '
     'là số ít trong mẫu này, không phải căn cứ cho cả hai cùng là chủ ngữ.',
     'Nhận ra tham chiếu đại từ chưa xác định khi giới hạn ở một nguồn, tránh dùng thông tin về sau để gán lại độ rõ của nguồn đầu',
     'R57 giữ chủ sở hữu dein trong một lời nhờ đã rõ, R52 xác định người phát biểu. '
     'Tác vụ mới có hai tiền ngữ cùng giống/số và yêu cầu đánh giá riêng S-1, không đổi tên người trong một đại từ đã rõ.',assessed_sources=['S-1'])

task('S',3,
     'Sau khi đọc cả S-1/S-2, cách ghi nào vừa giữ đúng yêu cầu đã được làm rõ vừa không bịa quy tắc đại từ cho mọi câu?',
     'Mang Mappe, để Lampe ở lại; lời trả lời của Tom trong S-2 xác định đồ vật, không tạo luật đại từ luôn chỉ từ gần nhất.',
     ['Mang Lampe vì quy tắc danh từ gần nhất luôn thắng cả lời giải thích trực tiếp.',
      'Mang cả hai vì mỗi lần sie xuất hiện lại phải chỉ một đồ vật khác.',
      'Bỏ cả hai vì một câu đầu có tham chiếu chưa rõ thì lời làm rõ sau không được sử dụng.'],0,
     'S-2 nói rõ Die Mappe ist für den Kurs, Die Lampe bleibt hier và Bring bitte '
     'nur die Mappe mit. Đáp án dựa lời làm rõ này, không dựa một luật khoảng cách '
     'giữa danh từ và đại từ. Không chia từng sie thành một đồ vật khác nếu nguồn '
     'không nói vậy; cũng không bỏ qua lời giải thích chỉ vì tin đầu chưa đủ rõ. '
     'Khi tự viết lại yêu cầu, nhắc tên Mappe/Lampe để người đọc không phải đoán.',
     'Dùng lời làm rõ để giải tham chiếu và viết lại đối tượng rõ tên mà không khái quát thành luật ngữ pháp giả',
     'R74 là quy trình sửa bản nháp biểu mẫu, R82 là giới hạn tác động của dời giờ. '
     'Ở đây nội dung cốt lõi là giải tham chiếu và phân biệt căn cứ từ hội thoại với một luật đại từ, không phải đổi trạng thái đơn đăng ký.')


if __name__=='__main__':
    apply_tasks(TASKS,'b6-reading',310,[1,4,5],domain='reading')
