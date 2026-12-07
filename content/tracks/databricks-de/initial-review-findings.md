# Databricks — phát hiện ban đầu trước khi sửa

Các phát hiện kiến thức dưới đây chưa áp dụng. Một sửa trình bày độc lập đã được
ghi riêng tại [render-review.md](render-review.md): ngắt chuỗi code nội tuyến ở
Auto Loader bước 3 để hết tràn trang, giữ nguyên ý kỹ thuật và ID.

Ngày 2026-12-04. Phạm vi: đã đọc các bài/đoạn nêu dưới đây và đối chiếu nguồn
chính thức ở các nhận định có nguồn. Chưa review đầy đủ 12 bài, 38 step, 211 thẻ
hoặc 131 câu. Chưa sửa nội dung; bảng này là đầu vào cho blueprint và từng lô sửa.

| Bài / đoạn | Vấn đề cụ thể | Cần sửa hoặc kiểm chứng | Loại |
|---|---|---|---|
| `exam-overview-and-prep`, cách đọc câu tình huống | “Ưu tiên giải pháp native ... thường đúng hơn một script tự viết” dạy mẹo chọn nhãn sản phẩm thay vì suy từ ràng buộc | Thay bằng quy trình xác định yêu cầu, loại đáp án vi phạm, so khả năng vận hành/chi phí; có ví dụ tự biên soạn mà giải pháp native vẫn không đáp ứng điều kiện | Phương pháp sư phạm, không phải một định luật thực tế |
| Cùng bài, kế hoạch tuần | Có MERGE và lệnh bảo trì nhưng không có dữ liệu nguồn/đích, kết quả kỳ vọng, bước chạy lại hoặc môi trường | Bổ sung lab nhỏ có dữ liệu, nghiệm thu và hoàn nguyên; không gọi đoạn cú pháp minh họa là bài thực hành đã chạy | Thiếu thực hành kiểm chứng |
| `cost-and-cluster-choices`, Photon | “workload ... thường chạy nhanh đến mức tổng chi phí thấp hơn” chưa có phép đo trong bài | Giữ khả năng tăng tốc, bổ sung giới hạn operation/fallback và cách so thời gian × giá cùng dữ liệu; không hứa chắc tiết kiệm | Khái quát quá mức; chưa phải số đo |
| Cùng bài, chọn compute | Bảng ghi classic “kiểm soát đầy đủ” và serverless “không cấu hình” quá tuyệt đối | Nêu rõ phần do nhà cung cấp quản lý, cấu hình người dùng còn chọn được và giới hạn theo workload/runtime/cloud | Cần giới hạn phạm vi |
| `auto-loader-and-copy-into`, ví dụ thứ hai | `schema_path` và `src` chưa được khai báo; không có fixture file hoặc output kỳ vọng | Ghi rõ đoạn rút gọn hoặc tạo lab đầy đủ với volume/path đã chuẩn bị; thêm dữ liệu cột mới/sai kiểu và thao tác restart | Ví dụ chưa tự chạy được |
| Cùng bài, guarantee | “đúng một lần” chưa nêu đầy đủ danh tính checkpoint, source replay và sink; chỉ kể hai mode phát hiện | Rà lại các điều kiện thực tế và chế độ file events hiện hành; không chốt sửa guarantee trước khi đối chiếu tài liệu riêng Auto Loader | Cần xác minh thêm, chưa kết luận sai |
| `structured-streaming-basics`, checkpoint và foreachBatch | Đầu bài dễ bị hiểu mọi callback đều exactly-once; sau đó nói “MERGE theo khóa và dedupe trong batch là đủ” | Phân biệt native sink với callback at-least-once; yêu cầu logic replay ổn định, ví dụ phép cộng dồn khi chạy lại vẫn tăng hai lần dù khóa không trùng | Khẳng định điều kiện đủ quá rộng |
| Cùng bài, watermark | Mô tả như “trễ tối đa” thiếu chiều bảo đảm và quan hệ event time; dễ suy mọi record ngoài ngưỡng đều bị loại | Ví dụ max event time − delay; trong ngưỡng được bảo đảm xử lý, ngoài ngưỡng không được bảo đảm; giải thích state/window/output mode | Thiếu điều kiện quan trọng |
| Cùng bài, đường dẫn | `/Volumes/main/chk/events_silver` và `/Volumes/main/chk/customers` không chỉ rõ đâu là volume và đâu là thư mục con checkpoint; dễ đụng volume root | Dùng namespace có volume rõ rồi mỗi query một thư mục con; thêm bước tạo/quyền và cách nhận biết checkpoint nguồn | Ví dụ môi trường chưa đầy đủ |
| `medallion-architecture`, quyền | “GRANT SELECT ON SCHEMA prod.gold là đủ” bỏ qua quyền USE CATALOG/USE SCHEMA đã được giải thích đúng ở bài UC | Viết đủ điều kiện truy cập hoặc dẫn lại ba quyền, kiểm bằng hai principal khác quyền | Sai nếu hiểu là điều kiện đủ độc lập |
| Cùng bài, silver | Cast thường có thể lỗi trong ANSI mode trước khi expectation xử lý; `valid_id` không phát hiện amount/date không hợp lệ | Chọn cast/try_cast theo mục tiêu, có fixture hỏng, đường quarantine và số dòng đầu vào/đầu ra | Thiếu nhánh lỗi, cần chạy thực tế |
| `delta-lake-essentials`, MERGE | `updates` chưa tạo; dùng `UPDATE SET *` trong ví dụ có `op` nhưng chưa nói schema nguồn/đích | Tạo schema và fixture, chọn cột cập nhật rõ, kiểm duplicate source và chạy lại; không tự cho rằng ví dụ đã chạy | Thiếu ngữ cảnh kiểm chứng |
| `asset-bundles-and-cicd`, cấu trúc file | `databricks.yml` ở root nhưng notebook path `../src/ingest.py` không khớp cây `src/` tại root như được trình bày | Rà quy tắc path của bundle và vị trí khai báo thực; dùng template tự chứa, CLI validate thật khi có môi trường phù hợp | Khả năng lỗi ví dụ, cần kiểm |
| Bài library và learn bundle | Tên Asset Bundles cũ; nói validate chặn lỗi trước khi chạm workspace dễ bị hiểu là kiểm offline mọi điều kiện | Đổi tên hiển thị có chú thích tên cũ; phân biệt validate cấu hình, auth/API, test dữ liệu và deploy. Giữ slug/ID, không gọi validate là test tích hợp | Tên hiện hành + giới hạn công cụ |

Các nhận xét không có nguồn riêng ở trên là phát hiện khi đọc mã/văn bản hoặc
câu hỏi cần kiểm, không được dùng làm kết luận sản phẩm đã đổi tính năng.

Nguồn đã đối chiếu:

- [Trang chứng chỉ](https://www.databricks.com/learn/certification/data-engineer-associate)
  và [guide hiện được trang liên kết](https://www.databricks.com/sites/default/files/2026-10/Databricks-Certified-Data-Engineer-Associate-Exam-Guide-August-2026.pdf):
  xác nhận bảy domain và tên Declarative Automation Bundles; chưa lấy câu mẫu để
  xây ngân hàng.
- [Photon](https://docs.databricks.com/aws/en/compute/photon): chỉ tăng tốc các
  operation được hỗ trợ, có fallback; đây là cơ sở thêm giới hạn, không phải bằng
  chứng mọi workload tốn ít tiền hơn.
- [foreachBatch](https://docs.databricks.com/aws/en/structured-streaming/foreach):
  callback mặc định chỉ bảo đảm at-least-once; người viết phải thiết kế end-to-end.
- [Watermark](https://docs.databricks.com/aws/en/structured-streaming/watermarks):
  bảo đảm trong ngưỡng, có thể xử lý ngoài ngưỡng nhưng không bảo đảm.

Chưa xóa cặp thẻ Repair run, chưa sửa stem/front hoặc retag domain. Khi bắt đầu
lô sửa, so ID với `practice/runtime-evidence/initial-inventory.json`; mọi thay đổi
được duyệt phải có old→new, không seed trong các lô review.
