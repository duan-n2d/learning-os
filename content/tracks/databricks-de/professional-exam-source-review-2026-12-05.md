# Professional: đối chiếu đề cương sau khi đổi mục tiêu

Người dùng đã chọn Professional. Ngày 2026-12-05, [trang chứng chỉ](https://www.databricks.com/learn/certification/data-engineer-professional) liên kết trực tiếp [exam guide ngày 09/10/2026](https://www.databricks.com/sites/default/files/2026-10/Databricks-Certified-Data-Engineer-Professional-Exam-Guide-9-Oct-2026.pdf). Dùng guide này làm đầu vào lập blueprint; chưa đổi cấu hình Associate hiện tại.

## Bảng phải dùng khi lập kế hoạch mới

| Section | Nội dung | Tỷ trọng trong PDF | Số câu đề nghị trong mock nội bộ 60 câu |
|---|---|---:|---:|
| 1 | Python/SQL cho xử lý dữ liệu | 23% | 14 |
| 2 | Thu nhận dữ liệu | 12% | 7 |
| 3 | Biến đổi dữ liệu | 12% | 7 |
| 4 | Giám sát/cảnh báo | 10% | 6 |
| 5 | Chi phí/hiệu năng | 15% | 9 |
| 6 | An toàn/tuân thủ | 8% | 5 |
| 7 | Quản trị dữ liệu | 5% | 3 |
| 8 | Debug/deploy | 10% | 6 |
| 9 | Mô hình dữ liệu | 5% | 3 |
| **Tổng** | | **100%** | **60** |

Phân bổ mock dùng largest remainder, là lựa chọn nội bộ chứ không hứa số câu chính xác theo section trên đề thật. Guide ghi 60 câu tính điểm, có thể có câu không tính điểm, thời gian 120 phút. Chưa lấy cấu hình 45 câu/90 phút của Associate hoặc pass_pct 70 trong app làm chuẩn Professional. Điểm đậu không được trang chứng chỉ công bố; cần ghi CẦN KIỂM nếu muốn dùng ngưỡng chính thức, không tự đoán 70%.

## Mâu thuẫn nguồn đã thấy

Trang giới thiệu vẫn có bảng **10** mục và tỷ trọng khác, còn phần FAQ nói **59** câu. Guide được chính trang liên kết ghi **9** section và **60** câu. Báo cáo giữ cả khác biệt; không trộn hai bảng hoặc coi FAQ là bản guide mới hơn. Trước lịch thi thực tế phải mở lại guide được liên kết và đối chiếu giấy đăng ký.

## Ảnh hưởng đến nội dung đang có

Giữ slug `databricks-de`, 211 ID thẻ, 131 ID câu và các bài hiện có làm nguồn review. Cần ánh xạ sang chín section, tái dùng các concept/lab data-eng, xác định chỗ thiếu nền tảng và thực hành platform thật. Với yêu cầu ≥40 câu/domain của goal, sàn chín domain là 360 câu; chưa được lấy 360−131 làm số đã đủ điều kiện tái dùng vì ngân hàng cũ thuộc Associate và còn đề thay trùng/ID đang treo.

Phần từ vựng/tính năng trong guide mới cũng phải được kiểm theo tài liệu phiên bản; không chỉ đổi chữ Associate thành Professional hoặc thay tên sản phẩm trong ví dụ chưa chạy. Bước tiếp theo là blueprint/track point để duyệt, rồi sửa từng bậc. Không tự áp dụng 18 stem hoặc sửa `track.yaml` qua báo cáo nguồn này. Không seed/deploy.

## Đối chiếu lại liên kết nguồn — 2026-12-06

Đã mở lại trang Professional và theo liên kết `Data Engineer Professional Exam Guide` ngay trên trang tới đúng PDF ngày 09/10/2026. PDF vẫn ghi 9 section, 60 câu tính điểm, 120 phút và một năm kinh nghiệm thực hành được khuyến nghị; các câu không tính điểm có thể xuất hiện. Tài liệu yêu cầu kiểm lại guide gần ngày thi. [Trang chứng chỉ](https://www.databricks.com/learn/certification/data-engineer-professional) → [PDF được liên kết](https://www.databricks.com/sites/default/files/2026-10/Databricks-Certified-Data-Engineer-Professional-Exam-Guide-9-Oct-2026.pdf).

Trang web hiện vẫn mâu thuẫn nội bộ: bảng nội dung có 10 mục và FAQ trên trang Professional ghi 59 câu, trong khi liên kết PDF nói 9 section và 60 câu tính điểm. Chính trang Professional cũng ghi điểm đậu không công bố; không dùng ngưỡng 70% của app làm pass mark chính thức. [Trang Professional và FAQ hiện hành](https://www.databricks.com/learn/certification/data-engineer-professional). Blueprint vì vậy dùng outline PDF cho ánh xạ section, ghi riêng lựa chọn mock 60 câu và giữ ngưỡng nội bộ là đề nghị, không coi là cấu hình đề thi chính thức.
