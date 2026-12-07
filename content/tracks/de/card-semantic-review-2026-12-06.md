# Rà trùng ngữ nghĩa thẻ Đức — 2026-12-06

## Phạm vi và giới hạn

Rà 681 thẻ theo nghĩa tiếng Việt, câu ví dụ tiếng Đức và các cụm từ ví dụ lặp giữa deck. Đây là lượt rà ứng viên có độ giống cao; chưa phải phán quyết thủ công cho toàn bộ 231.540 cặp thẻ. Máy chỉ dùng để tìm ứng viên, không tự kết luận trùng nghĩa.

## Cặp đã sửa

| Thẻ | Vấn đề | Nội dung sau sửa | ID |
|---|---|---|---|
| `sieben` | Trùng nguyên câu `Ich stehe um sieben Uhr auf.` với thẻ `aufstehen`. | `Wir treffen uns um sieben Uhr am Bahnhof.` | Giữ nguyên |
| `der Bus` | Câu ví dụ lặp cụm 5 từ với thẻ `mit (+ Dativ)`, khiến hai mục kiểm tra cùng một ví dụ. | `Der Bus fährt alle zehn Minuten.` | Giữ nguyên |
| `der Zug` | Cùng một mẫu câu với thẻ `die Verspätung`, chỉ khác số phút. | `Der Zug nach München fährt von Gleis drei.` | Giữ nguyên |
| `Ich möchte einen Termin vereinbaren.` | Chồng lấn với yêu cầu lịch hẹn ở thẻ `Ich möchte einen Termin.`; ví dụ trước đó gần như lặp lại nguyên câu. | Giải thích `vereinbaren` là hai bên thống nhất thời điểm; ví dụ `Können wir einen Termin für Dienstag vereinbaren?` | Giữ nguyên |
| `liegen` | Câu ví dụ lặp khung “quyển sách nằm trên …” với thẻ `auf (+ Akk./Dat.)`. | `Im Park liegen viele bunte Blätter.` | Giữ nguyên |

## Cặp giữ lại vì dạy hai điểm khác nhau

- `denn` và `weil`: cùng diễn tả nguyên nhân, nhưng `denn` giữ động từ ở vị trí 2 còn `weil` đưa động từ chia xuống cuối mệnh đề phụ.
- `anfangen` và `beginnen`: gần nghĩa nhưng khác dạng chia và tính tách được; ví dụ của hai thẻ cũng khác.
- `Arzt/Ärztin`, `Nachbar/Nachbarin`, `Kollege/Kollegin`, `Lehrer/Lehrerin`: giữ cặp giống đực/giống cái để luyện giống danh từ và cách gọi người.
- `Tschüss/Auf Wiedersehen`: đều là lời tạm biệt nhưng một thẻ thân mật, một thẻ lịch sự.
- `Ich möchte einen Termin.` và `Ich möchte einen Termin vereinbaren.`: giờ được phân biệt bằng cách giải thích “đề nghị một cuộc hẹn” với “hai bên thống nhất thời điểm”.

## Kiểm tra

- 681/681 thẻ đối chiếu được với snapshot ban đầu; front không đổi nên ID không đổi.
- Các nhóm gloss tiếng Việt trùng hoàn toàn sau chuẩn hóa (bỏ dấu, ghi chú trong ngoặc và ghi chú biến thể) đều được phân loại; nhóm còn lại là cặp từ đồng nghĩa có khác biệt hình thái/ngữ cảnh, giống ngữ pháp hoặc mức độ trang trọng.
- Quét câu tiếng Đức sau chuẩn hóa chữ hoa/thường và khoảng trắng: không còn nhóm câu ví dụ trùng nguyên văn.
- Danh sách before/after, ID, SHA-256 từng deck và kết quả máy nằm trong [`semantic-card-review-2026-12-06.json`](practice/runtime-evidence/semantic-card-review-2026-12-06.json).
- Chưa seed/deploy.
