# Các câu tiếng Đức cần duyệt trước khi đổi stem

Đã được người dùng duyệt ngày 2026-12-03 và **đã áp dụng đúng hai đề thay**,
chưa seed. Phần dưới ghi vấn đề và quyết định so với nguồn trước sửa, không
mô tả va chạm còn tồn tại trong YAML hiện hành. Vấn đề được đọc từ YAML và so
công thức ID của seeder: track + domain + stem. Không có dữ liệu D1 được
đọc để khẳng định lịch sử làm bài thực tế của người học.

## Va chạm ID gốc

Trong `questions/grammar.yaml`, Q9, Q10, Q11 (đếm từ 1) đều có stem
`Welcher Satz ist richtig?`, tạo cùng ID `s_e4ea3846347c1283`.
Nội dung options khác nhau: câu chính với Morgen, weil + wollen và anrufen.
Do đó 125 dòng câu hỏi chỉ có 123 ID phân biệt; giữ nguyên hiện trạng sẽ
không thể coi cả 125 dòng là 125 câu độc lập khi seed.

Giữ Q11 (anrufen), stem và ID gốc. Hai câu trước đã được tách như sau:

| Câu | Đề thay | Nội dung/ID | Lý do |
|---|---|---|---|
| Q9, difficulty 1 | `Wie lautet der Aussagesatz mit „Morgen“ am Satzanfang?` | Giữ bốn options, đáp án và explanation; chỉ làm stem cụ thể. | Câu cũ không sai về kiến thức; stem quá chung gây va chạm ID. |
| Q10, difficulty 2 | `Welche Aufforderung ist an eine einzelne Person mit „du“ gerichtet?` | Chọn `Öffne bitte das Fenster.` thay vì `Öffnet…`, `Öffnen Sie…`, `Öffnen wir…`; explanation phân biệt du/ihr/Sie/wir. | Bài cũ còn trùng ý với Q37 về weil + wollen. Thay nhiệm vụ để không chỉ đổi nhãn cho câu lặp. |

Câu Q10 không đánh dấu ba cách còn lại sai ngữ pháp: chúng không đúng người
nhận yêu cầu. Kiến thức chuẩn bị nằm trong mục “Mệnh lệnh” của bài
`sentence-frames-and-requests`; lesson B1 `verb-position` liên kết bài này
và yêu cầu thực hành du/Sie cùng phân biệt ihr trước khi người học đến các
bài kiểm B2. Đây là ghi nhận nội dung đã có trong path hiện hành.

Old→new chính xác và toàn bộ nội dung trước/đề xuất nằm trong
`practice/runtime-evidence/pending-question-replacements.json`. Đây là
**một ID cũ dùng chung → giữ một câu + tạo hai ID riêng**, không phải hai
ID cũ phân biệt bị xóa. Báo cáo hậu kiểm phải kiểm cả 125 dòng và 125 ID,
không chỉ so tập ID để che mất va chạm ban đầu.

| Dòng | ID cũ dùng chung | ID mới đề xuất |
|---|---|---|
| Q9 | s_e4ea3846347c1283 | s_018066fb6ca8f61e |
| Q10 | s_e4ea3846347c1283 | s_9313d13699df1320 |
| Q11 giữ nguyên | s_e4ea3846347c1283 | s_e4ea3846347c1283 |

## Hậu kiểm ngay sau hai sửa stem đã duyệt — mốc lịch sử

`check_question_migrations.py` đọc snapshot ban đầu và ngân hàng hiện hành,
so từng câu rồi tính lại ID theo công thức seed. Kết quả:

- Vẫn 125 dòng; số ID phân biệt tăng 123 → 125.
- Đúng hai dòng Q9/Q10 thay như đã duyệt; 123 dòng còn lại nguyên nội dung.
- Giữ đủ 123 ID gốc, không xóa ID; thêm đúng hai ID đã ghi trong bảng.
- ID dùng chung trước đây chỉ còn thuộc Q11; Q37 giữ nguyên.
- Type và difficulty không đổi; không có thay ID ngoài phạm vi duyệt.
- Không còn stem/ID trùng chính xác. Chưa kết luận mọi câu đều hết trùng ý.

Đề xuất ban đầu được giữ nguyên ở `pending-question-replacements.json` như
snapshot lịch sử; trạng thái đang áp dụng nằm ở
`practice/runtime-evidence/approved-question-migrations.json`. Kết quả script
ở `question-migration-check.json`. Không chạy migration D1 hoặc seed.

## Review toàn ngân hàng tiếp theo

Đã đọc đủ125 câu và sửa40 câu ở options/explanation/rubric,giữ mọi stem/ID
hiện tại. Hiện còn84 dòng nguyên toàn nội dung so snapshot ban đầu;123
stem không đổi ngoài hai ngoại lệ đã duyệt. Q11 giữ stem/ID,phương án và
lời giải có sửa được ghi riêng;không khẳng định toàn Q11 còn nguyên nội dung.
Xem bank-review.md và bank-stable-field-diff.md.

Có10 stem mới đề xuất,chưa áp dụng,bảng old→new và đề cụ thể nằm trong
question-bank-stem-proposals.md. Không suy quyết định duyệt Q9/Q10 cũ
thành cho phép các ID mới này. Không seed/deploy.
