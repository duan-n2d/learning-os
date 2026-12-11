# Bậc 3: bài thực hành đời sống và mốc tổng hợp

Đã bổ sung sáu bài library, mỗi bài có giải thích, hội thoại hoặc bảng dữ kiện, ví dụ dịch Việt, bài đổi tình huống và lời giải:

| Bài | Lesson dùng bài | Trọng tâm riêng |
|---|---|---|
| [Gọi món và mua quần áo](library/food-shopping-dialogues.md) | Ăn uống; mua sắm | Phần gọi món và phần cỡ/màu có nhiệm vụ riêng, không yêu cầu đọc/làm lại cùng một bài tập |
| [Nhà ở và sự cố](library/home-and-service-requests.md) | Nhà ở | Thông tin đã ghi/chưa biết, vị trí và yêu cầu sửa/lịch |
| [Giao thông và chỉ đường](library/city-transport-and-directions.md) | Thành phố | Chặng đi, mốc/thời lượng, Gleis/Bahnsteig |
| [Khách sạn và xác nhận](library/hotel-booking-and-confirmation.md) | Du lịch | Số đêm, phạm vi giá và trạng thái phản hồi |
| [Công việc và lịch hẹn](library/work-health-and-appointments.md) | Công việc; sức khỏe | Giới thiệu/lịch bận và hỏi lịch/mô tả điều muốn nói, không yêu cầu suy bệnh hoặc liều dùng |
| [Thời tiết, sở thích, mô tả](library/weather-hobbies-and-descriptions.md) | Thời tiết; sở thích; tính từ | Nhận dữ kiện, gern/lieber/am liebsten và sehr/zu theo nhu cầu |

Giữ đủ32ID lesson trước lô; thêm `vocab-hobbies` dùng deck sở thích và `topics-checkpoint`. Chín guide chủ đề cũ được viết lại theo đầu vào/đầu ra, gắn phần bài đọc tương ứng và thời gian thực hành riêng. Lesson thời tiết được đổi tên hiển thị để tách khỏi sở thích, giữ nguyên ID cũ. Các resource cũ được giữ, bài mới thêm vào đầu danh sách.

Mốc cuối bậc có bảy dòng checklist, bài tự kiểm10câu/12phút với lời giải từng câu, ngưỡng8/10. Mini-project tái dùng hồ sơ Lan từ bậc2, thêm bốn phiếu quán ăn/nhà ở/giao thông/cuộc hẹn; có đầu ra, thang20điểm, ngưỡng16/20, điều kiện giữ đúng dữ kiện và gợi ý nếu kẹt. Sản phẩm dùng tiếp ở bậc4. Không bắt tự tạo Perfekt/Nebensatz hoặc bảng đuôi tính từ trước bài dạy.

Path hiện **34lesson/850phút**, giữ29ID gốc và5ID đã thêm. Bậc3 có11lesson/275phút học tập trung; ngân sách thực hành12giờ trong blueprint là dự kiến, không phải chứng minh đủ giờ đạt CEFR. Mỗi lesson nêu rõ phiên thực hành tách khỏi25phút học. Mini-project khoảng60–90phút, không tính lẫn vào thời gian kiểm mốc.

Kiểm chứng bản cuối:

- Sáu bài mới render bằng React/Markdown/CSS thật ở desktop/mobile/dark:18trạng thái. Kiểm cả25lesson của bốn chapter đầu:75lượt, gồm mốc và danh sách câu hỏi/lời giải. Không tràn ngang hoặc lỗiJavaScript. Đã xem trực tiếp ảnh mobile mốc chủ đề; API nội dung dùng fixture GET, không ghiD1.
- Bằng chứng toàn bộ hiện hành:14learn/234trạng thái sơ đồ và38library/114trạng thái; mỗi SHA khớp file nguồn. Lô này không thêm sơ đồ hoặc sửa14learn cũ.
-22phép kiểm tham chiếu dùng Decimal/datetime xác nhận tổng/tiền thừa, các khoản nhà ở, hành trình, chậm chuyến, số đêm/bữa sáng và giờ bắt đầu trong khung rảnh. Giá/lịch là dữ kiện tự biên soạn, không báo giá hoặc lịch dịch vụ thật. Không dùng phép tính để giả nhận đã chấm phát âm/ngữ pháp tự do của người học.
- So474đơn vị text dài trong library/learn: không có nhóm trùng nguyên văn theo phép chuẩn hóa đã ghi. Đây chưa phải bằng chứng toàn track hết trùng ý; các bài dùng chung được tham chiếu theo phần thay vì sao chép.
- `npm run validate` và `npm run content:check` đều exit0 trên bản cuối. So ID giữ681thẻ và29lesson gốc; không sửa thêm ngân hàng câu hỏi. Không seed/deploy.

Bằng chứng: [b3-path-check.json](practice/runtime-evidence/b3-path-check.json), [b3-path-review.json](practice/runtime-evidence/b3-path-review.json), [b3-path-render-check.json](practice/runtime-evidence/b3-path-render-check.json), [current-render-check.json](practice/runtime-evidence/current-render-check.json).

Mốc vẫn tự chấm theo guide, chưa có chọn câu/chấm tự động theo bậc. Còn ba checkpoint chapter, ánh xạ125dòng ngân hàng, difficulty mục tiêu, month và review trùng ý tổng hợp. Grad và10stem chờ duyệt vẫn chưa áp dụng; chưa nghiệm thu toàn track.
