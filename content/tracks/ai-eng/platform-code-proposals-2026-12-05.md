# Đề xuất code từ kiểm chứng nội dung

Chỉ là đề xuất; chưa sửa code ngoài track, chưa seed/deploy. Các bằng chứng dưới có phạm vi cụ thể, không thay kiểm tích hợp.

## 1. Launcher chat che nội dung trên mobile

Quan sát ở [câu multi](practice/runtime-evidence/kernel-injection-trace-review-01/draft-1-mobile.png) và các lượt trước: nút chat nổi che một phần feedback. Ảnh Focus cũng cho thấy nút gần/đè vùng ghi nhanh. Nội dung/POST fixture vẫn đúng, nhưng chưa thể nghiệm thu mọi pixel/vùng bấm.

Đề xuất giữ lối mở chat ở vị trí không đè nội dung khi đang làm bài hoặc nhập ghi chú, chẳng hạn nút trong header; lựa chọn UX cần kiểm trên màn hình thực tế. Nếu giữ nút nổi, phải dành khoảng trống theo viewport/scroll để toàn bộ feedback và nút thao tác có thể đọc/bấm được, không chỉ thêm padding ở cuối trang.

Khi triển khai: kiểm mobile390×844, landscape844×390, sáng/tối; scroll tới feedback/ghi chú, focus textarea, mở/đóng chat và tiếp tục trả lời. Xác minh thao tác bàn phím/focus riêng, không coi screenshot là accessibility audit.

## 2. Chốt kiểu response của câu multi tại ranh giới API

[23 probes Worker](practice/runtime-evidence/kernel-injection-trace-review-01/draft-worker-grading.json) ghi hành vi của hàm grade hiện tại: map(Number) làm ["0","3"] và [false,3] tương đương [0,3]. Chưa chạy HTTP/auth/D1 để xác nhận toàn bộ contract route; không gọi đây là lỗi auth đã được khai thác.

Đề xuất contract cho response multi do UI gửi: array chỉ gồm integer index trong phạm vi options, không boolean/string, không trùng. Thứ tự không quan trọng; array rỗng có thể biểu diễn chưa chọn và chấm sai theo contract, khác payload sai kiểu. Chốt cách trả lỗi malformed tại API trước khi sửa; không âm thầm chuyển mọi kiểu thành số.

Audit dữ liệu response đã lưu trước khi siết kiểu để tránh làm sai lịch sử. Nếu cần hỗ trợ legacy numeric-string, phải có đường normalize/version rõ và được duyệt, không dùng coercion chung cho request mới.

Khi triển khai: kiểm save/check/submit/regrade dùng cùng contract; [0,3] và [3,0] đúng, thiếu/thừa option sai; duplicate/out-of-range/boolean/string được xử lý đúng quyết định API. Kiểm cả câu single/text/essay để tránh ảnh hưởng chấm hiện có.
