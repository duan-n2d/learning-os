# Ưu tiên phát hành từng phần

Theo yêu cầu ngày2026-12-05, ưu tiên việc ảnh hưởng trực tiếp khả năng học và tính toàn vẹn dữ liệu trước khi bổ sung các câu nâng cao còn lại. Phát hành theo batch có nguồn và bằng chứng riêng, không gom toàn worktree.

## Đã đưa lên trước

Commit `9210e56` cập nhật hai bài nền tảng HTTP/baseline: ledger sau timeout, liên kết trùng bắc cầu, số fold khả thi và phần SQL tối thiểu trước code. Chỉ12 file gồm hai bài, test và biên nhận;không đưa ảnh QA, ngân hàng câu hỏi, deck, path hoặc track đang dở vào batch. CI/deploy đạt. Việc này không tuyên bố cả AI track đã nghiệm thu.

## Thứ tự tiếp theo

| Ưu tiên | Công việc | Điều kiện trước khi phát hành |
|---|---|---|
| P0 | Đối chiếu nguồn đã phát hành với local và bảo vệ lịch sử bài làm | Chốt3 legacy question ID chưa khớp và46 câu cùngID có thay options/answer/type;rà riêng migration thẻ đã ghi trước;không mặc định nguồn350 là baseline production |
| P1 | Sửa launcher chat che feedback trên mobile | Giữ cách mở trợ lý trong Exam,kiểm thao tác và feedback ở mobile/desktop;không chỉ kiểm DOM có chữ |
| P1 | Làm rõ test theo bậc/chapter và phần Graph tùy chọn | Chốt thiết kế và kiểm backend/UI;Map11 hiện là đề nghị,chưa có lọc runtime theo chapter |
| P2 | Hoàn thiện các phần gần nghiệm thu của EN/ZH/DE và sửa kiến thức ở các track chuyên môn | Tách bài đủ bằng chứng khỏi câu/thẻ chờ duyệt;giữ các quyết định HSK/chứng chỉ vàID ở phạm vi cần người dùng chốt |
| P3 | Viết35 target câu AI chưa có nháp,thêm bài chuẩn bị và thực hành theo bậc | Mỗi đề phải có thao tác mới,oracle rõ vàkhông lặp bộ hiện có;rồi duyệt trước áp dụng |
| Để sau | Chọn API miễn phí và mở rộng cá nhân hóa trợ lý AI | Giữ ghi chú hiện tại;chưa cấu hình key/provider hoặc thay fallback |

## Cơ sở cho P0

[Audit nguồn/ID](practice/runtime-evidence/published-question-source-id-audit-01.json) đối chiếu nhánh phát hành có86 câu seedAI với350 câu local. Có83 ID nguồn phát hành tìm được trong local và3 chưa khớp. Ba candidate theo cùng vị trí bank chỉ dùng để đọc đối chiếu, **không phải mapping đã duyệt**.

Cả86 ID phát hành vẫn có trong snapshot production trước release;kiểm sau release xác nhận toàn bộ ID không đổi. Khác biệt ở local không có nghĩa ba câu đã bị xóa khỏi production. Batch hai bài không sửa bất kỳ câu hỏi nào.

Có46 câu giữID nhưng sửa options/answer/type. Cần kiểm ý nghĩa câu trả lời lưu trước đây,không chỉ đếmID. `getExam` trong `worker/exam.ts` tải nội dung câu hỏi hiện tại theoID và ghép với response đã lưu. Đây là phát hiện từ đọc code, chưa phải tái hiện runtime lỗi lịch sử và không kết luận dữ liệu production đã hỏng. Trước khi seed các thay đổi này,cần quyết định giữ hợp đồng cũ hoặc có cơ chế version/migration bảo toàn cách diễn giải bài đã làm.

Không áp dụng câu hỏi hoặc chấp nhận migration qua tài liệu ưu tiên này. Các yêu cầu giữID và duyệt thay đổi trước đó vẫn còn hiệu lực.

## Cập nhật P0: đã tái hiện bằng runtime fixture

[Báo cáo hợp đồng lịch sử](question-history-contract-review.md) đã thực thi `getExam`/`checkAnswer` từ Worker với schema thật và SQLite tạm, áp dụng đúng phép hoán vị của seed. Trên 80 câu selectable khớp ID có 416 response: 46 câu có vị trí đổi chữ, 36 câu có ít nhất một response đổi kết quả đúng/sai; 34 câu đối chứng không lệch. Có bảng từng câu/payload trước sau. Đây là bằng chứng rủi ro trước khi cập nhật ngân hàng, không phải xác nhận production đã hỏng. Không sửa ngân hàng hoặc tự áp dụng migration; không seed/deploy.
