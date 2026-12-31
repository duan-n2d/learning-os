# Đề xuất assessment-map phiên bản 03: 42 nháp

[Map JSON hiện hành](question-draft-assessment-map-03.json) giữ 35 hàng từ phiên bản 02 và thêm bảy đề SQL. Source hash lấy theo hai bài SQL vừa bổ sung; bản 29/35 hàng và receipt cũ giữ nguyên để đối chiếu, không cập nhật hash lịch sử cho source mới.

| Câu SQL | Section phải đọc/làm trong bài | Lesson trước mốc | Checkpoint sớm nhất |
|---|---|---|---|
| #37 | SQL lab: cast trước/sau integer division, zero/NULL policy | sql-preparation, semantic-layer-preparation | sql-apps-checkpoint |
| #34 | SQL minimum: WAL/deferred BEGIN/first read; count/list snapshot | sql-preparation, sql-execution-evaluation | sql-apps-checkpoint |
| #24 | SQL lab: WHERE/HAVING và cấp của predicate | sql-preparation, semantic-layer-preparation | sql-apps-checkpoint |
| #33 | SQL lab: row-count, key-count, nullable attribute | sql-preparation, semantic-layer-preparation | sql-apps-checkpoint |
| #40 | SQL lab: raw TEXT order, instant, offset, tie/invalid policy | sql-preparation, sql-execution-evaluation | sql-apps-checkpoint |
| #14 | SQL lab: literal LIKE prefix sau parameter binding | sql-preparation, sql-execution-evaluation | sql-apps-checkpoint |
| #19 | SQL lab: global/correlated EXISTS và cardinality | sql-preparation, semantic-layer-preparation | sql-apps-checkpoint |

Phần chuẩn bị được kiểm trong [review SQL lô 02](cross-bank-sql-prerequisite-review-02.md). Chia bài dài theo lượt đọc và tự chạy riêng; không coi mở một bài là đủ evidence thành thạo. Giữ ba câu graph ở mốc tùy chọn và không tính qua bậc bắt buộc. Vị trí 35 hàng trước không đổi.

Đây là proposal **42 hàng, chưa phải bản đồ nghiệm thu toàn 350 câu**. Tất cả stem/ID mới chưa áp dụng; app chưa cưỡng chế chapter/prerequisite hoặc registry checkpoint. Đề xuất code server vẫn ở báo cáo trước, chưa thêm field YAML/API/UI. Nếu pool mốc thiếu câu hợp lệ, không dùng domain random để bù câu tương lai hoặc graph.

Đối chiếu đủ 42 old→proposed ID với receipt, lesson tồn tại/đứng trước checkpoint, domain khớp, source hash và ba hàng optional. Điều đó không chứng minh hiệu chuẩn difficulty, hết trùng ý hoặc người học đã làm được. Thiếu hai câu khó trong projection SQL và 29 target chưa có đề tiếp tục được theo dõi riêng.
