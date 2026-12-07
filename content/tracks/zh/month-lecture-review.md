# Review kế hoạch 30 ngày tiếng Trung

Đọc toàn bộ `month.yaml`, đối chiếu 12 bài learn, 33 lesson path và cấu hình mock hiện hành. Sửa lời hướng dẫn, giữ nguyên schema, chỉ tiêu số, danh sách bài/deck của bốn tuần. Chưa chọn HSK 2.0/3.0, chưa đổi bậc, trọng số đề hoặc bốn stem đang chờ duyệt.

| Phần | Vấn đề trước sửa | Kết quả |
|---|---|---|
| Mục tiêu phát âm | Câu “nói đúng” không cho biết ai đối chiếu; quiz chữ có thể bị hiểu là chấm nói. | Chọn từ đã học, tách lỗi nghe/đọc, lưu bản thu và đánh dấu chưa xác nhận nếu thiếu đối chiếu. Phân biệt pinyin thanh gốc với đọc nối. |
| Mục tiêu thẻ/chữ | 250 từ, 100 chữ và chỉ số ghi nhớ có thể bị hiểu là cùng một phép đo hoặc bảo đảm thành thạo. | Nêu đây là chỉ tiêu theo dõi; thẻ không đồng nhất với từ/chữ, số thẻ đã gặp gồm thẻ cũ được ôn. Không dùng chúng thay đầu ra giao tiếp. |
| Thời gian | Mock 40 phút bị ghép với lịch 30 phút/ngày; dòng năm phút có thể bị hiểu là chia bài có timer. | Buổi thường giữ 30 phút; mock cần 40 phút liên tục, buổi kèm viết/tự kiểm là 50 phút và thay toàn bộ lịch thường. Không đủ thời gian thì hoãn. |
| Điểm | Tháng đặt 60%, trong khi app cấu hình ngưỡng đạt 70%. | Giữ chỉ tiêu gốc 60% và nói rõ đây là mốc tham khảo dưới ngưỡng app, không gọi là đậu. Chưa căn chỉnh HSK hoặc đánh giá nghe/nói. |
| Tuần 1 | Điểm sai thanh có thể bị tự chấm qua đáp án chữ. | Lưu đối chiếu 20 từ, ít nhất hai chỗ cần sửa và mười chữ viết theo mẫu; chưa có người nghe thì ghi phần phát âm chưa xác nhận. |
| Tuần 2 | Tự giới thiệu và giờ/ngày chưa có dữ kiện hoặc đường ôn cụ thể. | Dùng hồ sơ có dữ kiện, ít nhất bốn trong năm câu đúng; lỗi 是/有, câu hỏi, số/lượng từ chỉ về từng bài tương ứng. |
| Tuần 3 | Nhiều cấu trúc được liệt kê có thể bị hiểu phải nhét vào mỗi câu. | Nhật ký năm câu có ngữ cảnh, hai cặp sửa và lý do; tách nơi chốn, phạm vi phủ định, thể động từ. |
| Tuần 4 | Tên HSK 2 dễ thành cam kết cấp độ; đạt 60% thiếu cách đọc lỗi. | Đổi tiêu đề thành kỹ năng, nhãn cấp cũ trong bài/deck vẫn chờ quyết định. Tin nhắn có bốn dữ kiện; mock ghi ba lỗi và câu chưa học, chưa đo thì ghi chưa đo. |

Mỗi tuần sáu ngày hoạt động và một ngày nghỉ/bù. Hai ngày cuối của tháng là dự phòng, không cộng sẵn vào tổng. Không làm mock: 24 × 30 = **720 phút (12 giờ)**. Thay một buổi bằng 50 phút: 23 × 30 + 50 = **740 phút (12 giờ 20 phút)**. Tổng ước lượng đọc của 12 learn hiện tại là 130 phút, không phải 300 phút từ 12 path sessions: learn và path là hai loại bài khác nhau. Khả năng hoàn thành còn phụ thuộc luyện và sửa lỗi; số phút không là bằng chứng đạt năng lực.

Không tạo bài mới, đổi ID, viết lại learn/library hoặc đặt một khung bậc trong lô này. Phần luyện phát âm/viết là tự kiểm có đối chiếu; app không tự chấm hướng nét hoặc phát âm từ các checkbox.

## Bằng chứng

[Snapshot trước sửa](practice/runtime-evidence/month-review/before.json) giữ đầy đủ nguồn cũ. [Kiểm cuối](practice/runtime-evidence/month-review/check.json) so các phần được giữ, hash 66 file nguồn ngoài month và đủ 446 thẻ, 101 câu, 33 lesson path. Kiểm React dùng chính `MonthScreen` với API fixture đọc từ YAML mới ở desktop/mobile/dark, đối chiếu toàn bộ outcome/checkpoint/liên kết và thử checkbox cục bộ. Không bấm nút bắt đầu/đặt lại ngày, không ghi D1. Sơ đồ và library không đổi nguồn nên không chạy lại render các phần đó.

## Đề xuất code riêng: phạm vi điểm mock theo tháng

Truy vấn mock trong `worker/month.ts` chỉ lọc track, mode và trạng thái nộp, thiếu mốc bắt đầu tháng; `mockSince` hiện là alias của danh sách lifetime. Trong khi đó `MonthScreen` nói số đo tính từ ngày bắt đầu/đặt lại. Đây là bất nhất giữa cách đếm và lời giao diện, không chỉ vấn đề của tiếng Trung.

Đã trích nguyên truy vấn từ source và chạy SQLite fixture: một mock 90% trước mốc, một mock 50% sau mốc và một mock track khác. Query hiện hành trả `[90, 50]`, highest = 90; query đề xuất thêm `submitted_at >= ?2` chỉ trả `[50]`. Đây là kiểm SQL thật với dữ liệu giả, chưa chạy endpoint worker hay D1 thật. [Receipt](practice/runtime-evidence/month-review/month-sql-reference.json).

Đề xuất cần được chốt riêng: số đo tháng và before/after mặc định dùng bài nộp từ ngày bắt đầu; nếu cần xem lifetime thì đặt nhãn/lượt xem riêng. Không xóa lịch sử khi đặt lại. Cần kiểm trước/sau mốc, đúng mốc, bài chưa nộp, điểm tối đa bằng 0, track khác và trường hợp chưa có mock trong kỳ; không lấy bài lifetime làm baseline của tháng mới. Cũng nên sửa lời “Đạt mục tiêu” để không biến trung bình sáu chỉ tiêu đạt 90% thành chứng nhận mọi năng lực hoặc mọi chỉ tiêu đều đạt.

Chưa sửa app/schema hay áp dụng query đề xuất. Ngưỡng 60/70 là hai mục đích được làm rõ, không đổi thành điểm thi HSK chính thức. Khung HSK và bốn stem vẫn chờ duyệt; chưa nghiệm thu toàn track, không seed/deploy lô này.
