# B3: event lệch thứ tự và gate chunk phiên bản

Đã review RAG26 với RAG33 và phần CDC dùng chung, rồi bổ sung đúng khoảng thiếu trong [bài ingest](library/ingestion-acl-freshness.md). Không viết lại bài CDC tổng quan hoặc thuật toán SQL của data-eng. Phần mới dùng Python list/tuple/dict ở B3, không yêu cầu SQL trước bậc B4; chỉ đọc đoạn tombstone/version của [lab CDC](../data-eng/library/b3-cdc-replay-lab.md).

Thêm một lesson rag-version-replay trước document-freshness và rag-data-checkpoint; giữ nguyên 77 lesson cũ, hiện 78 path lesson. Library vẫn 41 bài, learn vẫn 30. Bài ingest tăng 40→55 phút do thêm 15 phút đọc, được chia phần B3/B6 rõ; lesson mới 25 phút gồm đọc/giải thích, thực hành thêm 25–40 phút ước lượng. Không cộng 15 phút đọc lần nữa vào 25 phút path và chưa đối soát toàn quỹ giờ track.

## Hợp đồng đã dạy và kiểm

Nguồn refund có v1 upsert r1, v2 upsert r2, v3 delete. Nhận 3→1→2→3 giữ latest v3/deleted; hai upsert cũ stale, lần delete cuối replay. Gate đọc manifest không phục vụ chunk cũ dù index vật lý vẫn còn r1/r2. Cùng source/version khác payload là conflict; không dùng thời gian nhận làm tie-break.

Chạy lại cả ba khối Python hiển thị: hai khối cũ giữ nguyên từng byte; một khối mới. Native kiểm 42 chuỗi giao nhận gồm hoán vị/replay, năm xung đột payload, bảy event sai và gate live/unknown/owner/version/chunk không khớp. Native còn tái dùng trực tiếp code b3_cdc.py của data-eng với sáu hoán vị update/update/delete cùng key trên SQLite trong bộ nhớ. Các file data-eng và fixture chỉ đọc, giữ SHA, không chỉnh sửa.

Hai oracle cùng kiểm thứ tự phiên bản; native CDC không chứng minh RAG vector store/cache đã được cập nhật. State Python chỉ là bản sao trong bộ nhớ, không có durability, concurrent writer hoặc transaction production. Version phải đến từ nguồn tin cậy; giữ tombstone không chứng minh xóa vật lý, không thay ACL, và không cho phép tự phục hồi dữ liệu bị xóa theo quyền riêng tư.

## Một nháp cần duyệt

RAG26 hiện tại “Tombstone biểu diễn gì?” được đề nghị thay bằng ca suy trạng thái/gate. Giữ RAG33 làm câu nền về thay đổi/xóa nguồn.

| Hiện tại | Đề nghị | Trạng thái |
|---|---|---|
| ID s_7fd93ef96f9c0da9 | s_5c135c9508275d93 | Chưa áp dụng |
| Difficulty 1 | Difficulty 2 | Đề xuất riêng, chưa duyệt hoặc đổi dữ liệu đang dùng |

[Draft06](question-kernel-replacement-drafts-06.json) khác nguồn ID/hash, source deletion chung và Graph25 upsert/cardinality dự kiến. LLMOps11 vẫn cần bài operation-set add/update/delete theo manifest, không được tái dùng oracle nhận 3→1→2→3 rồi gọi là kỹ năng khác. Chưa chứng minh toàn bộ ngân hàng hết trùng.

[Map16](question-draft-assessment-map-16.md) có 82 nháp chưa áp dụng, một hàng mới trước rag-data-checkpoint; ba graph vẫn tùy chọn. Map chưa lọc scope ở runtime. [Catalog07](question-kernel-draft-progress-07.json) ghi 11 target kernel đã viết/dạy, 27 chưa viết. Không suy đây là toàn bộ công việc còn lại của goal.

## Render và kiểm tra

Sáu lượt render bài đọc, ba lượt Focus, một viewport phần mới, sáu lượt câu nháp; 10 probes qua hàm grade/normalize thực của Worker. UI fixture chặn API, không kiểm Worker route/auth/D1 hoặc gọi model. Đã xem ảnh mobile phần mới, Focus và câu; chưa nghiệm thu toàn diện thiết bị thật/accessibility hoặc mọi vùng bấm. Không đổi sơ đồ learn.

validate và content:check đạt. Chain phase23 kiểm 91 source file, giữ ID/full payload của 350 câu, 324 thẻ và 81 nháp trước; giữ các receipt/helper cũ. Không seed/deploy. Chưa nghiệm thu toàn track, còn quyết định stem/thẻ cũ đang chờ duyệt.
