# Bản phát hành thẻ agent/MCP và LLMOps

Phát hành 77 bản sửa thẻ hiện có: 45 thẻ trong `ai-agents-mcp-graph` và 32 thẻ trong `ai-career-llmops`. Chỉ sửa `back` và `example`, làm rõ ranh giới đề xuất/thực thi tool, quyền truy cập, xử lý lỗi, đánh giá và chi phí. Báo cáo JSON đi kèm ghi nội dung trước/sau, lý do và danh sách thẻ loại khỏi phạm vi.

Mốc so sánh: `32973991c9058d872a97ca8608405f4c280d544d`. Đối chiếu 706 file nội dung, 3.734 thẻ và 1.552 câu hỏi: không thêm/xóa/đổi ID, front, deck, thứ tự, reading hoặc tags; không đổi câu hỏi hay manifest. Không thêm bài hoặc ảnh QA. Các thẻ thuộc migration 23 ID, các quan hệ trùng ý hoặc cần tách phạm vi đã được ghi nhận đều bị loại khỏi bản sửa này. Đây không phải nghiệm thu toàn track hay tuyên bố toàn bộ nội dung đã hết trùng.

Kiểm tra tại worktree phát hành:

- `node tests/ops-card-release.mjs`: kiểm phạm vi và mọi ID cũ/mới; báo cáo SHA-256 của hai deck phát hành.
- `npm run validate`, `npm run content:check`, `npm run typecheck`, `python tests/question-retirement.py`, `npm run build`: đạt.
- `node tests/card-release.mjs --generate-seed`: chạy bộ sinh SQL hiện hành, không gọi Wrangler hay ghi D1.
- `python tests/seed-ops-card-release.py <private-backup.sql>`: seed trên bản sao SQLite từ export production mới; chỉ 77 thẻ thay đổi back/example, không đổi ID, không lỗi khóa ngoại và không đổi dữ liệu người dùng/lịch sử ôn. Bộ seed hiện hành đồng thời làm mới timestamp của 252 bài và 32 concept; nội dung các bảng này không đổi. Backup không đưa vào Git.

Bằng chứng review trước phát hành: mỗi thẻ có ba lượt render React fixture (desktop/mobile/dark), tổng 231 lượt tương ứng phạm vi này. JSON lưu hash của các receipt gốc. MCP đã chạy thật tại máy cục bộ; OTel dùng SDK thật với dữ liệu và thời gian giả lập. Không suy diễn thành kiểm chứng OAuth, collector production, chất lượng model, giá provider hay bảo đảm exactly-once phân tán. Các receipt này là bằng chứng lịch sử, không phải một lần render production mới.

Push `main` chạy workflow hiện hành: checks → migrate D1 → seed → deploy khi có Cloudflare token. Người dùng đã yêu cầu commit, push và deploy phần hoàn thiện. Nội dung đang review ở worktree chính được giữ lại ngoài commit.
