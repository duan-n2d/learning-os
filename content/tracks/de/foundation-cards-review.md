# Review thẻ nền tảng: chào hỏi và gia đình

Đã đọc lại đủ 34 thẻ de-greetings và 31 thẻ de-family, rà nghĩa, giống/số
nhiều, cách dùng, IPA và ví dụ dịch Việt. Mỗi thẻ có bản trước/sau và ghi
chú riêng trong practice/runtime-evidence/foundation-card-review.json.
Đây là review thủ công kèm đối chiếu từ điển ở điểm cần kiểm, không phải
kiểm âm học độc lập mọi âm của cả 65 thẻ hoặc mọi biến thể vùng miền.

## Bốn thẻ sửa

| Deck / front | Trước → sau | Phân loại và lý do |
|---|---|---|
| de-greetings / Hallo | reading `/ˈhaloː/` → `/ˈhalo/` | Chuẩn hóa theo một biến thể Duden ghi: trọng âm đầu với o ngắn. Nguồn còn ghi biến thể trọng âm cuối với o dài; không cấm mọi cách kéo dài biểu cảm. Không đổi nghĩa hoặc ví dụ. |
| de-greetings / Ich komme aus Vietnam. | reading `/ɪç ˈkɔmə aʊs ˈvi̯ɛtnam/` → `/ɪç ˈkɔmə aʊs vi̯ɛtˈnam/` | Sửa trọng âm của tên Vietnam trong cách phát âm tiếng Đức được đối chiếu. Nguồn ghi âm cuối ngắn và dài; chọn bản ngắn, không trộn trọng âm đầu từ với hai biến thể cuối từ ấy. |
| de-family / die Geschwister | back “anh chị em · chỉ có số nhiều” → “anh chị em · nghĩa này dùng số nhiều” | Nghĩa gốc vẫn đúng. Làm rõ phạm vi vì danh từ có nghĩa khác dùng số ít trong chuyên môn/Thụy Sĩ; không cần đưa ngoại lệ đó thành thẻ mới cho người mới học. |
| de-family / ledig | back “độc thân” → “chưa kết hôn (tình trạng hôn nhân; phân biệt geschieden: đã ly hôn)”; example đổi sang “Ich bin ledig und habe ein Kind.”, dịch “Tôi chưa kết hôn và có một con.” | Làm rõ sắc nghĩa tình trạng hôn nhân; “độc thân” trong tiếng Việt có thể bị hiểu là không có người yêu hoặc đang sống một mình. Ví dụ mới tránh gắn ledig với điều kiện không có con. Không nói mọi người chưa kết hôn đều có cùng hoàn cảnh. |

Giữ nguyên front, deck và thứ tự; năm field thay đổi trên bốn thẻ. Các
thẻ còn lại có quyết định giữ cùng lý do ở từng dòng JSON. Đặc biệt:

- Nachbar/Nachbarin giữ a đầu ngắn sau đối chiếu markup trọng âm/độ dài của Duden; không suy từ cách đọc từ nach đứng riêng.
- Eltern giữ số nhiều theo mục từ đang học, không tự tạo số ít bằng cách xóa n.
- Mädchen giữ giống trung, số nhiều không đổi và IPA đã đối chiếu; giới tính người được nói tới không tự quyết định giống ngữ pháp.
- Cousin giữ nguyên âm mũi theo biến thể nguồn; không ép mọi cách đọc thành âm n tiếng Việt.
- Freundin giữ cả hai khả năng bạn nữ/bạn gái vì ví dụ chưa xác định quan hệ; không bịa thêm bối cảnh để ép một nghĩa.

## Nguồn và phạm vi

Các sửa IPA đối chiếu [hallo](https://www.duden.de/rechtschreibung/hallo)
và [Vietnam](https://www.duden.de/rechtschreibung/Vietnam). Phạm vi nghĩa
đối chiếu [Geschwister](https://www.duden.de/rechtschreibung/Geschwister)
và [ledig](https://www.duden.de/rechtschreibung/ledig). Ghi chú cho thẻ giữ
dùng các mục [Familie](https://www.duden.de/rechtschreibung/Familie),
[Eltern](https://www.duden.de/rechtschreibung/Eltern),
[Mädchen](https://www.duden.de/rechtschreibung/Maedchen),
[Cousin](https://www.duden.de/rechtschreibung/Cousin),
[Nachbar](https://www.duden.de/rechtschreibung/Nachbar),
[Nachbarin](https://www.duden.de/rechtschreibung/Nachbarin).

Mười trang trả HTTP 200; lưu SHA cùng IPA/markup trọng âm ngắn gọn trong
foundation-card-source-check.json, không lưu toàn bài từ điển. Audio công
khai của hallo/Vietnam chạy tới ended trong Chrome; lưu trạng thái, URL và
SHA ở foundation-card-audio-check.json, không sao chép audio vào kho. Đây
là bằng chứng nguồn phát được, không phải bài chấm phát âm người học.

## ID và giao diện

Đã đọc scripts/seed.mjs: ID thẻ là SHA1 của deck.id + dấu phân cách NUL +
front.trim(), lấy 16 hex đầu, thêm s_. Nghĩa/reading/example không tham
gia hàm này. Script so toàn bộ 681 thẻ với snapshot gốc: giữ **681/681 ID**,
không thêm, xóa hoặc thay ID; 616 thẻ ngoài đợt này nguyên nội dung. Không
cần di chuyển lịch sử học cho bốn sửa trên, cũng chưa đọc/ghi lịch sử D1.

Giao diện Review thật đã lật đủ 65 thẻ ở desktop/mobile/dark: 195 lượt
hiển thị, 390 mặt trước/sau được kiểm. Reading, nghĩa và ví dụ khớp nguồn;
không lỗi JavaScript hoặc tràn ngang. 195 thao tác đánh giá được hoàn tất
trong fixture browser, không tới D1. Có 12 ảnh cho bốn thẻ sửa; đã xem ảnh
mobile Hallo và ledig. Xem foundation-card-render-check.json và
foundation-cards-check.json. Không dùng phần rating fixture để khẳng định
thuật toán ôn hoặc lịch sử lưu thật đã được kiểm.

`npm run validate` và `npm run content:check` trả 0 sau các sửa thẻ, có log
ở foundation-cards-npm-checks.json. Ngân hàng câu hỏi vẫn chỉ có hai thay
đổi Q9/Q10 đã duyệt; script so 123 dòng còn lại nguyên trạng.

## Đọc đầu ngân hàng ngữ pháp — chưa nghiệm thu

Đã đọc đủ 46 dòng grammar và ghi từng mục tiêu/điểm cần kiểm trong
grammar-initial-review.json; có 18 follow-up, gồm cả lời giải cần giới hạn
phạm vi, ngữ cảnh thiếu và difficulty. Chưa sửa ngân hàng trong đợt này.
Không coi 28 dòng chưa thấy lỗi lớn là đã qua toàn bộ kiểm trùng/rubric.

Các vấn đề nổi bật:

- Q25 có cả sind gefahren và waren gefahren đúng theo hai thì; chưa có yêu cầu Perfekt trong stem. [IDS về Plusquamperfekt](https://grammis.ids-mannheim.de/fragen/6706) xác nhận cách tạo dạng sau.
- Q5 không nên dạy sind luôn cần gewesen; Präsens có thể kể chuyện quá khứ theo ngữ cảnh. [IDS về Präsens](https://grammis.ids-mannheim.de/progr@mm/5267).
- Q22/24/45 cần làm rõ đích đến so với nơi hành động diễn ra; không suy cứ chuyển động là Akkusativ hoặc Dativ luôn đứng yên. [IDS về giới từ hai chiều](https://grammis.ids-mannheim.de/progr@mm/6858). Không kết luận mọi phương án vị trí đều tự nhiên như nhau chỉ từ quy tắc tổng quát.
- Q6/Q36 cùng yêu cầu chọn ob cho câu hỏi có/không, có nguy cơ trùng mục tiêu; cần đối chiếu toàn ngân hàng trước khi đề xuất thay stem.
- Q46 cần rà cách dùng ja trong ngữ cảnh trước khi coi sai tuyệt đối; doch là cách phản bác rõ. [Duden về câu hỏi quyết định](https://www.duden.de/sprachwissen/sprachratgeber/Ja-Nein-Doch-Antworten-auf-Entscheidungsfragen).

Còn 79 dòng ở ba domain khác chưa đọc trong lượt review ngân hàng này.
Nếu cách sửa cuối cần đổi stem/ID, sẽ có đề xuất cụ thể riêng theo yêu cầu
giữ ID; chưa áp dụng thêm ngoại lệ. Còn 616 thẻ, độ phủ path/month và hệ
mốc bậc; toàn track vẫn chưa hoàn tất, không seed/deploy.
