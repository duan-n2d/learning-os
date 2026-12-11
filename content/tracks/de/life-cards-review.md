# Review thẻ thời tiết, sức khỏe, sở thích và công việc

Đã đọc từng thẻ: de-weather-seasons 29, de-health-body 31, de-hobbies 27, de-work-school 34; tổng 121. Áp dụng 9 sửa/10 field back hoặc example, không đổi front/reading/tags. Có một lỗi front chưa áp dụng: **das Grad**. Vì vậy “đã review” không đồng nghĩa lô này đã nghiệm thu. Bản trước/sau và ghi chú riêng cho 121 thẻ: [life-card-review.json](practice/runtime-evidence/life-card-review.json).

| Thẻ | Field | Trước → sau | Lý do |
|---|---|---|---|
| der Finger | example | example: Ich habe mir in den Finger geschnitten. (Tôi bị đứt ngón tay.) → Ich habe mir in den Finger geschnitten. (Tôi bị cắt vào ngón tay.) | Làm rõ bản dịch: cắt vào ngón tay không đồng nghĩa ngón tay đứt rời. |
| die Krankheit | example | example: Eine Grippe ist eine Krankheit. (Cảm cúm là một căn bệnh.) → Eine Grippe ist eine Krankheit. (Cúm là một căn bệnh.) | Dùng “cúm” cho Grippe, phân biệt từ đang học Erkältung (cảm lạnh). |
| das Fieber | back | back: sốt · không có số nhiều → sốt · thường không dùng số nhiều; số nhiều hiếm: die Fieber | Sửa khẳng định tuyệt đối về số nhiều. Duden có Fieber số nhiều nhưng hiếm; ví dụ thông thường vẫn số ít. |
| der Husten | back | back: cơn ho · không có số nhiều → ho, tình trạng ho · không có số nhiều | Làm rõ nghĩa ho/tình trạng ho; “cơn ho” không làm Husten thành danh từ đếm cơn. |
| der Ausflug | back | back: chuyến đi chơi trong ngày · Pl.: die Ausflüge → chuyến đi chơi ngắn (thường trong ngày) · Pl.: die Ausflüge | Làm rõ chuyến đi chơi ngắn, thường trong ngày; bỏ giới hạn cứng trong ngày. |
| schwimmen | back | back: bơi · er schwimmt · ist/hat geschwommen → bơi · er schwimmt · ist/hat geschwommen; có đích chuyển chỗ: ist geschwommen | Giữ cả hai trợ động từ hợp lệ và thêm điều kiện chỉ đích chuyển chỗ dùng sein. Không biến mọi hoạt động bơi thành cùng một mẫu. |
| gern | back | back: thích, vui lòng (đặt sau động từ) → thích/sẵn lòng làm gì (trạng từ; vị trí tùy cấu trúc câu) | Sửa quy tắc vị trí quá cứng; gern là trạng từ và không bắt buộc luôn sau động từ. Ví dụ hiện có vẫn hợp lệ. |
| der Lebenslauf | back, example | back: sơ yếu lý lịch · Pl.: die Lebensläufe → CV, bản tóm tắt học vấn và kinh nghiệm (khi xin việc) · Pl.: die Lebensläufe<br>example: Schicken Sie uns bitte Ihren Lebenslauf. (Xin gửi cho chúng tôi lý lịch của ông/bà.) → Schicken Sie uns bitte Ihren Lebenslauf. (Xin gửi cho chúng tôi CV của ông/bà.) | Làm rõ tương đương CV trong xin việc, không áp yêu cầu biểu mẫu sơ yếu của Việt Nam; không phải sửa lỗi ngữ pháp câu Đức. |
| die Schule | example | example: Die Schule beginnt um acht Uhr. (Trường học bắt đầu lúc tám giờ.) → Die Schule beginnt um acht Uhr. (Buổi học bắt đầu lúc tám giờ.) | Làm rõ nghĩa buổi học bắt đầu; câu Đức giữ nguyên. |

## Lỗi front chờ duyệt

[Duden: Grad](https://www.duden.de/rechtschreibung/Grad) ghi giống đực, số nhiều Grade, nhưng dùng Grad sau số đo. Đề xuất sửa das Grad → der Grad và làm rõ back. ID s_36f5545d069eb6fe → s_bf4955d88196699a. Đề xuất B vì giữ thẻ sai rồi thêm thẻ mới sẽ tiếp tục dạy sai và tạo hai thẻ cùng mục tiêu. Bảng duyệt tại [card-review-decisions.md](card-review-decisions.md); chưa áp dụng, chưa seed.

## Đối chiếu và giới hạn

[Fieber](https://www.duden.de/rechtschreibung/Fieber) và [Husten](https://www.duden.de/rechtschreibung/Husten) được xét ở phạm vi nghĩa của thẻ. Các câu khám bệnh, thuốc và viên thuốc là ví dụ ngôn ngữ của nhân vật giả; không kiểm chứng phác đồ, liều dùng hay chẩn đoán người học.

[gern](https://www.duden.de/rechtschreibung/gern) là trạng từ. Ví dụ đối chiếu vị trí có thể tự tạo từ kiến thức đã học: Ich lese gern. / Ich sage, dass ich gern lese. (Tôi thích đọc. / Tôi nói rằng tôi thích đọc.) Câu sau cần học Nebensatz trước khi đưa vào mốc làm bài, không dùng làm đầu vào cho bậc chưa học.

[IDS: schwimmen](https://grammis.ids-mannheim.de/fragen/86) và [Duden: schwimmen](https://www.duden.de/rechtschreibung/schwimmen) giải thích khác biệt sein/haben theo cách dùng. Không chấm mọi hat geschwommen là sai. Những ghi chú trợ động từ trên thẻ cần gắn bài chuẩn bị Perfekt trong path; lô này chưa hoàn tất việc chia bậc.

Giữ IPA hiện có cho Fitnessstudio vì chưa có bản IPA đầy đủ từ trang nguồn để loại trừ biến thể. Việc mở được trang từ điển không chứng minh độc lập từng âm của 121 thẻ.

## Kiểm chứng

- 11 trang nguồn trả 200: 10 Duden và một IDS. Python gặp lỗi kho chứng chỉ cục bộ với IDS; đã mở lại bằng Chrome, dùng xác minh chứng chỉ mặc định, không tắt TLS. Giữ lỗi ban đầu tại life-card-source-initial-check.json; kết quả hiện hành tại life-card-source-check.json.
- Audio Grad/Fieber chạy đến hết; không chấm phát âm người học hoặc giới tính ngữ pháp từ audio.
- React Review thật: 121 thẻ × desktop/mobile/dark = 363 lượt, 726 mặt; text khớp nguồn, không tràn ngang hoặc lỗi JavaScript. Lưu 27 ảnh của 9 thẻ sửa; đã xem trực tiếp ảnh mobile gern/Lebenslauf. API và rating dùng fixture, không ghi D1.
- Script dựng lại toàn bộ thẻ từ snapshot + bốn ledger: giữ 681 ID, đổi/thêm/xóa 0. Đề xuất Grad vẫn đúng trạng thái pending và khớp SHA nguồn hiện tại.
- npm run validate và npm run content:check đều exit 0. Bằng chứng: [life-cards-check.json](practice/runtime-evidence/life-cards-check.json), life-cards-npm-checks.json. Đạt kiểm kỹ thuật không xóa lỗi front đang chờ duyệt. Không seed/deploy.

## Tiến độ còn lại

399/681 thẻ đã review, còn 282; tổng 32 thẻ/39 field đã sửa, giữ ID. Một lỗi front chưa sửa; 10 stem ngân hàng cũng chưa áp dụng. Tổng kiểm thẻ qua bốn lô: 1197 lượt/2394 mặt. Chưa kết luận toàn track hết trùng ý hoặc đủ độ phủ bậc.

Cần hoàn tất các deck ngữ pháp/động từ/tính từ còn lại, rồi ánh xạ điều kiện vào cho từng lesson, checkpoint, difficulty mục tiêu và month. Các cặp danh từ/cụm câu như Regen/es regnet, Sonne/die Sonne scheint giữ mục tiêu khác nhau; mốc cần kiểm cả từ và cấu trúc, không thêm thẻ trùng chỉ để tăng số lượng.
