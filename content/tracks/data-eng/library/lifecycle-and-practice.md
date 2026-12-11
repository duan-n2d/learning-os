---
title: "Vòng đời và thực hành Data Engineering"
summary: "Kết nối khám phá, thiết kế, bàn giao, vận hành và phát triển thành vòng đời kỹ nghệ có thể lặp lại."
category: "Kỹ thuật dữ liệu"
order: 11
tags: ["vòng đời data engineering", "thực hành kỹ nghệ", "nghề nghiệp"]
source_repo: "https://github.com/duan-n2d/learning-data-platform/blob/main/content/vi/skills/data-engineering/lifecycle-and-practice.md"
# synced: learning-data-platform
---
# Vòng đời và thực hành Data Engineering

Data engineering là vòng đời liên tục, không phải xây pipeline một lần rồi thôi. Công việc đáng tin cậy bắt đầu từ nhu cầu quyết định/sản phẩm và tiếp tục qua hỗ trợ, thay đổi đến khi ngừng sử dụng.

## Các giai đoạn vòng đời

1. **Khám phá:** xác định người dùng, quyết định, hệ thống nguồn, ràng buộc và kết quả đo được.
2. **Thiết kế:** định nghĩa contract, grain, kiến trúc, quyền, freshness, hành vi lỗi và chủ sở hữu.
3. **Ingestion:** lấy snapshot hoặc thay đổi kèm định danh truy vết và checkpoint khôi phục.
4. **Biến đổi:** tạo model được kiểm thử, tài liệu hóa với ngữ nghĩa nghiệp vụ rõ.
5. **Phục vụ:** công bố dữ liệu qua mart, semantic model, BI, API hoặc ứng dụng có kiểm soát.
6. **Vận hành:** quan sát chất lượng, freshness, latency, chi phí, bảo mật và sự cố; xử lý theo runbook.
7. **Phát triển hoặc ngừng:** rà mức sử dụng/phụ thuộc, chuyển consumer, thông báo thay đổi phá vỡ và xóa dữ liệu cũ an toàn.

Đây là các vòng phản hồi. Sự cố production có thể cho thấy contract chưa rõ; dữ liệu sử dụng có thể chỉ ra model đắt tiền không còn phục vụ nhu cầu.

## Thực hành kỹ nghệ

- Quản lý phép biến đổi trong version control và review.
- Tự động hóa build, test và kiểm tra triển khai lặp lại.
- Giữ thay đổi đủ nhỏ để chẩn đoán và rollback.
- Tách quyền truy cập dữ liệu development, test và production.
- Tài liệu hóa quyết định/giả định mà người bảo trì sau cần biết.
- Đo hành vi dịch vụ từ góc nhìn consumer, không chỉ trạng thái task.

## Ví dụ vận hành: nguồn giao dữ liệu trễ

Giả sử bảng `orders` thường hoàn tất lúc 06:00, nhưng đến 06:40 phân vùng mới nhất vẫn là ngày hôm trước. Dashboard doanh thu chạy lúc 07:00 và SLA freshness là sáu giờ. Một quy trình vận hành có thể làm theo thứ tự:

1. **Phát hiện:** kiểm tra thời điểm event mới nhất và thời điểm ingest thành công; không chỉ dựa vào trạng thái task màu xanh.
2. **Khoanh vùng:** xác định độ trễ bắt đầu ở nguồn, hàng đợi ingestion hay phép biến đổi. So sánh số hàng và watermark giữa các ranh giới.
3. **Giảm tác động:** giữ nguyên bản dashboard cuối cùng đã đạt kiểm tra, gắn nhãn thời điểm dữ liệu và thông báo cho consumer; không công bố một phân vùng cũ như thể là mới.
4. **Khôi phục:** chạy lại từ checkpoint hoặc backfill khoảng thiếu với khóa ghi idempotent; sau đó kiểm tra count, khóa duy nhất và tổng tiền đối chiếu.
5. **Đóng sự cố:** ghi timeline, nguyên nhân, consumer bị ảnh hưởng và hành động ngăn tái diễn; cập nhật runbook nếu bước xử lý còn phụ thuộc trí nhớ cá nhân.

Tách chỉ số giúp chọn đúng hành động: freshness cho biết dữ liệu cũ bao lâu; lag cho thấy backlog; error rate cho biết lỗi xử lý; thời gian commit giúp nhận ra nút thắt xuất bản. Một cảnh báo nên chỉ rõ bảng, phân vùng, ngưỡng, lần thành công gần nhất và người chịu trách nhiệm.

## Bài tập: viết runbook có thể bàn giao

Với ví dụ `orders` trễ ở trên, viết runbook tối đa một trang gồm điều kiện kích hoạt, ba truy vấn/kiểm tra đầu tiên, cách giữ nguyên dữ liệu đã công bố, bước replay an toàn, phép đối chiếu trước khi mở lại consumer và điều kiện đóng sự cố. Dùng số giả lập rõ ràng (ví dụ SLA sáu giờ, nguồn trễ 40 phút) và nêu cách xử lý nếu replay tạo bản ghi trùng. Một người khác phải có thể làm theo mà không cần hỏi tác giả.
