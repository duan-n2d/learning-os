"""Review the final three original articles, preserving their material across splits."""
from pathlib import Path
import argparse,hashlib,json,re,yaml
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
EDITS={
'adjective-endings':[
('Tiếng Đức có hai cách dùng tính từ:', 'Trong bài này xét hai cách dùng tính từ thường gặp:'),
('Phần "có đuôi" nghe đáng sợ, nhưng ở A2 bạn chỉ cần vài bảng nhỏ.', 'Chuẩn bị: biết giống/số nhiều và Nominativ, Akkusativ, Dativ ở [bài cách](/library/de/cases-overview). Bài này ưu tiên tính từ thường dùng trước danh từ có der/ein; không coi mọi tính từ hoặc mọi danh ngữ đều theo đúng một mẹo.'),
('1. **Sau động từ** (*sein, werden, bleiben*): **không** có đuôi.', '1. **Dùng làm vị ngữ** với *sein, werden, bleiben*: tính từ thường dùng trong mẫu này **không** mang đuôi cách.'),
('*Der Film war lang.*', '*Der Film war lang.* (Bộ phim đã dài.)'),
('## Đuôi chỉ có hai kiểu: -e và -en', '## Sau der-Wort: -e và -en trong các bảng đang học'),
('**Mọi chỗ còn lại là -en.**', '**Các ô còn lại trong bảng này là -en.** Không áp bảng der-Wort cho danh ngữ không có mạo từ.'),
('- Dativ luôn **-en**.', '- Dativ sau các dạng ein-/kein-/mein- trong bảng là **-en**; không phải mọi Dativ đều như vậy.'),
('Câu ví dụ: *Er trägt einen warmen Mantel. Das ist ein schönes Hotel. Ich habe eine neue Wohnung. Wir wohnen in einer kleinen Stadt.*', 'Câu ví dụ: *Er trägt einen warmen Mantel.* (Anh ấy mặc một áo khoác ấm.) *Das ist ein schönes Hotel.* (Đó là một khách sạn đẹp.) *Ich habe eine neue Wohnung.* (Tôi có một căn hộ mới.) *Wir wohnen in einer kleinen Stadt.* (Chúng tôi sống trong một thành phố nhỏ.)'),
('Dùng đuôi của mạo từ xác định: *frisches Brot* (Nom./Akk. trung), *kalte Milch*, *gute Bücher*. Ví dụ: *Ich trinke gern kalten Tee. Es gibt frischen Kaffee.* Ở A2 cứ nhận biết là chính.', 'Khi không có mạo từ, nhiều đuôi tính từ tương ứng đuôi der/die/das đã học: *frisches Brot* (bánh mì tươi, Nom./Akk. trung), *kalte Milch* (sữa lạnh), *gute Bücher* (những sách hay). Nhưng phải xét cả cách: *Ich trinke gern kalten Tee.* (Tôi thích uống trà lạnh.) *Es gibt frischen Kaffee.* (Có cà phê mới pha.) Với Dativ, so *mit kaltem Wasser* (với nước lạnh) và *mit dem kalten Wasser* (với chỗ nước lạnh ấy): không có dem thì dùng -em, có dem thì -en. Số nhiều Nom./Akk. không mạo từ có *gute Bücher*, không phải cứ số nhiều là -en. Bảng không mạo từ ở Genitiv có ngoại lệ riêng; chưa suy ra toàn bộ hệ từ mẹo thay đuôi mạo từ.'),
('Một số tính từ bỏ **-e-** khi thêm đuôi: *teuer → ein teures Auto*, *dunkel → ein dunkles Zimmer*. Tính từ *hoch* đổi thành *hoh-*: *ein hohes Haus*.', 'Một số tính từ có biến đổi gốc khi thêm đuôi: *teuer → ein teures Auto* (một xe đắt), *dunkel → ein dunkles Zimmer* (một phòng tối); không phải cứ gặp -el/-er/-en là tự xóa mọi e. *hoch → ein hohes Haus* (một nhà cao). Tra gốc rồi mới gắn đuôi theo bảng.'),
('3. Nếu mạo từ **chưa** chỉ rõ (ein ở Nominativ giống đực/trung, không mạo từ): tính từ nhận đuôi **-er, -es**.', '3. Với ein ở Nom. đực/trung và Akk. trung, chú ý -er/-es. Không mạo từ còn có -e/-en/-em tùy cách, giống và số; không chỉ hai đuôi ấy.'),
('4. Dativ gần như luôn **-en**.', '4. Dativ sau der/ein/kein/mein ở các bảng trên dùng -en. Không có mạo từ, đối chiếu *mit kaltem Wasser* và *mit kalter Milch* (với sữa lạnh), không đoán -en.'),
],
'subordinate-clauses':[
('| als | khi (một lần trong quá khứ) |', '| als | khi (mốc hoặc giai đoạn xác định trong quá khứ) |'),
('**Mệnh đề phụ (Nebensatz)** là mệnh đề không đứng một mình mà bổ sung cho mệnh đề chính. Quy tắc quan trọng nhất: sau liên từ phụ thuộc, **động từ chia đứng cuối mệnh đề**. Mệnh đề phụ luôn tách khỏi mệnh đề chính bằng **dấu phẩy**.', 'Chuẩn bị: biết câu V2, động từ tách, modal và Perfekt. Bài này luyện mệnh đề phụ có liên từ weil/dass/wenn/ob trong câu viết trung tính: chúng phụ thuộc vào một mệnh đề khác và được phân cách bằng **dấu phẩy**. Động từ tạo **khung phải**; ở các mẫu đơn giản dưới đây, dạng đã chia nằm cuối mệnh đề phụ. Không suy thành mọi Nebensatz đều bắt đầu bằng bốn liên từ này hoặc luôn cần đúng một Hauptsatz sát bên.'),
('*Als ich Kind war, wohnte ich auf dem Land.*', '*Als ich Kind war, wohnte ich auf dem Land.* (Khi còn là trẻ con, tôi sống ở nông thôn.)'),
('*Er geht arbeiten, obwohl er krank ist.*', '*Er geht arbeiten, obwohl er krank ist.* (Anh ấy đi làm mặc dù bị ốm.)'),
('*Bevor ich gehe, trinke ich einen Kaffee.*', '*Bevor ich gehe, trinke ich einen Kaffee.* (Trước khi đi, tôi uống một cà phê.)'),
('*Nachdem ich gegessen habe, gehe ich spazieren.*', '*Nachdem ich gegessen habe, gehe ich spazieren.* (Sau khi ăn xong, tôi đi dạo.)'),
('*Während ich koche, hört er Musik.*', '*Während ich koche, hört er Musik.* (Trong khi tôi nấu, anh ấy nghe nhạc.)'),
('## Cấu trúc câu', 'Các liên từ ngoài weil/dass/wenn/ob trong bảng là phần mở rộng để nhận diện. Chưa cần tự tạo hệ thì phức với nachdem; học các dạng quá khứ trong câu mẫu trước.\n\n## Cấu trúc câu'),
('*Ich lerne Deutsch, weil ich in Deutschland arbeiten möchte.*', '*Ich lerne Deutsch, weil ich in Deutschland arbeiten möchte.* (Tôi học tiếng Đức vì muốn làm việc tại Đức.)'),
('Nếu có nhiều động từ (modalverb + nguyên mẫu, Perfekt), **động từ chia đứng cuối cùng**:', 'Với **modal Präsens + nguyên mẫu** hoặc **Perfekt đơn** trong các mẫu sau, động từ chia nằm sau dạng không chia:'),
('Động từ tách: tiền tố dính lại: *..., weil der Zug um zehn Uhr **ankommt**.*', 'Động từ tách viết liền ở mẫu này: *..., weil der Zug um zehn Uhr **ankommt**.* (…vì tàu đến lúc mười giờ.) Khung phải không luôn là từ cuối tuyệt đối: phần so sánh hay mệnh đề khác có thể theo sau, như *…, weil er besser spielt als ich.* (…vì anh ấy chơi tốt hơn tôi.) Tổ hợp Perfekt có modal và nguyên mẫu còn có quy tắc riêng; chưa tự áp “động từ chia cuối cùng” cho mọi cụm nhiều động từ.'),
('Khi mệnh đề phụ đứng **trước**, toàn bộ mệnh đề là "vị trí 1" nên mệnh đề chính bắt đầu bằng **động từ** (vị trí 2):', 'Khi một mệnh đề phụ nguyên nhân/điều kiện đứng **trước** trong các mẫu trần thuật này, cả mệnh đề chiếm "vị trí 1" của câu chính; động từ chia của câu chính theo ngay dấu phẩy:'),
('*Weil ich krank bin, bleibe ich zu Hause.*', '*Weil ich krank bin, bleibe ich zu Hause.* (Vì bị ốm, tôi ở nhà.)'),
('*Wenn es regnet, **bleibe** ich zu Hause.*', '*Wenn es regnet, **bleibe** ich zu Hause.* (Nếu trời mưa, tôi ở nhà.)'),
('## weil, denn, deshalb: ba cách nói "vì"', '## weil/denn nêu nguyên nhân, deshalb nêu hệ quả'),
('Ba câu trên có cùng nghĩa. Trong bài thi viết A2, câu có **weil** thường được đánh giá cao vì cho thấy bạn biết trật tự mệnh đề phụ.', 'Ba câu mô tả cùng quan hệ ốm→ở nhà, nhưng deshalb nghĩa là “vì thế”, không phải liên từ “bởi vì”. Deshalb chỉ ở ngay trước động từ khi chính nó chiếm ô 1; *Ich bleibe deshalb zu Hause.* (Vì thế tôi ở nhà.) cũng đúng. Chọn cấu trúc diễn đạt đúng ý; chỉ thêm weil không tự được cộng điểm viết. Khẩu ngữ có weil + V2 trong một số chức năng hội thoại; ở bài này tập mẫu viết weil với khung phải, không kết luận mọi người bản ngữ nói V2 đều “sai tiếng Đức”.'),
('- **als**: một sự kiện **trong quá khứ**:', '- **als**: thời điểm hoặc giai đoạn xác định **trong quá khứ**, không giới hạn một hành động chớp nhoáng:'),
('*Weißt du, ob der Laden noch offen ist?*; còn câu hỏi có từ hỏi giữ nguyên từ hỏi: *Ich weiß nicht, wann er kommt.*', '*Weißt du, ob der Laden noch offen ist?* (Bạn biết cửa hàng còn mở không?); câu hỏi có từ hỏi giữ từ hỏi: *Ich weiß nicht, wann er kommt.* (Tôi không biết khi nào anh ấy đến.)'),
],
'goethe-exam-study-plan':[
('Chứng chỉ được nhiều tổ chức công nhận khi nộp hồ sơ visa, học nghề hay làm việc.', 'Việc chấp nhận chứng chỉ tùy nơi tiếp nhận hồ sơ; hãy hỏi đúng cơ quan trước khi đăng ký thi.'),
('| **Schreiben** (viết) | Viết thư/email/tin nhắn ngắn, điền mẫu đơn | Làm đủ các ý được yêu cầu, bài viết ngắn vài câu |', '| **Schreiben** (viết) | A1 có điền mẫu và viết ngắn; mẫu A2 người lớn có SMS và email | Đọc đúng yêu cầu của từng đề, không áp một khung thư cho mọi tin nhắn |'),
('Thời lượng tham khảo: ở A1 mỗi phần viết/đọc khoảng 20-25 phút; ở A2 phần viết/đọc khoảng 30 phút. Đề mẫu chính thức nằm trên trang Goethe-Institut và trên các lớp luyện thi.', 'Đối chiếu ngày 03/12/2026 với quy định công bố bản 01/09/2025, dành cho **A1 Start Deutsch 1 và A2 người lớn**:\n\n| Bài thi | Hören | Lesen | Schreiben | Sprechen thông thường |\n|---|---|---|---|---|\n| A1 Start Deutsch 1 | khoảng 20 phút | 25 phút | 20 phút | nhóm, 15 phút |\n| A2 | khoảng 30 phút | 30 phút | 30 phút | cặp, 15 phút |\n\nTổng ba phần thi viết lần lượt 65 và 90 phút. Đây là thời lượng thông thường; trường hợp hỗ trợ đặc biệt theo quy định riêng. Dùng [quy định A1](https://www.goethe.de/pro/relaunch/prf/de/Durchfuehrungsbestimmungen_A1_Start_Deutsch_1.pdf) và [quy định A2](https://www.goethe.de/pro/relaunch/prf/de/Durchfuehrungsbestimmungen_A2.pdf), không lấy đồng hồ mock của ứng dụng thay thời gian thi thật.'),
('Mỗi kỹ năng thường quy về thang 100 điểm; muốn đạt cần tối thiểu khoảng **60%** tổng thể (theo thang chấm của từng phần thi). Hãy xem hướng dẫn của đơn vị tổ chức để biết điều kiện chính xác, vì có thể thi từng phần riêng (modular) hay thi cùng ngày.', 'Hai bài thi nêu trên có tối đa **100 điểm tổng**, mỗi kỹ năng tối đa 25, không phải mỗi kỹ năng 100. A1 cần ít nhất 60/100 và dự đủ các phần. A2 còn yêu cầu ít nhất **45/75 phần viết tổng hợp** (nghe+đọc+viết) và **15/25 nói**, đồng thời đủ các phần và tổng từ 60. Ví dụ A2 viết 50 + nói 10 = 60 vẫn chưa đạt vì nói thiếu 15. Không suy quy định mô-đun B1 trở lên sang A1/A2; việc thi lại phần nào phải theo quy định và trung tâm, không hứa được chọn thi riêng từng kỹ năng.'),
('Giám khảo thường quan tâm bốn điều:', 'Dùng bốn câu hỏi sau để tự sửa; đây không phải bốn tiêu chí chấm độc lập có trọng số bằng nhau của Goethe:'),
('4. **Ngữ pháp**: đúng ở trình độ A2 (vị trí động từ, Perfekt, Akkusativ/Dativ).', '4. **Ngữ pháp**: dùng đúng các cấu trúc cần cho ý định diễn đạt, không cố nhét Perfekt vào đề chỉ hỏi lịch sắp tới.\n\n[Mẫu A2 chính thức](https://bfu.goethe.de/a2_mod_2MX5/schreiben.php) công bố tiêu chí hoàn thành nhiệm vụ, register và ngôn ngữ; phạm vi gồm mạch lạc, từ vựng, cấu trúc và mức cản trở hiểu. SMS mẫu yêu cầu 20–30 từ, email 30–40 từ; đọc hướng dẫn của đề cụ thể. Xem [viết theo người nhận](/library/de/a2-writing-and-messages) để luyện với hồ sơ tự tạo.'),
('Giả sử bạn học khoảng 45-60 phút mỗi ngày (một phiên 25 phút buổi sáng và một phiên ngắn buổi tối).', 'Kế hoạch tám tuần dưới đây là **một vòng ôn mẫu**, phù hợp hơn khi đã học nền tảng; không cam kết từ số 0 đạt A2. Học 45–60 phút/ngày trong 56 ngày là 42–56 giờ tổng gồm học và thực hành, không phải số giờ giảng cộng thêm một lần nữa. Theo dõi riêng phút đọc bài, ôn thẻ, nghe/nói, viết và sửa lỗi.'),
('bộ thẻ 50 động từ', 'deck de-verbs-50 hiện có 55 thẻ'),
('| 8 | Ôn và thi thử | Làm thi thử trong ứng dụng, viết 3 bài mẫu, sửa lỗi |', '| 8 | Ôn và thử năng lực | Quiz nội bộ để tìm lỗi; làm mẫu chính thức theo từng kỹ năng, viết bài mới và nhờ phản hồi nói/viết |'),
('nghe bản tin tiếng Đức chậm, đọc một đoạn ngắn.', 'nghe đoạn A1/A2 từ nguồn học hoặc [trang luyện A1](https://www.goethe.de/de/spr/prf/ueb/pa1.html)/[A2](https://www.goethe.de/de/spr/prf/ueb/pa2.html), rồi đọc bản chép sau khi nghe; chọn một đoạn ngắn thay vì bắt đầu bằng bản tin quá khó.'),
('nói chậm, nhìn giám khảo, nếu không hiểu hãy hỏi lại bằng *Wie bitte?* hoặc *Können Sie das bitte wiederholen?*', 'nói đủ rõ với người đối thoại, hỏi lại nếu cần: *Wie bitte?* (Xin nhắc lại ạ?) hoặc *Können Sie das bitte wiederholen?* (Ông/bà có thể nhắc lại không ạ?). Tập luân phiên hỏi–đáp; không học thuộc một độc thoại thay mọi phần nói.'),
('Làm bài thi thử trong ứng dụng (30 câu, 45 phút) để đo tiến độ sau mỗi hai tuần. Phần Schreiben dùng ba đề mẫu có tiêu chí chấm; hãy tự viết rồi so với gợi ý. Mỗi buổi học trong lộ trình dài khoảng 25 phút để dễ giữ nhịp khi đi làm.', 'Mock 30 câu/45 phút trong ứng dụng là bài đo nội bộ theo cấu hình track, không mô phỏng đủ thời lượng hoặc bốn kỹ năng Goethe. Ba đề essay có rubric giúp tự sửa; điểm trắc nghiệm không chấm phát âm, tương tác nói hoặc toàn bộ chất lượng viết. Dùng mẫu có audio và bạn luyện nói ngoài app để đánh giá những phần ấy. Mỗi phiên path khoảng 25 phút để giữ nhịp; thời gian thực hành ngoài phiên phải ghi riêng, không gọi 29 phiên là toàn bộ công sức đạt A2.'),
],
}
PRACTICE={
'adjective-endings':'''## Thực hành: tìm phòng làm việc

Hồ sơ giả của Mai: cần một phòng sáng, một bàn nhỏ và ghế mới. Chọn ba câu: *Ich suche ein helles Zimmer.* (Tôi tìm một phòng sáng.) *Ich brauche einen kleinen Tisch.* (Tôi cần một bàn nhỏ.) *Die neuen Stühle sind bequem.* (Những chiếc ghế mới thì thoải mái.) Với mỗi cụm, ghi cách, giống/số và loại mạo từ trước khi chọn đuôi; bequem là vị ngữ nên không thêm -en chỉ vì chủ ngữ số nhiều.

Đổi câu bàn sang Dativ với mit: *Mit einem kleinen Tisch habe ich mehr Platz.* (Với một bàn nhỏ tôi có nhiều chỗ hơn.) Đổi tiếp thành số nhiều không mạo từ: *Kleine Tische passen hier gut.* (Bàn nhỏ hợp chỗ này.) Hai lần biến đổi buộc chọn lại bảng, không giữ -en từ câu cũ. Tự kiểm năm cụm đều giải thích được đuôi; nếu kẹt, tra Tisch: der và viết khung einen/einem trước rồi mới điền tính từ.
''',
'subordinate-clauses':'''## Thực hành: báo lịch cho nhóm

Hồ sơ giả: Lan ở nhà vì tàu bị hủy; Lan không biết liệu họp có bắt đầu lúc chín giờ không. Viết *Lan bleibt zu Hause, weil der Zug ausfällt.* (Lan ở nhà vì tàu bị hủy.) *Sie weiß nicht, ob die Besprechung um neun Uhr beginnt.* (Cô ấy không biết liệu cuộc họp có bắt đầu lúc chín giờ không.) Khoanh ausfällt/beginnt và giải thích vì sao không dùng câu hỏi trực tiếp sau ob.

Đổi câu đầu sang weil ở đầu: *Weil der Zug ausfällt, bleibt Lan zu Hause.* (Vì tàu bị hủy, Lan ở nhà.) Giữ đúng sự việc; không viết thêm sie/Lan sau một chủ ngữ đã có. Viết cách nêu hệ quả: *Der Zug fällt aus, deshalb bleibt Lan zu Hause.* (Tàu bị hủy, vì vậy Lan ở nhà.) Tự kiểm bốn câu có dấu phẩy, đúng động từ chia và không đổi nguyên nhân thành hệ quả. Nếu kẹt, viết hai câu V2 độc lập trước, chọn một liên từ rồi chỉ chuyển phần thuộc mệnh đề đó.
''',
'goethe-exam-study-plan':'''## Thực hành: chọn việc cần ôn từ bằng chứng

Nhật ký giả của Nam có hai kết quả A2 để tập đọc quy định, không phải điểm ứng dụng: lần một viết tổng hợp 48/75, nói 12/25; lần hai 46/75 và 16/25. Lần một tổng 60 vẫn thiếu ngưỡng nói; lần hai vượt hai ngưỡng và tổng 62. Đừng lấy một quiz ngữ pháp 80% bù cho kỹ năng nói chưa được đo.

Lập tuần ôn 5 ngày × 45 phút = 225 phút: mỗi ngày đọc quy tắc 10, nghe/nói với nguồn và bạn luyện 15, tự viết 10, sửa bài 10. Ghi tách 50 phút học với 175 phút thực hành/sửa trong tuần; đây là cách phân loại cho lịch này, không quy đổi thành giờ tín chỉ. Sau tuần, so hai bài mới có cùng loại nhiệm vụ, ghi số ý đủ và lỗi gây khó hiểu, không chỉ so số câu đã làm.

Nếu kẹt ở nghe/nói, mở mẫu chính thức có audio/video thay vì làm thêm trắc nghiệm ngữ pháp. Trước ngày thi, đọc lại hướng dẫn/đăng ký tại trung tâm; không dùng một bài viết trong kho để quyết định yêu cầu giấy tờ hay điều kiện thi lại.
''',
}
SPLITS={
'adjective-endings':('## Tính từ đứng một mình trước danh từ (không mạo từ)','adjective-comparison-and-practice','Không mạo từ, so sánh và thực hành đuôi tính từ'),
'subordinate-clauses':('## dass','clause-meaning-and-practice','Chọn dass, wenn, als, ob và nối ý theo ngữ cảnh'),
'goethe-exam-study-plan':('## Kế hoạch 8 tuần cho người đi làm','goethe-study-routine-and-practice','Vòng ôn tám tuần và tự kiểm tiến độ học tiếng Đức'),
}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    target=E/'final-library-review.json';assert not target.exists(),'Already applied'
    path=R/'path.yaml';pathbefore=path.read_text(encoding='utf-8');pathafter=pathbefore;rows=[];writes=[]
    for slug,edits in EDITS.items():
        p=R/'library'/(slug+'.md');before=p.read_text(encoding='utf-8');reviewed=before
        for old,new in edits:assert reviewed.count(old)==1,(slug,old);reviewed=reviewed.replace(old,new)
        reviewed=reviewed.rstrip()+'\n\n'+PRACTICE[slug].strip()+'\n'
        marker,tail,title=SPLITS[slug];assert reviewed.count(marker)==1
        front,body=reviewed.split('---',2)[1:];head,rest=body.split(marker,1);rest=marker+rest;meta=yaml.safe_load(front)
        first='---'+front+'---'+head.rstrip()+f'\n\nĐọc tiếp [{title}](/library/de/{tail}) để hoàn thành bài và thực hành.\n'
        tailmeta=dict(meta);tailmeta.update(title=title,summary=title+'. Học phần trước trước khi thực hành.',order=meta['order']+20)
        second='---\n'+yaml.safe_dump(tailmeta,allow_unicode=True,sort_keys=False).strip()+'\n---\n\n# '+title+f'\n\nNối tiếp [{meta["title"]}](/library/de/{slug}); dùng bảng và quy tắc phần trước để giải thích lựa chọn.\n\n'+rest.rstrip()+'\n'
        q=R/'library'/(tail+'.md');assert not q.exists()
        for text in [first,second]:assert 400<=len(text.split())<=900,(slug,len(text.split()))
        pattern=r'^[ ]+url: /library/de/'+re.escape(slug)+r'\s*$'
        def link(m):
            indent=re.match(r' *',m.group()).group();return m.group().rstrip()+'\n'+indent[:-2]+'- title: '+json.dumps(title,ensure_ascii=False)+'\n'+indent+'url: /library/de/'+tail
        updated=re.sub(pattern,link,pathafter,flags=re.M);assert updated!=pathafter;pathafter=updated
        writes.extend([(p,first),(q,second)]);rows.append({'slug':slug,'before':before,'edits':[{'old':a,'new':b} for a,b in edits],'practice':PRACTICE[slug].strip(),'reviewed':reviewed,'head':head,'tail_text':rest,'continuation':tail,'outputs':[{'slug':s,'text':t,'words':len(t.split())} for s,t in [(slug,first),(tail,second)]]})
    yaml.safe_load(pathafter)
    print(json.dumps({'apply':args.apply,'words':{o['slug']:o['words'] for r in rows for o in r['outputs']}},ensure_ascii=False))
    if not args.apply:return
    for p,text in writes:p.write_text(text,encoding='utf-8')
    for row in rows:
        for o in row['outputs']:o['sha256']=hashlib.sha256((R/'library'/(o['slug']+'.md')).read_bytes()).hexdigest()
    path.write_text(pathafter,encoding='utf-8');target.write_text(json.dumps({'status':'applied-original-slugs-preserved','rows':rows,'path_before':pathbefore,'path_after':pathafter,'seeded':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
