# B3: độ phủ nguồn và điều kiện của claim

Đã review rồi bổ sung một [bài đọc riêng](library/evidence-units-and-conditions.md), chia hai phiên: đếm nguồn khi nhiều chunk trùng nguồn, và kiểm claim có giữ đủ điều kiện/ngoại lệ. Bài retrieval và rubric hiện có đã dài; không chép lại toàn bộ bài hoặc tiếp tục dồn hai kỹ năng vào đó.

Trong `path.yaml`, thêm `rag-source-coverage` và `rag-claim-conditions` trước `rag-eval-failures` và `rag-checkpoint`, mỗi lesson 25 phút. Giữ nguyên đối tượng dữ liệu và thứ tự tương đối của 71 lesson cũ, chapter/mốc cũ, 38 bài library cũ và 30 bài learn. Hiện 73 lesson và 39 library. Formal path tăng 50 phút học; bài đọc 35 phút nằm trong hai phiên này, không cộng trùng. Thực hành ngoài giờ học ước lượng thêm 35–50 phút; chưa phải số giờ người học đã đo và chưa đối soát lại toàn bộ quỹ giờ track.

## Nội dung và ví dụ

- Đơn vị nguồn là ID kèm phiên bản. Fixture có bốn nguồn gold; top-5 chunk thuộc ba nguồn, chỉ hai nguồn gold. Source recall = 2/4, source precision = 2/3, tỷ lệ lượt chunk thuộc nguồn gold = 4/5, hit = 1. Tỷ lệ cuối không phải chunk precision khi chưa có nhãn relevance từng chunk. Lặp chunk không tăng độ phủ.
- Chính sách giả lập S-17 rev2 chỉ cho hoàn phí vận chuyển với đơn standard, trễ hơn năm ngày làm việc và có yêu cầu hoàn; đơn custom bị loại. Ba claim bỏ điều kiện yêu cầu, mở rộng sang custom hoặc đổi `>5` thành `>=5` đều có phản ví dụ. Đủ điều kiện không có nghĩa đã thanh toán hoặc hoàn trong 48 giờ.
- Python thuần dùng `Fraction`, tập hợp và tích Descartes. Kiểm 44 tổ hợp hữu hạn theo predicate đã ánh xạ thủ công; không tuyên bố tự hiểu văn bản, đánh giá faithfulness tổng quát hoặc kiểm chính sách thật.

## Hai đề thay thế chưa áp dụng

| Câu | Giữ câu nền | ID đang dùng → ID đề nghị | Kỹ năng mới |
|---|---|---|---|
| RAG37 | RAG27 | `s_ece2d43808d00a51` → `s_61603ffe975edaab` | Tính source recall và tập nguồn thiếu khi chunk trùng nguồn |
| RAG28 | RAG8 | `s_d04f6ebce2ae449b` → `s_5e94070774a4841f` | Chọn claim giữ đủ điều kiện và ngoại lệ bằng phản ví dụ |

Payload đầy đủ ở [draft 03](question-kernel-replacement-drafts-03.json). RAG37 khác câu nhận diện hit; RAG28 khác câu gọi tên faithfulness, RAG45 kiểm Unicode span, Safety20 kiểm byte UTF-8, RAG46 kiểm ANN và RAG49 packing. Đây là review phân biệt kỹ năng đã nêu, không phải chứng minh toàn ngân hàng hết trùng ý.

[Map13](question-draft-assessment-map-13.md) ánh xạ 77 nháp, gồm hai bài chuẩn bị mới trước `rag-checkpoint`; ba mục graph vẫn tùy chọn. Map chưa được dùng để lọc câu ở runtime. [Catalog04](question-kernel-draft-progress-04.json) có sáu target kernel đã viết/dạy, còn 32 target chưa viết. Cả 77 nháp chưa áp dụng hoặc được duyệt thay stem; bộ 350 câu và 324 thẻ đang dùng giữ nguyên.

## Kiểm chứng và giới hạn

Bằng chứng cuối ở [phase02](practice/runtime-evidence/kernel-rag-evidence-review-02/native.json): chạy hai khối code hiển thị, 4.686 ca metric, năm input metric sai, 44 tổ hợp claim, số phản ví dụ A/B/C/D là 0/5/5/1; phạm vi claim rỗng bị từ chối. So sánh full payload/ID của 350 câu, 324 thẻ và SHA của 75 nháp trước.

Render lại bài đọc sáu lượt (mobile, landscape, desktop × sáng/tối), hai hướng dẫn Focus sáu lượt, thêm hai viewport phần ví dụ. Fixture API chỉ đọc và được chặn; không có ghi D1 hoặc gọi model. Đã xem ảnh mobile phần ví dụ và Focus. Không có sơ đồ Mermaid mới trong bài.

Hai đề nháp không đổi sau bản đầu: tái dùng bằng chứng 20 phép chấm của hàm Worker thật và 12 lượt UI từ `kernel-rag-evidence-review-01`, kiểm lại SHA payload/Worker/UI/ảnh; **không tuyên bố chạy lại** các lượt này. Không kiểm Worker HTTP/auth/D1. Ảnh câu hỏi mobile cho thấy launcher chat che một phần feedback; chưa nghiệm thu mọi vùng bấm hoặc accessibility.

Bản đầu ghi nhầm “bốn mẫu số” trong tự kiểm; bản cuối sửa thành “ba mẫu số đã đặt tên và điều kiện hit của một query”. Không đổi code/câu hỏi. Giữ nguyên bản trước và bằng chứng cũ, đánh dấu superseded; native và render bản cuối gắn SHA mới. Reader chain v2 xử lý schema thực tế của phase19 và việc thêm bài/path của phase20; không sửa các receipt/helper đã đóng băng.

`npm run validate` và `npm run content:check` đạt. Không seed, deploy hoặc thay ID đang dùng. Chưa nghiệm thu toàn track; quyết định 23 thẻ cũ và các stem vẫn chờ duyệt.
