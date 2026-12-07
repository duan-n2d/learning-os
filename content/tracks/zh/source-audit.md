# Nguồn đối chiếu zh — đợt đầu

Chỉ đối chiếu các vấn đề pinyin/ngữ pháp độc lập với khung HSK.Chưa xác minh
phạm vi cấp học hoặc toàn bộ446 thẻ và16 bài library.

- [SAMR:GB/T16159-2012](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=5645BD8DB9D8D73053AD3A2397E15E74):trang trạng thái tiêu chuẩn mở được;không đồng nhất trạng thái với đã đọc toàn PDF.
- [PDF trên MOE](https://www.moe.gov.cn/ewebeditor/uploadfile/2015/01/13/20150113091717604.pdf):search có trích mục6.5.2 về nguyên điệu 一/不,nhưng mở PDF qua công cụ thất bại.Chưa ghi toàn văn đã kiểm.
- [Gansu:biến điệu](https://www.gsjtxy.edu.cn/jcjxb/content/169/t2024210-169-17094.html):đọc được nguyên điệu số thứ tự,nửa thanh3 trước thanh khác và chuỗi ba thanh3 theo nhóm/nhấn;dùng để soạn đề thay,chưa đưa vào bank.
- [IMNU:ngữ âm](https://pc.imnu.edu.cn/info/1063/1097.htm):search trích rõ 不 trong A不A đọc nhẹ,không gắn mọi 不 với duy nhất quy tắc trước thanh4.
- [Lanzhou:giáo án](https://sice.lzu.edu.cn/HdAtt/att/2017/05/20170522134328597.pdf):đọc phần trích ở trang79,很是 là kết cấu nhấn mạnh có dùng;không lấy nó làm sai tuyệt đối chỉ vì có 是.
- [MOE Taiwan:吃茶](https://dict.concised.moe.edu.tw/dictView.jsp?ID=31387&la=0&powerMode=0):entry mở được,ghi nghĩa uống trà;không dùng 吃茶 làm distractor sai tuyệt đối.
- [Nagoya:量詞](https://ocw.nagoya-u.jp/files/965/%E9%87%8F%E8%A9%9E%E3%83%97%E3%83%AA%E3%83%B3%E3%83%88(%E4%B8%B8%E5%B0%BE).pdf):search liệt kê 狗 cùng 条,nhưng text PDF trích bị lỗi font;không khẳng định đã kiểm ảnh trực quan.
- [Nghiên cứu lượng từ2025,Yanbian](https://hyxx.ybu.edu.cn/__local/8/B0/D6/FD5D6DBF12BC44178C486635D00_2BA13D0E_A7779F.pdf):search trích ví dụ 三条狗;full PDF mở qua công cụ thất bại.Ghi giới hạn thay vì coi mọi link có nội dung đầy đủ.

Không sao chép bài nguồn hoặc đề HSK thật.Các đáp án đề nghị đều do tác giả
soạn cho ngữ cảnh riêng.Kiểm Unicode dựa vào worker thật,không phải bản mô
phỏng viết lại;không gọi AI,D1 hoặc dịch vụ chấm phát âm.

## Đợt viết/render

Các rubric/model mới do tác giả tự soạn:nhân vật,hai nơi A/B,giá và thời tiết
trong mẫu đều giả định.Không dùng mẫu như dữ kiện du lịch hoặc số liệu đô thị
thật.Kiểm số ký tự Hán và dùng đủ các mảnh câu là kiểm artifact,không tự động
chứng minh toàn bộ ngữ pháp/naturalness đúng.

Bài biến điệu dùng phần đã đọc trên trang Gansu về nguyên điệu số thứ tự,
thanh3 theo nhóm nhịp và mô hình cao độ tương đối. Quy tắc ghi 一/不 đối chiếu
trích mục6.5.2 tìm được trong PDF MOE;vẫn giữ giới hạn chưa mở được toàn PDF.
Không nhận lời khẳng định sách hiện đại hầu hết ghi biến điệu như dữ kiện đã
được khảo sát.Không suy âm Hán Việt thành thanh Trung.

Renderer dùng React/CSS/SVG thật,nội dung YAML/Markdown hiện hành qua API
fixture,các write progress bị chặn.Không có D1 write hoặc seed.Kiểm render
không bao gồm lượt phát âm của người học và không thay đánh giá HSK thật.

## Thẻ chức năng/mẫu câu/giao tiếp

Đã mở cột âm Hán Việt trên các entry
[也](https://hvdic.thivien.net/wpy/%E4%B9%9F),
[都](https://hvdic.thivien.net/wpy/%E9%83%BD),
[又](https://hvdic.thivien.net/wpy/%E5%8F%88),
[了](https://hvdic.thivien.net/wpy/%E4%BA%86),
[的](https://hvdic.thivien.net/wpy/%E7%9A%84).
Thêm DÃ/ĐÔ/HỰU/LIỄU/ĐÍCH đúng trường han_viet,chọn cách đọc có nguồn và
không dùng nó như pinyin hoặc nghĩa Việt hiện đại tự động của từ ghép.

[汉典:得](https://zdic.net/hans/%E5%BE%97) phân biệt dé/děi/de;
[又](https://zdic.net/hans/%E5%8F%88) có nhiều chức năng,không một dấu thì;
[虽然](https://zdic.net/hans/%E8%99%BD%E7%84%B6) dùng nhượng bộ.
Giữ nguyên các ví dụ tự soạn gốc đã phù hợp,sửa lời giải quá tuyệt đối.
Không dựa vào nhãn HSK từ kết quả search để quyết định cấp;khung vẫn pending.
Các entry được đọc để đối chiếu cụ thể,không khẳng định đã kiểm toàn bộ331
trường Hán Việt gốc hoặc mọi quy tắc ngữ pháp trong446thẻ.

## Số, thời gian và lượng từ

Đã mở các entry [只](https://hvdic.thivien.net/wpy/%E5%8F%AA),
[碗](https://hvdic.thivien.net/wpy/%E7%A2%97),
[棵](https://hvdic.thivien.net/wpy/%E6%A3%B5),
[趟](https://hvdic.thivien.net/wpy/%E8%B6%9F),
[套](https://hvdic.thivien.net/wpy/%E5%A5%97): cột Hán Việt và nghĩa tương
ứng cho CHÍCH/UYỂN/KHỎA/THẢNG/SÁO. 只 có CHỈ và CHÍCH; dùng CHÍCH cho
lượng từ, tương ứng dạng phồn 隻. 趟 có nhiều âm Hán Việt; THẢNG dùng cho
lần/chuyến đi, không lấy âm TRANH của nghĩa nhảy nhót.

[汉典: 场](https://zdic.net/hans/%E5%9C%BA) phân biệt lượng từ chǎng cho
hoạt động thể thao/văn nghệ và cháng với 雨. Ghi rõ nguồn từ điển cho cụm
mưa thay vì suy một âm cho mọi cách dùng chữ. Không dùng kết quả tìm kiếm
về dự thảo thẩm âm để tuyên bố một chuẩn mới đã có hiệu lực.

[Bảng quy đổi trên trang sử chí chính thức của Đài Châu](https://tzsz.zjtz.gov.cn/art/2019/1/16/art_1229206646_54282587.html)
có 1 市斤 = 500 g. Đây là trang sử chí/bảng quy đổi đã đọc, không kiểm toàn
bộ luật đo lường hiện hành. Nội dung dạy ghi phạm vi đại lục, không suy mọi
vùng dùng chữ 斤 đều có cùng khối lượng. Giá tiền ở các ví dụ là giả định.

## Tính từ và bộ thủ

[累](https://hvdic.thivien.net/wpy/%E7%B4%AF): đã đọc mục nghĩa mệt mỏi,
lao lụy/bì lụy và phân biệt nghĩa tích lũy. Chọn LỤY cho thẻ nghĩa mệt,
không tuyên bố LŨY sai ở mọi từ chứa chữ 累.
[冷](https://hvdic.thivien.net/wpy/%E5%86%B7) ghi LÃNH;
[错](https://hvdic.thivien.net/wpy/%E9%94%99) ghi THÁC/THỐ, dùng THÁC.
[肉](https://hvdic.thivien.net/wpy/%E8%82%89) có âm NHỤC.

Đối chiếu trực tiếp hình chữ và dòng bộ thủ trên 汉典:
[云](https://zdic.net/hans/%E4%BA%91) xếp 二,
[雾](https://zdic.net/hans/%E9%9B%BE) có 雨,
[刻](https://zdic.net/hans/%E5%88%BB) có 刂.
[月](https://zdic.net/hans/%E6%9C%88) và
[肉](https://zdic.net/hans/%E8%82%89) là hai mục chữ khác nhau. Thẻ gộp
giữ ID nhưng phân biệt dạng gần giống, không coi mọi 月 là bộ thịt.
Việc phân tích chữ hiện tại khác kể nguồn gốc lịch sử; không khẳng định
một câu chuyện ghi nhớ là bằng chứng từ nguyên.

Các từ còn lại được đọc thủ công theo nghĩa/câu ví dụ; chưa có đối chiếu
nguồn riêng cho từng trường Hán Việt. 谢谢 có hai chữ 谢 nên trường TẠ gốc
được ghi đầy đủ TẠ TẠ, không suy hai chữ thành một âm tiết pinyin.

## Bài giảng ngữ pháp — nguồn đối chiếu đợt đầu

[Open University, Getting started with Chinese 2, mục 4](https://www.open.edu/openlearn/mod/oucontent/view.php?id=109075&section=_unit3.5)
được mở và đọc phần phân biệt 都不/不都: phủ định toàn bộ khác phủ định một
phần. Bài word-order dùng cặp ví dụ tự soạn để làm rõ phạm vi; không sao
chép bài kiểm của khóa học.

[Wen-Hua Teng, Yufa!, bản xem trước của nhà xuất bản](https://api.pageplace.de/preview/DT0400.9781317230441_A28764015/preview-9781317230441_A28764015.pdf)
đã mở PDF 41 trang; đọc phần vị trí cụm thời gian/nơi và mục 2.7 ở trang
PDF 31 về lựa chọn. Tác giả phân biệt 还是 trong câu lựa chọn với 或者 trong
câu có/không dùng 吗 hoặc dạng chính-phản. Điều này bác quy tắc cũ cấm
或者 trong mọi câu có dấu hỏi. Không coi bản preview là toàn bộ sách đã đọc.

[汉典: 了](https://zdic.net/hans/%E4%BA%86),
[得](https://zdic.net/hans/%E5%BE%97),
[地](https://zdic.net/hans/%E5%9C%B0) đã mở, đọc phần định nghĩa/cách đọc:
了 le/liǎo, 得 de/dé/děi, 地 de/dì. Đối chiếu chức năng của chữ theo cấu
trúc, không suy cách đọc chỉ từ một chữ đứng kế bên.

[Klein, Li và Hendriks, Aspect and assertion in Mandarin Chinese](https://www.mpi.nl/world/materials/publications/Klein/140_2000_Aspect_and_assertion_in_Mandarin_Chinese.pdf)
mở được PDF ở lần đầu và đọc abstract; các lần tìm sâu sau đó lỗi truy
cập. Chỉ dùng abstract để xác nhận đây là các dấu thể có phân tích chuyên
môn khác nhau, không lấy nó làm bằng chứng đã kiểm toàn bộ ví dụ 了/过/在.
Các cặp câu và lời giải trong bài được tác giả nội dung rà riêng; đây
không phải bản dịch hay tóm tắt toàn bộ công trình này.

Trang readings/resource MIT, PDF UBC và một PDF Sinolingua không truy cập
được đầy đủ bằng công cụ trong lượt này (UBC yêu cầu browser verification).
PDF curriculum UN cũng lỗi mở. Không thêm các URL chưa xác minh đó vào
resources của người học hoặc ghi chúng là đã đọc/đạt HTTP 200.

## Bảy bài library cuối

Đã đọc trang [CTCFL Oxford: 把](https://www.ctcfl.ox.ac.uk/materials_grammar-exercises_ba/)
về việc chuẩn bị bổ ngữ, đối tượng và phạm vi phủ định ở bổ ngữ 得. Bài
không lấy ngoại lệ không rõ ngữ cảnh để dạy người mới đặt 没 sau tân ngữ;
chỉ đối chiếu phủ định toàn hành động với 不 trong bổ ngữ đánh giá.

[CTCFL Oxford: so sánh](https://www.ctcfl.ox.ac.uk/materials_grammar-exercises_comparatives/)
phân biệt 不比 và 没有; không dùng một cách dịch không bằng cho cả hai.
[Tài liệu ngữ pháp CTCFL 2011](https://www.ctcfl.ox.ac.uk/media/pages/pdf/lang-work_grammar-database_grammar-database-for-hard-copy.pdf)
mở được PDF; kết quả tìm kiếm của chính tài liệu ghi nhận cả 二点 và 两点.
Bài giữ 两点 là mẫu ưu tiên, không chấm mọi 二点 là không thể có cách dùng.
[Bài dạy của BLCU](https://manage.eblcu.cn/specls/cls/401053/course/3/1/sid002.htm)
được mở để đối chiếu trật tự, chênh lệch và việc không gom mọi mẫu so sánh
vào một quy tắc nhập môn. Không dùng các nguồn này làm bảng tần suất.

[Trích chương giáo trình của Tsinghua University Press](https://www.tup.tsinghua.edu.cn/upload/books/yz/110986-01.pdf)
đã mở, đọc bảng 21 thanh mẫu phụ âm, cách tạo âm và phần zero initial/y/w;
nguồn phân biệt tắc, tắc-xát, xát và bật hơi. Không diễn đạt mọi âm bằng
một hướng dẫn ép kín lưỡi hoặc một phụ âm tiếng Việt tương ứng tuyệt đối.
[Trang giảng dạy QUT](https://jw.qut.edu.cn/info/1087/1705.htm) cũng mở được;
không coi hình thức đặt tên nhóm âm của từng sách là một bảng duy nhất.

[汉典: 我](https://zdic.net/hans/%E6%88%91) ghi bảy nét, thứ tự 3121534.
[Hanzi Writer Data](https://github.com/chanind/hanzi-writer-data) công bố
nguồn dữ liệu và giấy phép Arphic; đã tải bảy chữ cùng license từ commit
cố định, giữ hash và render chuỗi hình tham chiếu. Không dùng ảnh chữ gõ
để khẳng định đã kiểm đường bút của người học.

Đọc các trang [HSK cấp 1](https://www.chinesetest.cn/HSK/1),
[HSK cấp 2](https://www.chinesetest.cn/HSK/2) và
[trang HSK](https://www.chinesetest.cn/hsk?lang=cn) trong lượt ngày
03/12/2026. Snapshot cho cấp 2 có Nghe/Đọc/Viết, 300 điểm tối đa và 180
điểm đạt, khác bảng cũ trong bài. Không suy snapshot đó là giấy báo thi
cho mọi trung tâm/phiên bản. GET ba URL đạt HTTP 200, kết quả/hash nằm ở
`practice/runtime-evidence/hsk-source-http.json`; việc đọc bảng là thủ công.
Route thông báo hiện không trả nội dung bài đọc được, nên không suy một
ngày triển khai. Chưa chọn khung cho track hoặc xác nhận lại tag HSK cũ.

## Review đủ 12 learn

Đã mở [CTCFL Oxford, grammar list](https://www.ctcfl.ox.ac.uk/materials_sample_lessons_1_grammarlist/):
phần stative verbs đối chiếu lời tả, câu đáp và trường hợp lược 很. Không
đọc phần giới thiệu mẫu nhập môn thành luật cấm mọi vị ngữ tính từ khác.
[汉典: 是](https://zdic.net/hans/%E6%98%AF) nêu chức năng nhấn xác nhận với
nghĩa thực sự/quả là; ví dụ thời tiết + 是 + tính từ. Nguồn này hỗ trợ
việc không dùng mọi 是 + tính từ làm distractor sai tuyệt đối.

[Báo cáo đào tạo giáo viên của UNIGE](https://ic.unige.ch/?p=2199) đã đọc
mục 2.2 về 能/可以: có ngữ cảnh giao nhau và ngữ cảnh khác nhau. Không coi
khả năng, kỹ năng, điều kiện và xin phép là bốn hộp loại trừ nhau theo
từng chữ. PDF tra cứu ở CUHK tìm thấy đoạn liên quan qua search nhưng
không mở được toàn văn trong lượt này; không ghi nó là nguồn đã đọc đủ.

[Bài giảng OCW NYCU về phủ định](https://video.ocw.nycu.edu.tw/pub/smi002/smi002/20120501.pdf)
đã mở và đọc đầu transcript: có 我要去跳舞/我不要去跳舞 và đối chiếu 他昨天
不来 với ý định, 他昨天没来 với sự kiện. Điều này hỗ trợ bỏ cách chấm dựa
riêng vào mốc quá khứ và việc dịch mọi 不要 thành một lệnh đừng.

[汉典: 要](https://zdic.net/hans/%E8%A6%81) có nhiều chức năng;
[哪儿](https://zdic.net/hans/%E5%93%AA%E5%84%BF) xác nhận nghĩa hỏi nơi.
Không coi entry 哪儿 là bằng chứng đã kiểm mọi vị trí của nó trong câu.
Các phương án hội thoại cần ngữ cảnh được rà thủ công và loại khỏi câu
chọn đáp án sai tuyệt đối, thay vì khẳng định mọi biến thể đều là mẫu
trung tính nên dùng. Nguồn phát âm, thứ tự nét, 了/过/在 và so sánh đã ghi
ở các phần review library trên đây được dùng lại, không tìm một nguồn
mới chỉ để lặp cùng kết luận.
