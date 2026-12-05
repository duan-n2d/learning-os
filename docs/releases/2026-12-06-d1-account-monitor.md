# Cảnh báo D1 toàn tài khoản

Đã deploy bản code schema 0014 từ commit `0bf1957`, Worker version `cbae78a5-043f-482d-aabf-b0350dc05d5b`. Health 200; endpoint usage yêu cầu đăng nhập; JS/CSS production khớp build. Không chạy migration hoặc seed trong đợt phát hành này.

40 nhóm kiểm thử, typecheck, build, dry-run và replay seed đạt. UI dùng API fixture kiểm ở 390/1440 px: cảnh báo 95,1%, mẫu cũ được đánh dấu và lỗi chưa biết không biến thành 0%; không có thao tác ghi. Replay seed nguyên trạng hiện đạt 0 thay đổi SQLite, kể cả quan hệ seed; đây chưa phải phép đo rows_written có index của Cloudflare.

Chờ operator cấu hình `CF_D1_ANALYTICS_TOKEN` có quyền Analytics Read để nghiệm thu số liệu thật trên server. Người dùng đã nhận cấu hình token riêng; không đưa credential OAuth trên máy lên Worker.

Graph, AI admission và scoped assessments chưa live trong bản này. Migration graph trước đó bị daily D1 cap từ chối; không tự lặp migration hoặc seed để thử quota. Main có các phần tiếp theo nhưng phải kiểm migration và phát hành riêng sau khi D1 phục hồi.
