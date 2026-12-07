# Review thẻ số đếm, thời gian, nhà ở và thành phố

Đã đọc từng thẻ: de-numbers-time 41, de-home 32, de-city 36; tổng 109. Sửa 10 thẻ/14 field back, reading hoặc example; giữ nguyên front, deck, thứ tự và tags. Bản trước/sau cùng ghi chú cho cả 109 thẻ nằm trong [places-card-review.json](practice/runtime-evidence/places-card-review.json).

| Thẻ | Field | Trước → sau | Phân loại và lý do |
|---|---|---|---|
| eins | example | example: Ich habe eine Schwester und einen Bruder. (Tôi có một chị/em gái và một anh/em trai.) → Meine Hausnummer ist eins. (Số nhà của tôi là một.) | Đổi ví dụ minh họa; câu cũ không sai ngữ pháp. |
| zehn | example | example: Bis zehn Uhr bin ich im Büro. (Đến mười giờ tôi ở văn phòng.) → Bis zehn Uhr bin ich im Büro. (Tôi ở văn phòng cho đến mười giờ.) | Làm rõ bản dịch khoảng thời gian; câu Đức giữ nguyên. |
| tausend | reading | reading: /ˈtaʊ̯znt/ → /ˈtaʊ̯zn̩t/ | Sửa ký hiệu IPA: thêm dấu âm tiết ở n theo nguồn. |
| der Erste | back, example | back: thứ nhất / mồng một (số thứ tự: der erste, dritte, siebte, 20.: zwanzigste) → người/thứ đầu tiên (số thứ tự dùng như danh từ); trước danh từ: erste, ví dụ der erste März; dạng thường gặp: dritte, siebte, zwanzigste (20.)<br>example: Heute ist der erste März. (Hôm nay là mồng một tháng Ba.) → Er ist der Erste. (Anh ấy là người đầu tiên.) Heute ist der erste März. (Hôm nay là mồng một tháng Ba.) | Làm rõ danh từ hóa viết hoa và dạng trước tên tháng viết thường. |
| Viertel nach | back | back: (giờ) mười lăm phút → 15 phút sau mốc giờ nêu phía sau (Viertel nach acht = 8:15) | Bổ sung quan hệ với mốc giờ; nghĩa cũ thiếu chi tiết. |
| die Miete | example | example: Die Miete kostet 600 Euro im Monat. (Tiền thuê nhà 600 euro một tháng.) → Ich zahle 600 Euro Miete im Monat. (Tôi trả 600 euro tiền thuê nhà mỗi tháng.) | Đổi cách diễn đạt cho trực tiếp, không kết luận câu cũ bất khả dụng. |
| der Vermieter | back, example | back: chủ nhà (nam) · Pl.: die Vermieter → người cho thuê nhà (nam) · Pl.: die Vermieter<br>example: Ich rufe morgen den Vermieter an. (Ngày mai tôi gọi cho chủ nhà.) → Ich rufe morgen den Vermieter an. (Ngày mai tôi gọi cho người cho thuê nhà.) | Sửa nghĩa quá hẹp: bên cho thuê không nhất thiết là chủ sở hữu. |
| die Kreuzung | back, example | back: ngã tư · Pl.: die Kreuzungen → giao lộ, chỗ các đường cắt nhau · Pl.: die Kreuzungen<br>example: An der Kreuzung biegen Sie links ab. (Đến ngã tư thì ông/bà rẽ trái.) → An der Kreuzung biegen Sie links ab. (Đến giao lộ thì ông/bà rẽ trái.) | Sửa nghĩa quá hẹp: không chỉ giao lộ bốn nhánh. |
| das Gleis | back, example | back: đường ray, sân ga · Pl.: die Gleise → đường tàu có ray; số hiệu đường tàu · Pl.: die Gleise<br>example: Der Zug nach Berlin fährt auf Gleis 5. (Tàu đi Berlin chạy ở đường ray số 5.) → Der Zug nach Berlin fährt von Gleis 5 ab. (Tàu đi Berlin khởi hành từ đường tàu số 5.) | Phân biệt đường tàu và sân đón khách Bahnsteig; đổi ví dụ khởi hành. |
| die Polizei | back | back: cảnh sát · không có số nhiều → cảnh sát · nghĩa tập thể: không dùng số nhiều; các cơ quan: die Polizeien | Sửa khẳng định tuyệt đối sai về số nhiều: có Polizeien ở nghĩa cơ quan. |

## Những dạng được giữ

Dusche giữ /ˈduːʃə/: Duden ghi cả dạng dài này và /ˈdʊʃə/. Không sửa một biến thể hợp lệ chỉ vì quen biến thể khác. Balkon giữ dạng phát âm và số nhiều hiện có. Post giữ nghĩa bưu điện/doanh nghiệp bưu chính không có số nhiều; nguồn đúng là Post_Unternehmen, không phải mục đồng hình der Post (bài đăng). Viertel có biến thể phát âm/cách nói giờ theo vùng; bản sửa không áp một dạng cho mọi vùng.

## Kiểm chứng

- 13 trang nguồn Duden GET 200; URL, metadata và hash ở [places-card-source-check.json](practice/runtime-evidence/places-card-source-check.json).
- Audio nguồn tausend và Dusche chạy đến hết; không phải kiểm âm học độc lập hay chấm phát âm người học.
- Giao diện Review thật: 109 thẻ × desktop/mobile/dark = 327 lượt, 654 mặt; IPA/nghĩa/ví dụ khớp nguồn, không tràn ngang hoặc lỗi JavaScript. Lưu 30 ảnh của 10 thẻ sửa; đã xem trực tiếp thêm ảnh mobile der Erste và das Gleis. API và rating dùng fixture, không ghi D1.
- Script so toàn bộ 681 ID với snapshot: giữ 681, thêm 0, xóa 0, đổi 0. Lịch sử hai lô được dựng lại bằng card_review_state.py thay vì bỏ qua thay đổi ở deck ngoài lô đầu.
- npm run validate và npm run content:check đều exit 0; log ở places-cards-npm-checks.json. Không seed/deploy.

## Phạm vi còn lại

Cộng hai lô: 174/681 thẻ đã review, 14 thẻ/19 field đã sửa, 522 lượt render/1044 mặt. Còn 507 thẻ; chưa kết luận toàn track hết trùng ý. Mười đề xuất stem ngân hàng vẫn chưa áp dụng, không thuộc quyền duyệt hai câu Q9/Q10 trước đó.

Cần review độ phủ theo bậc: chưa có thẻ elf riêng; dạng bất quy tắc 16/17/60/70, ngày trong tuần và 12 tháng cần bài truy hồi phù hợp. Một thẻ tổng quan tháng không tương đương 12 mục đã kiểm riêng. Stockwerk cần ngữ cảnh quy ước đếm tầng trước khi đối chiếu với Việt Nam. Chưa thêm thẻ hay đổi mốc bậc trong lô này.
