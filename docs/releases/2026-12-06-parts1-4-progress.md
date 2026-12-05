# Tiến độ parts 1–4

|Part|Đã kiểm|Còn để nghiệm thu|
|---|---|---|
|1 · Graph và AI admission|Backup bảng gốc được phục hồi riêng; migration 0015/0016 chạy trên bản sao|Lần migration production gần nhất bị Cloudflare 7500 daily rows_written cap từ chối. Chưa phát hành code cần schema mới; kiểm ledger/backup lại sau phục hồi|
|2 · D1|Cảnh báo account-wide đã live ở version `cbae78a5-043f-482d-aabf-b0350dc05d5b`; endpoint bảo vệ xác thực, assets khớp build. Seed diff đạt 0 mutation SQLite ở replay nguyên trạng, gồm quan hệ|Người dùng nhận cấu hình token Analytics Read riêng; lần kiểm secret gần nhất chưa có. Chưa nghiệm thu endpoint với credential server. Không có email/push alert|
|3 · Đề mốc và tháng|65 nhóm kiểm thử Worker/SQLite đạt. UI admission ở mobile/desktop, sáng/tối đạt: chặn bài chưa học, chưa phát hành, thiếu câu; chỉ gửi scope khi sẵn sàng. Đề scoped giữ snapshot câu và điểm tháng tách bậc|Migration 0017 và code chưa live. Catalog có ID/bài chưa phát hành nên API cố ý chặn; cần đồng bộ prerequisite cho 8 bài mới khi phát hành path. Không tự nghiệm thu sản phẩm dự án|
|4 · AI|Phương án B 23 thẻ có migration giữ ID, không gộp SRS; rehearsal giữ toàn bộ 51 card_state/84 review_log của backup. Thêm 8 bài chuẩn bị với 24 target, 48 assertion chạy đạt, gồm Neo4j riêng thật. Render 32 presentation bài và 32 guide đạt|Chưa migration/seed production thẻ. 109 nháp thay câu hỏi chờ duyệt old→new; chưa áp dụng vào YAML câu hỏi. Chưa nghiệm thu trùng ý toàn track hoặc phát hành bundle path|

109 đề xuất gồm 85 nháp trước và 24 nháp batch 10. Bản mô phỏng 350 câu không có stem/ID trùng chính xác; 1.096 probe dùng thân hàm chấm Worker hiện tại đạt. Review trùng ý bổ sung đã sửa O13/O17 để đo kỹ năng khác câu đang giữ. Kiểm exact-match và grading không thay cho nghiệm thu semantic toàn ngân hàng.

Kiểm bổ sung trên Wrangler/workerd + D1 local riêng, schema 0018, commit `0957c2a`: API chặn 409/422 mà không tạo exam; khi đủ điều kiện lấy đúng 20 câu và bỏ qua override count/domain/mode. Sau khi sửa stem/đáp án và deactivate toàn bộ câu nguồn, GET vẫn trả snapshot cũ; nộp 20 đáp án gốc đạt 20/20. Đây là fixture tổng hợp dưới ID catalog để kiểm runtime/SQL, không phải benchmark chất lượng giáo trình hay kiểm production. Receipt: `2026-12-06-assessment-native.json`.

Checkout sạch ở commit này chạy đạt validate, content:check, typecheck và build. Đã push các commit có phạm vi lên main và nhánh source của bản cảnh báo D1 đã live; không triển khai main cần schema mới khi migration còn vướng quota. Không gom toàn dirty worktree.

Các proof JSON mới được lưu riêng; không sửa lịch sử bằng chứng cũ. Ảnh render và SQL backup giữ ngoài Git. Những thay đổi DE/ZH/các track khác chưa nghiệm thu không được gom vào batch này; không seed toàn dirty worktree.
