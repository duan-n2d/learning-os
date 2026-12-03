# Câu hỏi trùng ý: thay thế đã được duyệt và áp dụng

Người dùng duyệt thay một câu mỗi cặp, ghi old→new và không seed. Đã sửa file nguồn,
giữ câu đối chiếu còn lại, type và difficulty; không ghi DB hoặc lịch sử attempts.
Các stem mới được viết rõ khoảng trắng/câu chữ; bảng dưới là ID thực tính từ nội dung
cuối, thay cho ID dự kiến trong bản đề xuất trước. Không coi đây là migration DB đã chạy.

| Domain | ID cũ | ID mới | Câu giữ nguyên | Lý do |
|---|---|---|---|---|
| reading | `s_6cc84391f1dce750` | `s_1bbabd25217010db` | `s_39ae0b0a6a8b7ff6` | Thay câu waggle duration→distance trùng ý bằng đọc và nhận diện bằng chứng còn thiếu. |

## s_6cc84391f1dce750 → s_1bbabd25217010db

Cũ: Honey bees communicate the location of food through a movement known as the waggle dance. The angle of the dance relative to the vertical indicates the direction of the food in relation to the sun, while the length of the waggle shows how far away it is.

According to the passage, what does the length of the waggle show?

Mới: The study group replaced printed notices with emails to reduce printing. The writer reports this change but gives no figures for paper use.

What evidence would be needed to support the claim that paper use fell by half?

Giữ type single, difficulty 1.

Manifest máy đọc: practice/runtime-evidence/approved-question-migrations.json.
Script kiểm chỉ cho phép mất các old ID đúng trong manifest; mọi ID thẻ/lesson/
library/learn khác phải giữ. ID câu giữ lại và ID thay thế mới đều được kiểm tồn tại.
Khi seed sau này cần xử lý bản ghi cũ/lịch sử theo quyết định riêng; đợt này chưa seed.
Exact-match 0 không chứng minh mọi nội dung tương tự đều đã được loại bỏ.
