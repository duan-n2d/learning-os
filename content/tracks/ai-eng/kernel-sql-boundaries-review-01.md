# B4: query plan và tenant trước aggregate

Đã review hai target SQL còn thiếu và thêm [bài thực hành riêng](library/sql-plans-and-tenant-boundaries.md), chia hai phiên: đọc index terms, rồi kiểm phạm vi tenant trước SUM. Không chép lại bài RAG ACL, bài authorizer hoặc lab grain.

Thêm sql-plan-range và sql-tenant-aggregate, mỗi lesson 25 phút, trước sql-execution-evaluation/sql-apps-checkpoint. Giữ nguyên 75 lesson cũ, thứ tự tương đối và các mốc; hiện 77 path lesson, 41 library, 30 learn. Tổng đọc mới 40 phút nằm trong 50 phút focus, thực hành ngoài giờ học ước lượng 45–65 phút; chưa đo người học hoặc đối soát lại toàn quỹ giờ track.

## Ví dụ và bằng chứng thực thi

Fixture 20.000 sales chia hai tenant, 100 ngày/tenant, 100 dòng/ngày. Query ngày dùng substr và query khoảng nửa mở trả cùng SUM=100; plan đầu chỉ dùng tenant, plan sau dùng cả tenant/range trên index (tenant,created_at). SQLite local 3.50.4 ghi 60.220 và 527 progress callbacks. Đây là công việc VM theo hook interval 1, không phải số hàng, milliseconds, bytes I/O hoặc cam kết production. Không suy mọi SEARCH đều chọn đủ predicate hoặc mọi hàm trên cột đều luôn chậm.

Native chạy hai khối Python hiển thị và 204 cặp query theo tenant/ngày, gồm ngày ngoài tập; kiểm bỏ index. Có 48 tổ hợp subject/request: ba được phép với tổng alpha=30, beta=900, gamma=0; 45 bị từ chối trước bất kỳ SQL nào. Sửa/xóa amount của beta không làm alpha đổi; thu hồi active của ana chặn request tiếp theo. Chưa kiểm race thu hồi giữa transaction.

Lần kiểm đầu thất bại ở bước đọc plan sau DROP INDEX: EXPLAIN dùng lại prepared statement đã cache vẫn in tên index cũ. [Bằng chứng lần đầu](practice/runtime-evidence/kernel-sql-boundaries-review-01/native-attempt-01.json) giữ nguyên, cùng bản bài trước sửa. Chuẩn bị SQL mới cho plan SCAN; bản cuối tắt cache của Python cho lab plan bằng cached_statements=0. Không sửa expected semantics hoặc che thất bại bằng receipt mới ghi đè.

Nguồn chính thức đã đọc/HTTP 200: [SQLite EXPLAIN QUERY PLAN](https://www.sqlite.org/eqp.html), [optimizer](https://www.sqlite.org/optoverview.html), [SELECT processing](https://www.sqlite.org/lang_select.html), [Python sqlite3.connect](https://docs.python.org/3/library/sqlite3.html#sqlite3.connect). Bài giới hạn timestamp TEXT đồng nhất UTC và endpoint template cố định. Subject/policy chỉ mô phỏng ranh giới server; không phải middleware auth/RLS/cache hoặc runner SQL tự do đã được nghiệm thu.

## Hai nháp chưa áp dụng

| Câu thay | Câu giữ | ID hiện tại → đề nghị | Kỹ năng mới |
|---|---|---|---|
| Text-to-SQL16 | Text-to-SQL6 | s_65a1b886a2053769 → s_a47deab5590fb82f | Đọc index terms để chọn range giữ cùng kết quả |
| Text-to-SQL20 | RAG6 | s_73391ff325f05140 → s_9e357ab518eae940 | Tính aggregate theo tenant và kiểm deny trước query |

[Draft05](question-kernel-replacement-drafts-05.json) giữ difficulty 2 của hai câu cũ. SQL16 khác nhận diện LIMIT/EXPLAIN; SQL20 khác gọi tên lớp kiểm quyền, cache key hoặc action/object capability dự kiến ở Safety15/Agents22. Hai target đó vẫn cần thiết kế oracle riêng, không tái dùng phép tính SUM này. Không khẳng định toàn ngân hàng đã hết trùng ý.

[Map15](question-draft-assessment-map-15.md) có 81 nháp chưa áp dụng, ba graph tùy chọn, hai hàng mới trước sql-apps-checkpoint. Map chưa lọc chapter ở runtime. [Catalog06](question-kernel-draft-progress-06.json) ghi 10 target kernel đã viết/dạy, còn 28 chưa viết. Bốn target kernel Text-to-SQL đã có nháp và bài chuẩn bị qua hai lô; điều này không phải nghiệm thu toàn track hoặc duyệt thay ID.

## Render, ID và giới hạn

Render mới sáu lượt bài đọc, sáu lượt Focus, hai viewport đầu phần và 12 lượt câu nháp trên các cấu hình đã ghi. Chạy 20 probes qua hàm grade/normalize thực của Worker. HTTP UI là fixture chặn API; không kiểm Worker route/auth/D1 hoặc gọi model. Đã xem ảnh mobile bài/Focus/câu; chưa nghiệm thu thiết bị vật lý, accessibility hoặc mọi vùng bấm. Bài không thêm Mermaid.

Giữ nguyên 79 nháp trước, full payload/ID của 350 câu đang dùng, 324 thẻ, 40 library cũ và 30 learn. Chain phase22 kiểm toàn bộ 91 source file; không sửa receipt/helper đã đóng băng. validate/content:check đạt. Không seed/deploy; chưa nghiệm thu toàn track, 23 trường hợp thẻ cũ vẫn chờ quyết định.
