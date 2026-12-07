# Chốt hai cặp scope sau khi đã profile đủ350 câu

Theo tiêu chí không chỉ đổi bối cảnh để tạo câu mới, đề nghị thay **SQL31 vàAgents28**, giữ canonical **LLM25 vàLLM27**. Đây là chốt lại hai cặp từng ghi scope-review, **không cộng thêm profile hoặc cặp mới**. Tổng vẫn350 profile/327 cặp được ghi riêng;không có scope link đang mở trong ledger này.

| Cặp | Quyết định | Vì sao | Hướng bài thay, chưa viết nháp |
|---|---|---|---|
| SQL31 / LLM25 | GiữLLM25, đề nghị thaySQL31 | SQL31 chưa cho query/result để chấm lỗi join/metric, vẫn chỉ hỏi syntax pass chưa đủ correctness | SQLite type-affinity với mãTEXT và parameter/CAST, expected IDs cụ thể |
| Agents28 / LLM27 | GiữLLM27, đề nghị thayAgents28 | Khai báoMCP khác typehintPython nhưng thao tác được chấm vẫn chỉ cần kiểm runtime;chưa có request/schema oracle riêng | JSON Schema oneOf có hai nhánh cùng khớp, đếm branch và kiểm servervalidator |

Đây là đánh giá sự lặp của **câu hỏi hiện có**, không nói cú pháp SQL và JSON schema giống nhau hoặc MCP schema chỉ là Python annotation. Những kỹ thuật đó có ngữ nghĩa riêng; bài thay cần buộc người học áp dụng ngữ nghĩa ấy với đầu vào/đầu ra cụ thể. Hai hướng mới còn phải đối chiếu toàn bộ projection và bổ sung bài chuẩn bị trước khi dùng để chấm.

Tổng **38 target mới ngoài71 đề đã viết**. 38 mục mới chưa có đầy đủ stem/options/answer/explanation và proposedID;không gọi chúng là38 đề đã hoàn thiện. Nếu tất cả sau này được viết/duyệt thì có109 vị trí thay, nhưng hiện chỉ71 nháp đầy đủ. Không coi số mục tiêu tăng là ID đã đổi.

[Receipt](practice/runtime-evidence/question-projected-scope-review-01/review.json) và [payload đối chiếu](practice/runtime-evidence/question-projected-scope-review-01/manual-adjudications.json) giữ SHA và hàng scope cũ từ các đợt04/06. Không viết đè các verdict scope cũ. Lần chốt này có hai sự kiện rereview,không tăng327 unique pairs.

Chỉ sửa báo cáo và ledger;không sửa YAML,71 đề xuất,bài giảng hoặc ID. `validate`/`content:check` và Node ID check dùng lần kiểm cùng batchGraph08 trên đúng cùng nguồn/draft, có receipt hash đối chiếu. Không chạy lạiMCP/SQLite trong lô chốt ngữ nghĩa này;chưa khẳng định các mục tiêu bài thay đã được kiểm chứng thực hành. Không seed/deploy.

Full-pair acceptance,full-track completion vàfully-duplicate-free vẫn false. Việc tiếp theo là thiết kế, viết và kiểm chứng các bài thay theo nhóm kỹ năng, rồi đưa bảng old→new để duyệt trước áp dụng.
