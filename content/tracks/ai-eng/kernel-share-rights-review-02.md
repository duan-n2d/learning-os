# B4: read và grant_read là hai action

Đã review Safety15 với RAG6, Safety12, SQL20 và các target Agents22/43, rồi thêm [bài ngắn riêng](library/read-versus-share-rights.md). Bài không viết lại RBAC/RLS/CLS của [data-eng](../data-eng/library/access-control-rbac-rls-cls.md); chỉ tái dùng phần ma trận và dạy state transition của thao tác cấp read.

Thêm một lesson read-and-share-policy trước phần PII/mốc safety. Hiện80 path lesson,43 library,30 learn; giữ nguyên79 lesson cũ và42 library cũ. Một phiên25 phút gồm20 phút đọc/5 phút tự giải thích, thực hành riêng25–40 phút ước lượng. Không cộng20 phút đọc thêm lần nữa vào25 phút path; chưa đối soát lại toàn quỹ giờ track.

## Hợp đồng và kiểm chứng

Policy giả tách read và grant_read, không owner/admin kế thừa. Ana read doc-A nhưng không cấp tiếp; Bao grant_read doc-A nhưng chưa có read. Bao cấp read cho Chi chỉ thêm read cho Chi, không copy grant_read hoặc tự thêm read cho Bao. Recipient khác tenant/không biết bị từ chối.

Chạy khối Python hiển thị,64 tổ hợp quyền actor/recipient và scope (56 deny,8 allow),45 lookup principal/object/action, snapshot thu hồi và giữ state cũ. Kiểm self-grant cho thấy Bao có thể chủ động cấp read cho chính mình theo policy này. Bài cuối nói rõ điều đó: tách action không tự tạo separation of duties hoặc bảo đảm người quản lý vĩnh viễn không đọc được dữ liệu.

Bản đầu chưa giải thích self-grant được giữ cùng native evidence ở phase01; bản cuối là phase02. Code và payload câu hỏi không đổi, chỉ thêm giải thích giới hạn; native được chạy lại, bằng chứng/identity proof cũ không ghi đè. Không có ACL provider/database/session thật hoặc kiểm race thu hồi; registry/snapshot Python chỉ là điểm nối mô phỏng policy server.

[OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) đã đọc/HTTP200, dùng cho nguyên tắc theo thao tác/tài nguyên, deny mặc định và kiểm từng request. Quy tắc grant_read của lab do tác giả định nghĩa, không gán thành hành vi mọi sản phẩm.

## Một nháp chưa áp dụng

| Câu | Giữ câu nền | ID hiện tại → đề nghị | Dạng/độ khó |
|---|---|---|---|
| Safety15 | RAG6 | s_753d0f537b5e2947 → s_01a525c8d4f0bb1e | Giữ single, difficulty2 |

[Draft08](question-kernel-replacement-drafts-08.json) hỏi quyền Chi/Bao sau request Ana thất bại rồi Bao thành công. Khác Safety12 giao capability từ nguồn, SQL20 aggregate theo tenant và RAG20 gate trước effect. Không dùng cùng oracle này cho Agents22 hoặc chuỗi repair Agents43 dự kiến; các target đó vẫn phải được thiết kế riêng. Chưa chứng minh toàn track hết trùng ý.

[Map18](question-draft-assessment-map-18.md) có84 nháp, hàng mới B4 trước safety-ethics-checkpoint; ba graph vẫn tùy chọn. Map chưa enforce chapter scope ở runtime. [Catalog09](question-kernel-draft-progress-09.json) ghi13 target kernel đã viết/dạy,25 chưa viết; các target kernel safety đã có nháp/bài chuẩn bị, chưa áp dụng hoặc duyệt stem.

## Render và giới hạn

Sáu lượt bài đọc, ba lượt Focus, một viewport phần đầu, sáu lượt câu nháp;10 probes qua hàm grade/normalize thực của Worker. Đã xem ảnh mobile bài/Focus/câu; UI fixture chặn API, không Worker HTTP/auth/D1 hoặc gọi model. Chưa nghiệm thu accessibility/thiết bị thật/mọi vùng bấm; launcher có thể che feedback như những lượt trước. Không thêm sơ đồ learn.

validate/content:check đạt. Chain phase25 kiểm93 source file, giữ full payload/ID của350 câu và324 thẻ,83 nháp trước, receipt/helper cũ. Không seed/deploy; chưa nghiệm thu toàn track hoặc giải quyết các quyết định thẻ/stem cũ.
