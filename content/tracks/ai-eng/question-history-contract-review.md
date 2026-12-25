# Giữ ID chưa đủ để giữ lịch sử bài làm

## Phạm vi và kết quả ngày 2026-12-05

Đã đối chiếu 86 câu trong commit đã phát hành `9210e56` với 350 câu local. Tìm được 83 ID; ba ID chưa có trong local vẫn là các trường hợp cần duyệt riêng. Trong 83 câu khớp, 46 câu đổi options/answer; hai câu khác chỉ đổi explanation. Không có thay đổi type trong nhóm này. Bảng 46 dòng ghi stem, ID, số câu cũ/local, field và đáp án YAML trước/sau tại [đối chiếu từng câu](practice/runtime-evidence/published-question-contract-03/source-contracts.md); JSON kèm đầy đủ payload và mapping option theo nguyên văn. Đây là so sánh hợp đồng, chưa phải review tính đúng về kiến thức của từng bản.

Đã thực thi `getExam` và `checkAnswer` từ `worker/exam.ts`, dùng schema thật `0001_init.sql` với SQLite trong bộ nhớ. Fixture áp dụng chính đoạn hoán vị option/đáp án của seed trước khi đưa vào bảng; ID lấy file-level domain, không lấy tên file khi hai giá trị khác nhau. Script seed đã phát hành và script seed trong checkout hiện tại giống nhau. Không chạy seed, HTTP Worker, D1 hay AI.

| Kiểm | Kết quả |
|---|---:|
| Câu selectable khớp ID đã chạy | 80 |
| Câu sửa hợp đồng trong phạm vi này | 46 |
| Câu đối chứng giữ options/answer/type | 34 |
| Response đã kiểm, gồm mọi vị trí single và mọi tập con multi | 416 |
| Câu có ít nhất một response trỏ sang chữ khác sau cập nhật | 46 |
| Câu có ít nhất một response đổi đúng/sai khi chấm với payload mới | 36 |
| Câu đối chứng đổi chữ được chọn hoặc đúng/sai | 0 |
| Ghi database production / gọi mạng / sửa câu hỏi nguồn | 0 / 0 / 0 |

Ba câu text/essay khớp ID không nằm trong phép duyệt response index. Ba ID không khớp không được ghép tự động với câu cùng vị trí. 416 là số response của cả 80 câu, không phải số câu hoặc số lần người học thật trả lời.

## Tái hiện cụ thể

Agents Q1 có ID `s_f48881114f983a19`, stem hỏi ai thực sự truy vấn kho khi model đề xuất `get_stock`. Sau phép hoán vị của seed, đáp án cũ là index 3: “Code ứng dụng của bạn chạy hàm rồi gửi tool_result”. Bản local có đáp án index 1; index 3 đã thành “Model tự truy vấn”.

1. Người học fixture chọn số 3 và được chấm đúng bằng payload cũ.
2. Chỉ cập nhật hàng question bằng payload local, giữ ID và các hàng exam/response.
3. `getExam` vẫn trả `response: 3`, `correct: true`, nhưng options và answer lấy từ hàng question mới. Vì vậy số 3 trong dữ liệu trả về giờ gắn với “Model tự truy vấn”, dù người học đã chọn câu khác.
4. Nếu một bài short chưa chấm giữ response số 3 rồi được chấm sau cập nhật, `checkAnswer` trả sai theo payload mới. Không đổi response và không cần người học sửa lựa chọn để tạo chênh lệch này.

Đã kiểm đường đọc của cả short đã chấm và long đã nộp; đồng thời kiểm short chưa chấm. Đọc `src/screens/Exam.tsx` xác nhận màn hình dùng options hiện tại để gắn index với chữ được chọn. Lô này chưa render UI hoặc kiểm HTTP, chưa thực thi toàn bộ đường submit long, chưa kiểm báo cáo domain/tạo thẻ từ câu sai. Không suy từ fixture rằng dữ liệu production đã hỏng: ngân hàng mở rộng này chưa được đưa lên trong các batch bài giảng vừa rồi.

## Hướng xử lý đề nghị, chưa áp dụng

Trước mắt giữ payload đã phát hành của 46 ID để bảo toàn cách hiểu response cũ; giữ các bản sửa local dưới dạng đề xuất chờ duyệt, không bỏ công review. Cần giữ cả options và answer theo cùng một hợp đồng, không chỉ đổi answer index trở lại. Không đưa đồng thời hai bản cùng mục tiêu vào pool active để lách yêu cầu không trùng.

Nếu cần dùng bản sửa để học tiếp, có hai phương án phải chọn rõ:

- Giữ bản cũ theo ID cũ, retire khỏi pool mới; bản sửa có ID/version riêng và mapping được duyệt. Bài cũ tiếp tục đọc payload cũ. Cần thêm cơ chế version vì ID hiện suy từ stem: chỉ đổi option không tự sinh ID mới.
- Snapshot payload khi tạo exam để mọi lần xem/chấm cùng exam dùng đúng bản đã thấy. Snapshot phải gồm stem/type/options/answer/rubric/explanation và có quy tắc kiểm soát việc lộ đáp án. Chỉ snapshot lúc đọc lại sau thay đổi không thể phục hồi bản cũ đã mất; cần bảo vệ hoặc khôi phục từ nguồn đã lưu trước khi cập nhật ngân hàng.

Không tự remap toàn bộ response bằng đối chiếu chữ: có option sửa câu chữ hoặc ý nghĩa, có multi-answer và có bài đang làm. Cần kiểm từng bản cùng chính sách bài đã nộp/đang làm, đáp án đúng đã sửa về sự thật, điểm tổng và các thẻ phát sinh. Mười câu giữ answer index nhưng đổi options vẫn cần review; không coi “không đổi điểm trong fixture” là đủ an toàn.

Ba legacy ID đã liệt kê ở bảng nguồn cần giữ để đọc lịch sử, không mặc định xóa khi không có trong local. Candidate cùng vị trí chưa phải mapping được duyệt. Quyết định migration 23 thẻ trước đây cũng không được thay thế bằng báo cáo câu hỏi này.

## Bằng chứng và lần thử bị loại

- [Nguồn trước/sau và hash](practice/runtime-evidence/published-question-contract-03/source-contracts.json).
- [Kết quả Worker, từng response và payload sau seed transform](practice/runtime-evidence/published-question-contract-03/worker-history.json).
- [Helper đối chiếu nguồn](practice/audit_published_question_contract_v3.py) và [helper thực thi Worker](practice/check_exam_history_contract_v3.mjs). Chúng không import/chạy entry point seed; chỉ đọc và thực thi đoạn biến đổi option thuần của seed.
- [Lần thử 02 không dùng nghiệm thu](practice/runtime-evidence/published-question-contract-02/REJECTED.md): đã phát hiện sai domain anchor và thiếu phép hoán vị seed, nên giữ riêng và chạy bản sửa 03. Không dùng ID/index của lần thử đó trong kết luận hiện tại.

Receipt giữ nguyên sau khi ghi; chạy kiểm mới cần thư mục bằng chứng mới, không ghi đè lần cũ để làm kết quả khớp. Kết quả hiện tại chứng minh rủi ro hợp đồng qua runtime fixture, không chứng minh tính đúng toàn ngân hàng, mức khó thực nghiệm, mọi trùng ý đã hết hoặc toàn track đã nghiệm thu. Không seed/deploy hay sửa code app trong lô này.

Kiểm cuối: `npm run validate` và `npm run content:check` đều exit 0. Hash cả tám file câu hỏi giữ nguyên so với trước lô; hash helper, Worker và seed khớp bằng chứng. Không đổi ID nào trong lô này.
