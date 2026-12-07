# Bậc 3 vocabulary, lô C: ba tác vụ theo phạm vi thông tin

Báo cáo lịch sử pha222; xem [bậc4 grammar](b4-grammar-question-additions.md) cho lô sau. Số liệu bên dưới thuộc nguồn và bằng chứng pha222.

Pha219→222: thêm ba tác vụ khó, giữ nguyên mọi trường và219 ID trước lô. Hiện toàn ngân hàng79/121/22; không thêm domain, thẻ, library hoặc learn. Bậc3 là chặng nội bộ, không phải nhãn CEFR.

## Từng câu và căn cứ bổ sung

| Câu | ID mới | Khó | Mục tiêu | Đáp án | Nguồn / bài ôn | Khác tác vụ gần nhất |
|---|---|---:|---|---|---|---|
| V99 | `s_0801aa8784cf6c55` | 3 | Giữ bộ phận và phạm vi mốc thời gian riêng từng mục khi chuyển lời khai sang bản ghi | Đầu đau từ hôm qua đến nay; lưng đang đau nhưng mục 2 chưa ghi từ lúc nào; người nói muốn sắp lịch, chưa nêu lịch đã xác nhận. | [library/work-health-and-appointments.md](library/work-health-and-appointments.md) / `vocab-health-body` | G66 kiểm tạo câu số nhiều với tut/tun và seit gestern; V81 kiểm nghĩa vereinbaren. Câu này đọc ba mục riêng và giữ trường chưa biết, không hỏi lại dạng chia hoặc chỉ nghĩa một động từ. |
| V100 | `s_7720085ac750a600` | 3 | Tách quan hệ thích nhất, hai sở thích chưa so hạng và năng lực khỏi cam kết tham gia | Lan thích đọc và nghe nhạc, thích đạp xe nhất, biết bơi; chưa nêu đọc hay nghe nhạc được thích hơn, cũng chưa nhận lời đi bơi. | [library/weather-hobbies-and-descriptions.md](library/weather-hobbies-and-descriptions.md) / `vocab-hobbies` | V84 nhận nghĩa am liebsten, V86 giới hạn suy luận từ đi bơi. Câu này phải bảo toàn một thứ tự sở thích chưa đầy đủ: hai dòng gern không cho biết dòng nào hơn; không phải chọn một buổi có sẵn như R47. |
| V101 | `s_89e1a421546aaab7` | 3 | Đọc nhãn nghỉ học/nghỉ phép theo đúng người và kiểm phần giao ba lịch, khác gộp các khoảng | Con nghỉ học 14 ngày; lịch nghỉ phép mẹ và bố không giao nhau, nên bảng chưa cung cấp 7 ngày cả ba cùng có lịch nghỉ. | [decks/de-travel-hotel.yaml](decks/de-travel-hotel.yaml) / `vocab-travel-hotel` | V37 hỏi nghĩa Urlaub; V77 tính thời gian đi–hẹn–về một người. Câu này phân biệt lịch của ba người với hai nhãn khác nhau; kỳ nghỉ của con bao phủ hai khoảng không chứng minh bố mẹ cùng nghỉ. Không đổi giờ trong tác vụ một người. |

## Đối chiếu tác vụ

- V99: ba mục trên phiếu được tách rõ. Chỉ mục đau đầu có seit gestern; mục lưng không ghi mốc bắt đầu. Möchte einen Termin vereinbaren là mong muốn sắp lịch, chưa có lời xác nhận. Đây là đọc lời khai giả bằng ngôn ngữ, không đưa chẩn đoán, điều trị hoặc khuyến cáo y tế.
- V100: hai câu gern không xác định thứ tự giữa đọc và nghe nhạc. Có ít nhất hai thứ tự vẫn phù hợp: đọc trước nghe nhạc hoặc nghe nhạc trước đọc, cùng đặt đạp xe ở mức thích nhất. Hai mô hình này chứng minh chưa được tự chọn một thứ tự; không khẳng định mọi sở thích đều có thứ tự nghiêm ngặt hoặc không thể ngang nhau. Kann schwimmen giữ trường năng lực, không tạo một lời nhận tham gia.
- V101: các ngày được tính gồm hai đầu. Lịch mẹ={1,…,7}, bố={8,…,14}; hợp của hai tập là14 ngày, nhưng giao rỗng. Lịch nghỉ học của con phủ cả hai khoảng không làm bố mẹ cùng nghỉ. Kết luận giới hạn ở những lịch nghỉ đã ghi, không suy rằng gia đình không thể đi cùng vào lúc khác.

Các mô hình kiểm đọc cấu trúc trường/dữ kiện từ stem, không tự đánh giá toàn bộ ngữ nghĩa tiếng Đức. Nguồn đã đối chiếu trực tiếp gồm phần mô tả cơ thể/lịch hẹn, gern–lieber–am liebsten và können, cùng thẻ Ferien/Urlaub ở các deck đã học trước mốc. Schulferien có chú giải ngay tại câu. Không thêm URL ngoài hoặc yêu cầu Perfekt/Nebensatz bậc4. Difficulty là nhận định biên soạn, chưa hiệu chỉnh bằng dữ liệu người học.

## Kết quả và điều kiện chưa đạt

- 219/219 câu trước giữ nguyên nội dung và ID; ba ID mới không giao ID cũ.222 stem duy nhất sau chuẩn hóa; ba nhóm trùng ý cũ vẫn chờ thay stem, chưa nghiệm thu không trùng ý toàn track.
- Actual worker grade/normalize:444 lượt chính và5 biến thể text;3 essay dùng stub ghi nhận rubric, không gọi AI hoặc chấm chất lượng bài viết thật.
- ExamScreen thật với HTTP fixture:222 câu ×3 chế độ=666 lượt,9 lượt cho ba câu mới; không tràn ngang/lỗi JavaScript. Đã xem mobileV101. Không kiểm tích hợp Worker/D1/provider sống.
- Giữ riêng bằng chứng và ảnh pha222 cùng các pha138/155/175/199/219; checker pha cũ xác minh toàn chuỗi nguồn trước khi đối chiếu snapshot.
- npm run validate và npm run content:check đều exit0. Không seed/deploy.

Vocabulary bậc3 đạt **mục tiêu số lượng 70 câu,14/42/14**. Ba stem V13/V20/V38 vẫn treo, nên bộ không bị treo chỉ67 câu,12/41/14; nếu chưa được xử lý cần dự phòng2 dễ+1 trung bình. V28 treo thuộc bậc1, không đếm lại vào bậc3. Grammar/reading bậc3 mỗi domain10 theo2/6/2. Đạt số lượng không chứng minh người học đã đạt bậc, không loại bỏ các câu trùng đang chờ và không tạo bộ lọc tự động cho app.

**Chưa nghiệm thu toàn bậc3 hoặc toàn track.** Mười stem toàn track và front Grad vẫn chờ duyệt. Phiếu checkpoint cố định trong guide vẫn là mốc đang dùng; domain toàn kho chưa tự lọc theo bậc.

Bước tiếp: bậc4 còn29 câu theo kịch bản: grammar10 (0/4/6), vocabulary9 (2/5/2), reading10 (2/6/2). Toàn track còn108 theo kịch bản cộng thêm, cùng10 dự phòng nếu stem chưa được xử lý; chưa sinh các câu này. Các con số là dự toán độ phủ, không thay điều kiện nội dung khác biệt và kiến thức đã học.

Bằng chứng: [receipt](practice/runtime-evidence/b3-vocab-c-question-additions.json), [so sánh/mô hình](practice/runtime-evidence/b3-vocab-c-question-additions-check.json), [grader](practice/runtime-evidence/b3-vocab-c-bank-worker-grading-check.json), [render](practice/runtime-evidence/b3-vocab-c-bank-render-check.json), [npm](practice/runtime-evidence/b3-vocab-c-npm-checks.json), [ánh xạ hiện tại](bank-stage-review.md).
