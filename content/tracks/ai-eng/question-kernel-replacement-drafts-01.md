# Ba đề thay ở bậc nền tảng — chưa áp dụng

Nháp đầy đủ nằm trong [JSON](question-kernel-replacement-drafts-01.json). Ba đề giữ độ khó **2→2**, thay cách hỏi lặp bằng thao tác phải giải từ dữ liệu cụ thể. Câu live, ID, 71 nháp cũ và bài giảng không thay đổi. Nội dung cũ không bị kết luận sai sự thật; đề nghị thay vì trùng thao tác đã có ở câu canonical.

| Vị trí | Câu canonical giữ | Câu mới yêu cầu làm gì | Bài chuẩn bị cần bổ sung | Mốc sớm nhất đề nghị |
|---|---|---|---|---|
| Foundations36 | Foundations13 | Xử lý ba trạng thái pending/committed/absent theo ledger có thẩm quyền, trả lại đúng kết quả cũ và không tạo hiệu ứng thêm | Ledger, đặt chỗ nguyên tử, kết quả đã lưu, giới hạn khi hiệu ứng nằm ngoài transaction | python-api-checkpoint |
| Foundations43 | Foundations31 | Tính thành phần liên thông từ các liên kết trùng bắc cầu rồi chọn split không tách nhóm | Adjacency/BFS bằng Python, liên kết trùng qua nhiều ID, kiểm phủ đủ bản ghi | ml-evaluation-checkpoint |
| Foundations49 | Foundations31 | Tìm số fold lớn nhất khi từng fold phải có cả hai lớp và nhóm không được tách; đưa witness assignment | Số nhãn theo nhóm, cận số fold, cách phân nhóm làm chứng | ml-evaluation-checkpoint |

Các bài chuẩn bị tương ứng là `http-api-failures` và `baseline-and-metrics`. **Chưa đủ kiến thức đầu vào để đưa ba câu vào checkpoint thật.** Bản nháp không coi một lời giải trong câu hỏi là thay thế cho bài giảng.

## Tính khác biệt so với các câu gần nhất

- Foundations36 không chỉ nhận “dùng lại key” như13 hoặc “202 chưa hoàn tất” như40. Phải đối chiếu ba trạng thái có thẩm quyền với ba hành động khác nhau. Không dùng ledger giả này để tuyên bố mọi API có idempotency, retention vô hạn hay exactly-once cho hiệu ứng ngoài transaction.
- Foundations43 không chỉ group theo một khóa có sẵn. Liên kết e1–e2 và e2–e3 tạo ràng buộc e1/e3 dù chúng có customer ID khác nhau. Bài không yêu cầu Neo4j, Cypher hoặc GraphRAG; tính bắc cầu phục vụ chia dữ liệu ML ở bậc nền tảng.
- Foundations49 không chỉ giới hạn số folds bởi tổng số nhóm. Chỉ hai nhóm chứa nhãn dương nên ba fold không khả thi, dù có41 bản ghi dương. Hai fold mẫu chứng minh cận2 đạt được. Không suy ra thuật toán chia cụ thể tự tìm đúng hoặc kết quả eval đã tổng quát tốt.

## Thực hành và kiểm giao diện

[Native receipt](practice/runtime-evidence/question-kernel-replacement-drafts-01/native.json) ghi22 kiểm tra biên. SQLite in-memory chạy reserve/replay/payload conflict và rollback hiệu ứng trong cùng transaction. Python tính các component, kiểm split, kiểm cách chia làm chứng và vét đủ243 phép gán năm nhóm vào ba folds. Đây không phải thực thi email/HTTP, kiểm ML model hay đo năng lực người học.

Worker grading dùng đúng thân hàm `grade`/`normalize` của app với30 probe, không gọi HTTP/auth/D1 thật. UI dùng màn Exam thật với API fixture ở ba kích thước và hai theme,18 presentations; kiểm stem/options/feedback, không ghi DB hay gọi model. Ảnh mobile cần đọc trực tiếp để ghi giới hạn chat bubble/khả năng quan sát, không suy mọi pixel đạt từ DOM assertion.

Các lần nháp ban đầu được giữ trong thư mục evidence có hậu tố `initial`, `before-checkpoint-fix`, `before-spacing`. Bản hiện tại đã sửa đường dẫn checkpoint thành ID có thật và sửa câu chữ tiếng Việt; không đổi ID live. Chỉ ID đề xuất thay đổi theo stem nháp mới, được ghi ở bảng dưới. Các receipt cũ không bị viết đè để biến lần kiểm trước thành lần kiểm bản mới.

Đã đọc trực tiếp ba ảnh mobile của bản cuối: stem/options có xuống dòng, không tràn ngang; **chat bubble che một phần feedback câu3 ở vị trí chụp**. DOM và phép chấm đạt không đồng nghĩa mọi dòng luôn đọc được mà không cuộn. Chưa nghiệm thu toàn bộ tương tác, physical device hoặc assistive technology.

## Đề xuất code riêng

Đưa nút Hỏi AI vào thanh công cụ của màn Exam thay launcher nổi đè lên feedback. Có thể tái dùng sự kiện `open-chat` hiện có. Đây chỉ là đề xuất; lô này không sửa app, CSS hoặc hành vi chat.

## ID đề nghị, chưa duyệt

<!-- ID table is generated from the final native receipt. -->

| Target | Old ID | Proposed ID | Difficulty |
|---|---|---|---|
| Foundations36 | s_0b25ef9a748a917c | s_9333034976087ede | 2 -> 2 |
| Foundations43 | s_aa1f73780901fe25 | s_2e2baa50bf3ea635 | 2 -> 2 |
| Foundations49 | s_d3e4d6103ef01866 | s_788f93ed7c681825 | 2 -> 2 |
