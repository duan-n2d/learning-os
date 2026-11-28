# Design brief — learning-os

Brief gốc do chủ sản phẩm viết. Các ô để trống đã được điền theo bối cảnh thật của người dùng; ô nào là **giả định** thì ghi rõ.

## Brief sản phẩm
- **Sản phẩm:** một "Learning OS", tức hệ điều hành cá nhân cho việc học: nơi người học lên kế hoạch, học tập trung, ghi chú, ôn tập và nhìn lại tiến bộ.
- **Người dùng chính:** một người (chủ sản phẩm). Data engineer người Việt đi làm, tự học sau giờ làm, học song song nhiều thứ:
  tiếng Anh (mục tiêu IELTS 7+), tiếng Pháp (A1→A2, mục tiêu DELF A2), tiếng Trung (HSK 1–2, chữ giản thể), kiến thức data engineering,
  và ôn chứng chỉ Databricks Certified Data Engineer Associate.
- **Bối cảnh dùng (giả định):** laptop buổi tối 30–60 phút; điện thoại lúc di chuyển để ôn flashcard vài phút.
- **Cảm giác cốt lõi (giả định):** yên tĩnh, tập trung, "bàn học của riêng mình", không phải bảng điều khiển công việc
  (người dùng nhìn dashboard dữ liệu cả ngày ở chỗ làm).
- **Nội dung học thật để làm dữ liệu mẫu:** có sẵn trong `content/tracks/` — từ vựng học thuật IELTS (có IPA), tiếng Pháp A1 (có IPA),
  HSK 1–2 (chữ Hán + pinyin có dấu thanh + nghĩa Việt + âm Hán Việt), khái niệm data engineering (CDC, SCD, Parquet, Spark shuffle…),
  câu hỏi thi Databricks theo domain.
- **Ràng buộc kỹ thuật:** React 19 + Vite, CSS thuần với CSS custom properties (không Tailwind). Có dark mode. Chạy trên Cloudflare Workers.
  Font tự host qua npm (@fontsource) hoặc Google Fonts. Phải hiển thị đúng: tiếng Việt đủ dấu, tiếng Pháp, ký hiệu IPA (ə æ ʃ ʒ ˈ ˌ ː…),
  chữ Hán giản thể, pinyin có dấu thanh (ā á ǎ à ǖ ǘ ǚ ǜ).
- **Thứ bắt buộc giữ:** không có màu thương hiệu, font hay logo nào. Brief không chỉ định hướng thị giác ở đâu, nên không được dùng
  sự tự do đó cho lựa chọn mặc định.
- **Ngôn ngữ giao diện:** tiếng Việt.

## Tính năng đã có / đã lên kế hoạch ở backend (xem docs/PLAN.md)
- Flashcard ôn tập ngắt quãng (FSRS) với 4 mức tự đánh giá: Again / Hard / Good / Easy (cần tên tiếng Việt theo góc nhìn người học), hiện trước khoảng ôn tiếp theo; đọc to (TTS); phím tắt.
- Bài test ngắn (10 câu, phản hồi ngay) và bài thi dài mô phỏng thi thật (có đồng hồ, chỉ có kết quả khi nộp, điểm theo domain, đánh dấu câu xem lại).
  Loại câu: một đáp án, nhiều đáp án, điền, viết luận (AI chấm theo rubric).
- AI: sinh thẻ, sinh câu hỏi, giải thích vì sao sai, chấm bài viết.
- Câu làm sai tự thành thẻ ôn.
- Màn mới từ brief này, backend sẽ bổ sung: phiên học tập trung có hẹn giờ + ghi chú nhanh; lộ trình chương–bài; ghi chú dài liên kết bài học; nhìn lại theo tuần (phản tư).

## Nguồn cảm hứng: lấy từ chính thế giới của việc học
Bản sắc phải đến từ chất liệu, đồ vật và ngôn ngữ của việc học, không đến từ xu hướng UI. Trước khi thiết kế, liệt kê 8–10
hình ảnh/vật thể/thói quen đặc trưng của việc tự học (vd: lề sách có ghi chú tay, thẻ ghi nhớ, bút highlight, mục lục, thời khoá biểu,
dấu trang, đồng hồ cát, vở ô li, bảng phấn, thư viện yên tĩnh…). Chọn 1–2 thứ làm "ý tưởng gốc" cho toàn bộ hệ thống, giải thích vì sao
chúng hợp với người dùng ở trên, rồi để ý tưởng đó chi phối màu, chữ, bố cục và chuyển động.

## Danh sách cấm (dấu hiệu UI do AI tạo đại trà)
Không dùng những thứ sau trừ khi brief yêu cầu rõ:
1. Nền kem ấm (~#F4F1EA) + serif tương phản cao + điểm nhấn màu đất nung/cam đất (~#D97757).
2. Nền gần đen + một màu nhấn neon (xanh acid, đỏ son).
3. Bố cục kiểu báo giấy: đường kẻ mảnh, radius = 0, cột chữ dày đặc.
4. Bộ "SaaS card": nội dung bị chặt thành các card bo góc giống hệt nhau, cùng một border-radius cho mọi cấp, cùng bóng xám nhạt rgba(0,0,0,.1), gradient trang trí.
5. "Template chrome": nhãn chữ IN HOA giãn chữ phía trên mọi tiêu đề; chuỗi meta nối bằng dấu chấm giữa (A · B · C); nhãn dạng "TỪ — cụm từ"; dùng #0B0B0B/#111 thay cho đen; font monospace cho nhãn số liệu nhỏ; thêm "→" vào cuối nút/link.
6. Tô nổi một từ duy nhất trong tiêu đề (in nghiêng/đậm/đổi màu riêng một chữ).
7. Số thứ tự trang trí 01/02/03 khi nội dung không thực sự là một trình tự.
8. Hero mặc định: con số to + nhãn nhỏ + vài chỉ số phụ + gradient.
9. Hiệu ứng fade-slide-up cho từng section, hover transition trên mọi card.
10. Dashboard tiến độ kiểu gamification rẻ tiền: streak lửa, huy hiệu, confetti, vòng tròn phần trăm khắp nơi.
11. Icon set mặc định rải đều cho có, emoji trong UI.

## Nguyên tắc thiết kế
- Chữ là cá tính của sản phẩm. Dùng 1 hoặc 2 họ font, nếu 2 thì phải khác biệt rõ. Không chọn font phản xạ (Inter, Roboto, Poppins).
  Thang chữ rõ ràng theo tinh thần "The Elements of Typographic Style". Độ dài dòng < 80 ký tự; body serif thì line-height cao hơn một chút.
  Font phải hỗ trợ tiếng Việt đầy đủ dấu.
- Cấu trúc thị giác là thông tin: viền, đường kẻ, đánh số, nhãn chỉ xuất hiện khi chúng mã hoá ý nghĩa thật.
- Phân cấp phải thấy được: các loại khối khác nhau (bài học, ghi chú, thẻ ôn, mục tiêu) có hình thức khác nhau, không cùng một card.
- Dồn sự táo bạo vào MỘT chỗ. Một yếu tố đáng nhớ, mọi thứ xung quanh yên tĩnh và kỷ luật. Trước khi chốt, bỏ đi một "món phụ kiện".
- Chuyển động: chỉ một khoảnh khắc được dàn dựng (vd: khi bắt đầu phiên học tập trung). Chuyển động phản hồi hành động người dùng
  (mở, gập, xác nhận) thì được, miễn là cho thấy cái gì vừa thay đổi.
- Dùng hằng ngày, nhiều giờ: ưu tiên dễ đọc, mật độ vừa phải, ít xao nhãng hơn là "wow" lần đầu.

## Chữ trong giao diện (copy)
- Viết từ góc nhìn người học ("Ôn lại hôm nay", không phải "Spaced repetition queue").
- Câu chủ động, viết hoa kiểu câu thường, không thừa chữ, không quảng cáo.
- Nút nói đúng điều sẽ xảy ra ("Bắt đầu 25 phút", không phải "Tiếp tục"). Một hành động giữ cùng tên suốt luồng: "Lưu ghi chú" → "Đã lưu ghi chú".
- Trạng thái trống là lời mời hành động. Lỗi nói rõ chuyện gì xảy ra và cách sửa, không xin lỗi, không mơ hồ.
- Dùng nội dung học thật, không lorem ipsum.

## Phạm vi màn hình (theo thứ tự ưu tiên)
1. Hôm nay: mở ra là biết nên học gì, ôn gì, trong bao lâu.
2. Phiên học tập trung: ít xao nhãng nhất, có hẹn giờ và chỗ ghi chú nhanh.
3. Lộ trình/khoá học: cấu trúc chương–bài, vị trí hiện tại, phần đã nắm/chưa nắm.
4. Ghi chú: đọc và viết dài thoải mái, liên kết ghi chú với bài học.
5. Ôn tập: thẻ ghi nhớ, tự đánh giá mức nhớ.
6. Nhìn lại tiến bộ: phản tư theo tuần, không phải bảng điểm thi đua.
(Thêm từ backend: làm bài test ngắn / thi dài và xem kết quả.)
Mỗi màn có đủ trạng thái: trống, đang tải, lỗi, và "đầy" với dữ liệu thật.

## Quy trình bắt buộc
1. **Đề xuất định hướng:** đối tượng, công việc chính của sản phẩm, ý tưởng gốc. Hai hướng thiết kế khác hẳn nhau, mỗi hướng 3–4 câu.
2. **Hệ token cho hướng được chọn:** màu (4–6 màu có tên riêng gắn ý tưởng gốc + hex + vai trò, có bộ dark mode); chữ (font, vai trò, thang cỡ,
   weight, line-height, letter-spacing); không gian & hình khối (thang spacing, radius theo cấp bậc, cách dùng viền/bóng);
   bố cục (1 câu + wireframe ASCII cho màn Hôm nay và Phiên học, căn trái/giữa ở đâu và vì sao); 3–5 nguyên tắc riêng.
3. **Tự phản biện trước khi code:** với từng phần, hỏi "nếu nhận brief tương tự cho app học khác, mình có ra đúng kết quả này không?"
   Nếu có, đó là mặc định: sửa và ghi rõ đã đổi gì, vì sao. Đối chiếu danh sách cấm.
4. **Xây dựng** (chỉ sau khi chủ sản phẩm duyệt): code theo kế hoạch đã sửa; token, không hard-code màu; cẩn thận độ ưu tiên selector.
5. **Tự phê bình sau khi xây:** 3 điểm còn "giống template" và sửa; chỉ ra yếu tố đáng nhớ duy nhất.

## Chuẩn chất lượng tối thiểu
Responsive xuống 360px; focus bàn phím rõ; tôn trọng prefers-reduced-motion; tương phản WCAG AA; vùng chạm ≥ 44px trên mobile;
dark mode được thiết kế chứ không phải đảo màu.
