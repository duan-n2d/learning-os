# Review thẻ ăn uống, mua sắm và du lịch

Đã đọc từng thẻ trong de-food (42), de-shopping-clothes (32), de-travel-hotel (30): 104 thẻ. Sửa 9 thẻ/10 field; không đổi front, reading, tags, deck hoặc thứ tự. Mỗi thẻ đều có ghi chú giữ/sửa riêng, bản trước/sau và ID ở [daily-card-review.json](practice/runtime-evidence/daily-card-review.json).

| Thẻ | Field | Trước → sau | Lý do và loại sửa |
|---|---|---|---|
| das Wasser | back | back: nước · Pl.: die Wasser → nước · thường dùng như danh từ chất; Pl. chỉ các loại nước: die Wässer, cũng có die Wasser | Bổ sung dạng số nhiều thường gặp hơn; Wasser cũ vẫn được nguồn chấp nhận, không phải sửa một dạng sai. |
| die Schokolade | example | example: Die Schokolade ist von meiner Oma. (Sô cô la này là của bà tôi.) → Meine Oma hat mir Schokolade geschenkt. (Bà tôi đã tặng tôi sô cô la.) | Làm rõ quan hệ tặng/nhận; câu cũ với von không sai, bản dịch “của bà” dễ lệch sang sở hữu. |
| das Salz | back | back: muối · không có số nhiều → muối ăn · nghĩa này không dùng số nhiều; muối trong hóa học: Pl. die Salze | Khẳng định không số nhiều chỉ đúng ở nghĩa muối ăn; nghĩa hóa học có Salze. |
| der Euro | example | example: Das macht zwölf Euro fünfzig. (Tổng cộng mười hai euro năm mươi.) → Das macht zwölf Euro fünfzig. (Tổng cộng mười hai euro năm mươi cent: 12,50 €.) | Làm rõ đơn vị cent trong cách đọc giá; câu Đức không đổi. |
| der Pullover | back, example | back: áo len · Pl.: die Pullover → áo chui đầu, thường bằng vải dệt kim (áo len) · Pl.: die Pullover<br>example: Nimm einen Pullover mit, es wird kalt. (Mang theo áo len đi, trời sẽ lạnh.) → Nimm einen Pullover mit, es wird kalt. (Mang theo một chiếc áo chui đầu ấm đi, trời sẽ lạnh.) | Làm rõ kiểu áo chui đầu, không đồng nhất mọi chất liệu với len tự nhiên. |
| der Rock | back | back: váy ngắn (chân váy) · Pl.: die Röcke → chân váy (có thể dài hoặc ngắn) · Pl.: die Röcke | Sửa giới hạn nghĩa sai: chân váy không nhất thiết ngắn. |
| die Ferien | back | back: kỳ nghỉ (trường học) · chỉ có số nhiều → kỳ nghỉ (thường là nghỉ học; cũng dùng cho kỳ nghỉ nói chung) · chỉ có số nhiều | Mở rộng phạm vi nghĩa; nghỉ học là cách dùng thường gặp, không phải nghĩa duy nhất. |
| das Visum | example | example: Für Deutschland brauche ich ein Visum. (Đi Đức tôi cần visa.) → Mein Visum ist noch gültig. (Thị thực của tôi vẫn còn hiệu lực.) | Đổi tình huống minh họa sang hiệu lực thị thực của một nhân vật. Câu cũ có thể đúng với nhân vật cụ thể; không đủ dữ kiện để kết luận yêu cầu nhập cảnh. |
| das WLAN | back | back: wifi · không có số nhiều → mạng không dây (Wi-Fi) · Pl.: die WLANs | Sửa lỗi sự thật về số nhiều: WLANs. Giữ IPA hiện có, vì nguyên âm dài được nguồn chấp nhận. |

## Đối chiếu và quyết định giữ

[Wasser](https://www.duden.de/rechtschreibung/Wasser), [Salz](https://www.duden.de/rechtschreibung/Salz) và [WLAN](https://www.duden.de/rechtschreibung/WLAN) được đối chiếu riêng về phạm vi số nhiều. Không thêm số nhiều giả cho mọi danh từ chất hoặc bỏ dạng Wasser hợp lệ. [Rock](https://www.duden.de/rechtschreibung/Rock_Kleidungsstueck), [Pullover](https://www.duden.de/rechtschreibung/Pullover) và [Ferien](https://www.duden.de/rechtschreibung/Ferien) là căn cứ cho các giới hạn nghĩa.

Giữ trọng âm đầu của Kaffee; nguồn còn ghi dạng trọng âm cuối. Giữ nguyên âm dài trong WLAN và trọng âm nacht của Übernachtung. Butter giữ không số nhiều ở nghĩa thực phẩm. Visum giữ số nhiều Visa hợp lệ, không bắt bổ sung mọi biến thể chỉ vì nguồn còn ghi Visen. Bản sửa ví dụ visa không xác minh hoặc đưa ra tư vấn nhập cảnh.

## Kiểm chứng hiện hành

- 10 trang Duden GET 200; URL, IPA/trọng âm và hash tại daily-card-source-check.json. Audio WLAN/Kaffee đã chạy đến hết trong Chrome; không phải chấm âm học hay phát âm người học.
- Review React thật: đủ 104 thẻ ở desktop/mobile/dark, 312 lượt/624 mặt. Nghĩa/IPA/ví dụ khớp nguồn, không tràn ngang hoặc lỗi JavaScript. Lưu 27 ảnh của 9 thẻ sửa; đã xem trực tiếp ảnh mobile Wasser/WLAN. API và rating bị chặn bằng fixture, không ghi D1.
- Script dựng lại cả 681 thẻ từ snapshot và ba ledger: giữ 681 ID, thêm/xóa/đổi 0. Ngân hàng vẫn chỉ có hai ngoại lệ stem Q9/Q10 đã duyệt; 10 đề xuất bổ sung chưa áp dụng.
- npm run validate và npm run content:check đều exit 0. Bằng chứng ở [daily-cards-check.json](practice/runtime-evidence/daily-cards-check.json) và daily-cards-npm-checks.json. Không seed/deploy.

## Phạm vi còn lại

Cộng ba lô: 278/681 thẻ đã review, còn 403; sửa 23 thẻ/29 field, 834 lượt render/1668 mặt. Chưa kết luận toàn bộ thẻ hoặc ngân hàng hết trùng ý. Các thẻ Glas/Tasse và Kleid/Rock giữ mục tiêu khác nhau; Ticket/Fahrkarte, Karte/Speisekarte cần giữ ngữ cảnh nghĩa khi ghép vào mốc bậc, không thêm front đồng nghĩa mới để tăng số lượng.

Độ phủ cần bổ sung sau khi rà các deck còn lại: bài xử lý yêu cầu món ăn/dị ứng, hỏi giá–đổi cỡ–thanh toán và hội thoại đặt phòng có dữ kiện cụ thể. Thẻ từ vựng không tự chứng minh kỹ năng xử lý hội thoại hoặc nghe/nói. Mốc bậc, difficulty mục tiêu, lesson chuẩn bị và month vẫn đang làm; không nghiệm thu track ở lô này.
