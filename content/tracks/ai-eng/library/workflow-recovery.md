---
title: Workflow, agent và phục hồi tác vụ
summary: Dùng workflow xác định khi các bước và nhánh nghiệp vụ đã biết. Agent chỉ đáng thêm khi cần chọn hành động
  linh hoạt mà workflow đơn giản không đáp ứng đủ. So trên cùng tập tác vụ, không dựa vào việc hệ nhiều vai trông
  thông minh hơn. Một hệ agent đạt thêm một phần trăm chất lượng nhưng tốn tám lần chi phí và vượt độ trễ yêu cầu
  có thể là lựa chọn kém cho ứng dụng hiện tại.
category: Chiến lược
level: advanced
minutes: 10
order: 50
concepts:
- ai/agents
- ai/mcp
- ai/tool-calling
tags:
- b5
---

# Workflow, agent và phục hồi tác vụ

Dùng workflow xác định khi các bước và nhánh nghiệp vụ đã biết. Agent chỉ đáng thêm khi cần chọn hành động linh hoạt mà workflow đơn giản không đáp ứng đủ. So trên cùng tập tác vụ, không dựa vào việc hệ nhiều vai trông thông minh hơn. Một hệ agent đạt thêm một phần trăm chất lượng nhưng tốn tám lần chi phí và vượt độ trễ yêu cầu có thể là lựa chọn kém cho ứng dụng hiện tại.

## State không chỉ là lịch sử chat
Lưu task_id, bước đã hoàn thành, kết quả tool, trạng thái cuối và version schema ngoài context. Context có thể bị cắt hoặc tóm tắt. Một câu model nói 'đã lưu file' không chứng minh file tồn tại; trạng thái done chỉ được ghi sau khi đầu ra đã được xác nhận theo hợp đồng. Không dùng memory làm nơi cấp quyền: session và policy backend phải được kiểm lại mỗi call.

## Retry và khoảng không chắc chắn
Giả sử tool gửi một tác vụ có side effect, trả thành công rồi tiến trình crash trước khi lưu checkpoint. Khi phục hồi, không biết call đã xảy ra nếu chỉ nhìn state cũ. Cần idempotency hoặc reconciliation để kiểm và tránh gửi lại bằng khóa mới. “Resume without repeating the action.” (Tiếp tục mà không lặp hành động.) là invariant phải thử bằng fixture crash ở nhiều vị trí, không chỉ happy path.

## Ngân sách toàn tác vụ
Bài B5 giới hạn tối đa sáu attempt tool, tính cả retry, lỗi và call song song. Một batch mười call không được đếm thành một. Nếu có agent con, ngân sách phải chia sẻ và backend từ chối vượt giới hạn. Deadline tổng cũng cần độc lập với timeout mỗi call. Khi hết ngân sách, trả trạng thái chưa hoàn thành có lý do, không tự điền output kỳ vọng để tính thành công.

## Kiểm hợp đồng và MCP
Schema mô tả tool chưa thay validation runtime. Server cần kiểm input, quyền, số dòng và kích thước phản hồi. Tách lỗi giao thức, lỗi thực thi và kết quả nghiệp vụ như không tìm thấy đơn. Trong bài MCP, dùng phiên bản tài liệu đã xác minh và chạy contract test client/server; không đóng cứng một tên endpoint hoặc version từ trí nhớ. Framework chỉ là phương án tham khảo, không cần để hiểu vòng lặp.

## Thực hành so sánh
Bọc RAG và SQL B4 thành tool chỉ đọc. Chạy workflow trước, rồi agent trên 20 tác vụ giữ riêng. Lưu đúng/sai đầu cuối, số call, latency, lỗi quyền và trạng thái kết thúc. Chạy thêm năm ca lỗi: timeout, tool bị cấm, input sai, crash sau lưu kết quả và hết budget; kiểm thêm rate limit/result quá lớn ngoài bộ năm ca chuẩn. Đọc ca agent kém workflow để quyết định route riêng thay dùng agent cho mọi câu.

## Timeline để tự kiểm phục hồi
Ghi intent c1, chạy tool, lưu result c1 rồi mới ghi completed. Thử crash ở từng ranh giới và ghi số execution trước/sau resume. Nếu result đã bền, dùng lại kết quả; nếu chỉ biết intent, phải đối soát ở đích hoặc dùng idempotency được hỗ trợ. [Vòng tool Python](/library/ai-eng/tool-loop-worked-example) tách finished khỏi success nghiệp vụ và minh họa budget. State có version và task_id; không đọc state của task khác hoặc thay args mà vẫn nhận cache của call_id cũ.

## Khi nào KHÔNG nên dùng
Không cần multi-agent chỉ để chia một chuỗi ba bước cố định. Không dùng handoff để bỏ qua việc mô tả state và quyền. Giữ [MCP và agent](/library/ai-eng/mcp-and-agents-cheatsheet) như bài tham khảo thuật ngữ; an toàn bắt buộc được học riêng ở [ranh giới thực thi](/library/ai-eng/injection-boundaries).
