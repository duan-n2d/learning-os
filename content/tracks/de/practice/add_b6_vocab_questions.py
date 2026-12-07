"""Append ten distinct vocabulary tasks after their dedicated preparation lesson."""
from add_b6_grammar_a_questions import apply_tasks

TASKS = []
SOURCE = 'library/b6-vocabulary-perspective-and-process.md'


def task(level, stem, options, answer, explanation, target, novelty):
    TASKS.append(dict(
        question=dict(type='single',difficulty=level,stem=stem,options=options,
                      answer=answer,explanation=explanation),
        primary_stage='B6',remediation_lesson='goethe-vocabulary-review',
        target=target,source=SOURCE,novelty=novelty))


task(1,
     'Trong tình huống nhà hàng, một nam nhân viên phục vụ mang thực đơn tới cho khách. '
     'Chọn danh từ gọi người phục vụ nam theo bài ôn, không gọi người khách hoặc bản thực đơn.',
     ['der Kunde','die Speisekarte','der Kellner','die Rechnung'],2,
     'Der Kellner là người phục vụ nam trong tình huống này. Der Kunde là khách hàng nam; '
     'die Speisekarte là thực đơn, die Rechnung là hóa đơn. Câu chỉ nhận diện vai của người đang '
     'phục vụ theo dữ kiện, không khẳng định mọi người mang thực đơn đều làm nghề Kellner hoặc '
     'khách đã thanh toán. Với người phục vụ nữ, bài nêu die Kellnerin.',
     'Nhận diện vai phục vụ theo danh từ, tách người với khách và đồ vật',
     'V79 phân biệt nghề/công ty/nơi làm, V80 nhận diện đồng nghiệp. Chưa có tác vụ nhận diện '
     'Kellner đối lập Kunde/Speisekarte/Rechnung; không hỏi lại từ Rechnung ở V15/V30.')

task(2,
     'Lea viết: Ich kenne die Lehrerin, aber ich weiß noch nicht, ob der Kurs am Freitag stattfindet. '
     'Stattfinden = diễn ra. Chọn bản ghi giữ đúng khác biệt kennen/wissen, không đoán lịch học.',
     ['Lea có quen cô giáo; chưa biết khóa học có diễn ra vào thứ Sáu không.',
      'Lea chưa quen cô giáo và đã biết chắc khóa học diễn ra vào thứ Sáu.',
      'Vì Lea quen cô giáo nên cô ấy chắc chắn đã biết lịch thứ Sáu.',
      'Lea khẳng định khóa học không bao giờ diễn ra vào thứ Sáu.'],0,
     'Kenne die Lehrerin cho biết có quen/biết cô giáo; weiß noch nicht, ob ... giữ thông tin '
     'có diễn ra thứ Sáu hay không là chưa biết. Biết một người không tự kéo theo biết lịch '
     'của họ. Noch nicht không phải nie, và không được đổi phần chưa biết thành câu phủ định '
     'khóa học. Bản ghi không cần thêm giờ, địa điểm hoặc một lời xác nhận chưa có.',
     'Tách sự quen biết người khỏi tri thức về một sự kiện',
     'V109 phân biệt kiến thức/khả năng/ý muốn trong ba trường quá khứ; V106 đọc verstehen. '
     'Câu mới đối chiếu kennen một người với wissen thông tin, không hỏi lại việc có biết đáp án hay không.')

task(2,
     'Nhật ký: Ich habe meinen Schlüssel gesucht, aber ich habe ihn noch nicht gefunden. '
     'Chọn bản ghi đúng phạm vi của suchen/finden; câu không nói rõ người viết hiện còn tiếp tục tìm hay không.',
     ['Chưa từng có hoạt động tìm kiếm nào.',
      'Đã tìm thấy chìa khóa rồi nhưng chưa mang về nhà.',
      'Chìa khóa chắc chắn sẽ không bao giờ được tìm thấy.',
      'Đã có việc tìm kiếm, nhưng chưa tìm thấy; việc hiện còn tìm tiếp hay không chưa được nói rõ.'],3,
     'Habe ... gesucht báo đã tìm kiếm; noch nicht gefunden báo chưa tìm thấy. Không được '
     'đổi một quá trình tìm thành kết quả tìm thấy, cũng không suy không bao giờ tìm được. '
     'Perfekt gesucht ở đây không tự xác nhận người viết vẫn đang tiếp tục tìm tại thời điểm '
     'đọc nhật ký. Câu chưa nói chìa khóa ở đâu hoặc ai đang giữ nó.',
     'Phân biệt hoạt động tìm kiếm, kết quả tìm thấy và trạng thái tiếp tục chưa được nêu',
     'V108 đã nêu mất và tìm thấy qua hai người rồi giới hạn việc trả lại. Đây là phân biệt '
     'suchen với finden khi chưa có kết quả, không thay một đồ vật trong cùng câu mất/tìm thấy.')

task(2,
     'Khách nói về áo: Die Jacke gefällt mir, aber von der Größe her passt sie mir nicht. '
     'Chọn bản ghi giữ đúng việc thích và việc vừa cỡ, không tự thêm chật/rộng hoặc quyết định mua.',
     ['Khách không thích áo nhưng áo vừa cỡ.',
      'Khách thích áo nhưng áo không vừa cỡ; chưa rõ cụ thể quá chật hay quá rộng và chưa có lời nhận mua.',
      'Khách chắc chắn thấy áo quá chật và đã thanh toán.',
      'Vì khách thích áo nên áo chắc chắn vừa cỡ.'],1,
     'Gefällt mir nói khách thích/hợp ý với áo. Von der Größe her passt ... nicht giới hạn '
     'phần không phù hợp ở kích cỡ; không cho biết chật hay rộng. Thích một món không tự chứng '
     'minh vừa cỡ hoặc đã mua. Ở tình huống khác passen có thể có nghĩa rộng hơn, nhưng câu này '
     'đã ghi rõ đang xét Größe. Không đổi hai chiều đánh giá thành một kết luận chung là khách không thích.',
     'Giữ độc lập đánh giá hợp ý và phù hợp kích cỡ',
     'V58 đã nói rõ quá nhỏ rồi hỏi cỡ lớn hơn; V73 giữ màu và đổi cỡ. Ở đây không được suy chiều '
     'đổi cỡ, phải phân biệt nghĩa passen/gefallen mà hai tác vụ cũ chưa kiểm.')

task(2,
     'Hai lượt riêng: (1) Frau Mertens fragt: Wo ist der Kursraum? Herr Wolf antwortet: Im Erdgeschoss. '
     '(Erdgeschoss = tầng trệt.) (2) Herr Wolf fragt: Haben Sie die Adresse? Frau Mertens hat noch nicht geantwortet. '
     'Chọn bản ghi đúng vai fragen/antworten ở cả hai lượt.',
     ['Ông Wolf là người hỏi trong cả hai lượt, bà Mertens đã trả lời cả hai.',
      'Bà Mertens đã cung cấp địa chỉ ở lượt hai, vì có một câu hỏi về địa chỉ.',
      'Lượt một bà Mertens hỏi và ông Wolf đáp; lượt hai ông Wolf hỏi, bà Mertens chưa đáp.',
      'Ông Wolf chưa trả lời bất kỳ câu hỏi nào; cả hai lượt đều chưa có lời đáp.'],2,
     'Fragt là hỏi, antwortet là trả lời. Lượt một có lời đáp của ông Wolf về phòng học. '
     'Lượt hai ông trở thành người hỏi; bà Mertens chưa trả lời, nên chưa có thông tin bà '
     'có địa chỉ hay không. Vai có thể đổi giữa các lượt, không gắn cố định một người với '
     'hỏi hoặc đáp. Noch nicht geantwortet cũng không khẳng định bà sẽ không trả lời sau đó.',
     'Theo dõi vai hỏi/đáp đổi giữa các lượt và tách câu hỏi khỏi thông tin đã trả lời',
     'V82 nhờ lặp lại, V72 sửa đơn và chờ bếp trả lời. Câu mới theo dõi sự đổi vai fragen/antworten '
     'của hai người qua hai lượt, không thay món ăn trong cùng yêu cầu nhờ nói lại.')

task(3,
     'Lea và Nam đang ở quầy lễ tân; hồ sơ ở phòng học, bà Wolf ở văn phòng. Lea nhờ Nam: '
     'Hol bitte die Unterlagen aus dem Kursraum und bring sie zu Frau Wolf ins Büro. '
     'Chọn bản ghi giữ người làm, điểm lấy và đích mang tới, không tự thêm một chặng phải quay lại quầy.',
     ['Bà Wolf phải tự đi từ văn phòng tới phòng học để lấy hồ sơ.',
      'Nam mang hồ sơ từ văn phòng về quầy; không cần tới phòng học.',
      'Nam bắt buộc mang hồ sơ về quầy cho Lea trước, vì mọi holen đều phải quay về đúng điểm xuất phát.',
      'Nam đi lấy hồ sơ ở phòng học rồi mang tới văn phòng cho bà Wolf; lời nhờ không bắt buộc thêm chặng về quầy.'],3,
     'Hol ... aus dem Kursraum yêu cầu Nam đi lấy hồ sơ từ phòng học. Bring sie ... ins Büro '
     'nêu đích mang tiếp là văn phòng chỗ bà Wolf; Lea là người nhờ, không tự trở thành đích '
     'nhận hồ sơ. Trong lời nhờ không có bước về quầy trước. Không áp nghĩa đi lấy trong mẫu '
     'này thành luật mọi holen hoặc abholen đều phải quay về một địa điểm cố định. Cả hai '
     'động từ đều hướng tới Nam trong lời nhờ; không chuyển người làm thành bà Wolf.',
     'Phối hợp holen/bringen theo điểm lấy, đích vận chuyển và góc nhìn người nhờ',
     'V49 kiểm mitbringen, V75 phân biệt lên/đổi/xuống xe; phiếu B6 có abholen. Đây là chuỗi '
     'đi lấy rồi mang tới một đích khác người nhờ, kiểm góc nhìn của holen/bringen chứ không đổi tên các trạm.')

task(3,
     'Hai việc thuê khác nhau: Nora mietet ein Zimmer von Herrn Haas. '
     'Herr Haas mietet für seine Tochter ein anderes Zimmer von Frau Lang. '
     'Chọn bản ghi giữ nghĩa mieten/vermieten theo từng việc, không gắn ông Haas với một vai duy nhất.',
     ['Với Nora, ông Haas là phía cho thuê; ở việc thứ hai ông Haas thuê một phòng khác từ bà Lang cho con gái.',
      'Vì ông Haas cho Nora thuê nên ông không thể là người thuê ở bất kỳ việc nào khác.',
      'Nora cho ông Haas thuê phòng, còn bà Lang thuê phòng từ con gái ông.',
      'Hai câu chắc chắn nói cùng một phòng, vì cả hai đều có chữ Zimmer.'],0,
     'Nora mietet ... von Herrn Haas nhìn từ phía Nora thuê; cùng việc ấy có thể nói '
     'Herr Haas vermietet ... an Nora. Câu thứ hai nói ông Haas thuê một phòng khác cho con '
     'gái từ bà Lang. Ein anderes Zimmer ngăn gộp hai phòng. Vai thay theo việc đang xét; '
     'không có quy tắc một người đã cho thuê thì không thể thuê nơi khác. Câu không cho phép '
     'thêm kết luận về người sở hữu tài sản hoặc đảo người thuê/người cho thuê.',
     'Giữ hai phía thuê/cho thuê khi một người tham gia hai giao dịch ở hai vai khác nhau',
     'V61 ghép danh từ Miete/Vermieter của một phiếu, V74 tính ngân sách nhà. Câu mới kiểm '
     'mieten/vermieten theo hai góc nhìn và một người đổi vai giữa hai việc, không đổi giá của cùng phiếu thuê.')

task(3,
     'An lernt Deutsch und unterrichtet Vietnamesisch. Mara unterrichtet Deutsch und lernt Vietnamesisch. '
     'Chọn bản ghi đủ hoạt động và ngôn ngữ của từng người, không tự ghép họ thành một cặp thầy–trò.',
     ['An dạy tiếng Đức và học tiếng Việt; Mara học tiếng Đức và dạy tiếng Việt.',
      'Cả hai chỉ học tiếng Đức; unterrichten không thêm hoạt động khác.',
      'An học tiếng Đức/dạy tiếng Việt; Mara dạy tiếng Đức/học tiếng Việt; chưa biết họ có dạy cho nhau không.',
      'Chắc chắn Mara dạy tiếng Đức cho An và An dạy tiếng Việt cho Mara, dù câu không nêu người học của họ.'],2,
     'Lernt là học; unterrichtet là dạy trong các mẫu này. Cần giữ cặp An–học Đức, An–dạy '
     'Việt, Mara–dạy Đức, Mara–học Việt. Cùng ngôn ngữ phù hợp không tự xác nhận quan hệ '
     'thầy–trò giữa hai người, vì câu chưa nói ai dạy cho ai. Một người có thể vừa học một '
     'ngôn ngữ vừa dạy ngôn ngữ khác; không gán vai học/dạy cố định cho mọi hoạt động của người đó.',
     'Gắn lernen/unterrichten với đúng ngôn ngữ và giữ quan hệ giữa hai người là chưa biết',
     'V79 phân biệt nghề/công ty/nơi làm; V100 giữ sở thích và năng lực. Đây là học/dạy ở hai '
     'ngôn ngữ với quan hệ thầy–trò chưa được nêu, không thay tên hai nghề trong phiếu giới thiệu cũ.')

task(3,
     'Hai ghi chú: (1) Wir ziehen am Montag nach Leipzig um. '
     '(2) Nach der Arbeit ziehen wir uns um und gehen ins Kino. '
     'Người ghi hộ viết Cả hai đều thông báo đổi chỗ ở. Chọn cách sửa giữ hai nghĩa của umziehen theo từng cụm.',
     ['Cả hai đều chỉ thay quần áo, vì mọi umziehen đều phải có nghĩa đó.',
      'Ghi chú một nói chuyển chỗ ở tới Leipzig; ghi chú hai nói thay quần áo sau giờ làm rồi đi xem phim, chưa nêu đổi chỗ ở.',
      'Ghi chú hai nói chuyển chỗ ở vào rạp chiếu phim, vì có cụm ins Kino.',
      'Ghi chú một nói cả nhóm đi thay quần áo ở Leipzig, còn ghi chú hai là chuyển nhà.'],1,
     'Nach Leipzig ở ghi chú một đi với mẫu umziehen về đổi nơi ở. Ở ghi chú hai, ziehen '
     'wir uns um là mẫu phản thân thay quần áo của chính nhóm; gehen ins Kino là hành động '
     'tiếp theo, không biến rạp thành nơi ở mới. Uns không chỉ một đích đến. Cần đọc cả cụm '
     'và ngữ cảnh; không áp một nghĩa duy nhất cho mọi umziehen. Bản ghi không tự cho biết '
     'nơi làm, địa chỉ hiện tại hoặc loại quần áo họ thay.',
     'Đọc nghĩa umziehen theo cụm phản thân và ngữ cảnh nơi ở, không truyền đích của hành động sau sang hành động trước',
     'V104 phân biệt anprobieren/ausprobieren theo đối tượng; chưa có umziehen về nơi ở so '
     'với sich umziehen về thay quần áo. Câu mới kiểm cùng một động từ đổi nghĩa theo cụm, không đổi hai đối tượng thử.')

task(3,
     'Phiếu giả: An và Lea đều ghi Ich bin heute früh aufgestanden. '
     'An có hẹn 9:00, có mặt 9:00; Lea có hẹn 8:50, có mặt 9:00. '
     'Chỉ xét giờ hẹn và giờ có mặt đã cho. Chọn bản ghi giữ nghĩa früh/pünktlich và đúng mốc của từng người.',
     ['Cả hai đúng giờ vì cùng dậy sớm và cùng đến lúc 9:00.',
      'Cả hai muộn 10 phút vì phải dùng giờ hẹn 8:50 của Lea cho cả nhóm.',
      'An muộn 10 phút, còn Lea đúng giờ vì giờ đến của hai người giống nhau.',
      'Cả hai báo dậy sớm; An có mặt đúng giờ hẹn, Lea muộn 10 phút. Dậy sớm không tự chứng minh đến đúng giờ.'],3,
     'Früh aufgestanden gắn với việc dậy sớm, không phải kết luận đã đến đúng giờ hẹn. '
     'An đến đúng 9:00 đã hẹn nên pünktlich trong phiếu. Lea đến 9:00 so với hẹn 8:50, '
     'muộn 10 phút. Cùng một giờ đến vẫn có quan hệ khác nhau với hai lịch hẹn. Không chuyển '
     'giờ hẹn của Lea sang An hoặc lấy từ früh của hành động thức dậy thay cho việc đối chiếu '
     'lịch. Câu chỉ kiểm lịch giả, không suy thói quen đi làm hoặc năng lực nói của người học.',
     'Phân biệt nhận định sớm theo hành động với đúng giờ theo từng lịch hẹn',
     'V25 dịch đến muộn; V77 kiểm một lịch đi–hẹn–về với thời lượng. Câu mới so hai mốc '
     'hẹn cho cùng giờ có mặt và ngăn truyền früh của thức dậy sang pünktlich của đến hẹn, không đổi phút của lịch cũ.')


if __name__ == '__main__':
    apply_tasks(TASKS,'b6-vocab',300,[1,4,5],domain='vocabulary')
