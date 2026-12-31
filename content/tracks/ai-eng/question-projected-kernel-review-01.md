# Review kỹ năng được kiểm: foundations trong ngân hàng giả định71 đề xuất

Đã đọc stem, options, answer và explanation của **50/50 câu foundations** sau khi ghép giả định71 đề xuất vào350 câu hiện hành. Chưa sửa câu, ID, bài học hoặc seed/deploy. Mỗi câu có profile thao tác; **26 cặp trong bank** và **1 cặp chéo bank** được ghi quyết định riêng. Đây không phải chứng nhận đã so đủ1.225 cặp foundations hoặc61.075 cặp của toàn350 câu.

Kết quả quan trọng: ledger42 trước đã đủ nháp/prerequisite nhưng **chưa hết mọi câu trùng**. Lần này tìm thêm **3 target foundations36/43/49**, ngoài71 đề đã viết. Chưa có nháp thay đầy đủ hoặc proposed ID mới cho ba target này; không cộng chúng vào số71 proposal đã kiểm. Còn300 câu ở các bank khác chưa có profile trong đợt này.

## Ba target cần phương án tiếp

| Cụm | Canonical đề nghị giữ | Target mới | Vì sao đáp án chưa đo thêm kỹ năng |
|---|---|---|---|
| Server idempotency | Foundations13 | Foundations36 | Timeout chưa có state cụ thể để phân nhánh; đáp án vẫn chỉ dùng cùng key khi server hỗ trợ dedup, cùng cơ chế với13 |
| Group-disjoint split | Foundations31 | Foundations43,49 | Đổi customer thành ticket version hoặc train/test thành CV vẫn chỉ yêu cầu giữ cùng thực thể trong một group; không phải chọn key cạnh tranh, xử lý links chồng lấn hay kiểm khả thi số fold |

Ở36, cụm “kiểm trạng thái” trong đáp án không tự là một thao tác độc lập khi đề không cho bảng trạng thái để xử lý. Để câu mới đo kỹ năng khác, cần đưa state pending/committed/rejected cụ thể và expected action khác nhau; phải kiểm với các câu idempotency của agents trước khi viết.

Ở49, con số10 khách không được dùng để tính/loại phương án nào. Explanation nói số folds không vượt nhóm nhưng đáp án chỉ cần cùng group-disjointness của31. Muốn giữ một câu riêng về CV, cần counts theo group/lớp hiếm và constraint rõ để tính khả thi, không chỉ đổi từ split sang fold.

Ở43, chỉ giữ cùng ticket version là ví dụ của cùng nguyên tắc nhóm. Một mục tiêu thay khả dĩ là duplicate links tạo connected components bắc qua nhiều customer ID rồi kiểm split ở component level. Đây mới là mục tiêu chờ đối chiếu toàn bank, chưa có oracle/đề hoàn chỉnh hoặc mặc định được duyệt. Không thay ID cũ chỉ để ghi tiến độ.

## Những cặp giữ riêng và lý do

Giữ **25/27** và **26/28**: câu đầu chọn mẫu số precision/recall, câu sau phải tính6/8 hoặc6/10. Phép tính là bước đánh giá cụ thể, không chỉ chuyển định nghĩa vào một tên khách khác. Tương tự35 giữ policy timeout trong mẫu số;48 phải tính tổng20+5 và success18/25. Việc dùng chung prerequisite không tự làm mọi bài áp dụng thành trùng.

Giữ **21/44**: chọn validation trước eval khác sửa quy trình sau khi held-out đã bị dùng chọn prompt. Giữ **31/32/46**: group membership, availability của feature tại prediction time và phạm vi fit scaler là ba nguồn leakage khác nhau. Group-disjoint vẫn có thể sai hai nguồn sau. Giữ **2/37**: nhận status401 khác quyết định không retry cùng credential lỗi.

Giữ **33/47**: nhận pattern overfit khác kiểm label-coding inversion theo manifest rồi chấm lại output khóa. Giữ **6/39**: biết tên DictReader chưa chứng minh đọc đúng quoted multiline record. Giữ **12/41**: jitter phân tán retry không cho phép rút Retry-After12 giây thành5 giây để vừa deadline. Tất cả26 quyết định chi tiết nằm trong [JSON quyết định](question-projected-kernel-decisions-01.json).

## Spot check chéo bank về citation

Đối chiếu trực tiếp hai **đề xuất**, không chỉ câu gốc RAG14: RAG45 của `question-replacement-drafts-02.json` dùng span theo Python code point[3,6) để lấy A12; Safety20 của draft07 buộc tính endpoint byte UTF-8 của emoji và bác partial sequence bằng strict decode. Giữ riêng với **prerequisite chung**, vì Safety20 có bước kiểm valid byte boundary mà RAG45 không đòi. Không gọi chúng là hai chủ đề hoàn toàn độc lập hoặc lấy cặp này làm bằng chứng đã review tất cả cross-bank pairs.

## Bằng chứng và giới hạn

Recorder dựng inventory giả định350 câu, so từng live object với ledger gốc, kiểm71 proposal target không chồng nhau và projected ID duy nhất. Profile/manual pair decisions được bind với **toàn nội dung câu** và SHA input, không suy semantic distinct từ hash, tên kernel hoặc độ giống từ. Source teaching không đổi. [Receipt](practice/runtime-evidence/question-projected-kernel-review-01/review.json), inventory và manual-adjudications giữ nguyên snapshot của đợt này.

Script chỉ kiểm toàn vẹn và độ phủ khai báo; các lý do semantic là quyết định đọc thủ công, vẫn có thể cần sửa khi review các bank sau. **50 câu có profile không bằng đã adjudicate mọi cặp của50 câu.** Còn300 câu cần profile và các cặp còn lại cần đối chiếu theo mục tiêu kiểm cụ thể. Full track/fully duplicate-free vẫn false; các quyết định thẻ, câu factual, quota difficulty, thời lượng và runtime checkpoint filter chưa được giải quyết bởi báo cáo này.

## Profile50 câu

<!-- Generated from authored profiles, not an automatic semantic verdict. -->

| # | Kernel | Assessed operation |
|---|---|---|
| 1 | HTTP-safe-read-method | Nhận GET là safe read theo ngữ nghĩa HTTP |
| 2 | HTTP-401-authentication | Phân loại401 là vấn đề xác thực |
| 3 | HTTP-429-rate-limit | Phân loại429 là giới hạn tốc độ |
| 4 | HTTP-status-not-schema | Không suy HTTP200 chứng minh schema |
| 5 | JSON-null-literal | Chọn null thay None/undefined |
| 6 | CSV-DictReader-role | Nhận lớp chuẩn ánh xạ header sang dict |
| 7 | HTTP-content-type-role | Phân biệt kiểu body với quyền/độ đúng |
| 8 | Python-venv-isolation | Nhận venv tách package, không là sandbox |
| 9 | secret-source-environment | Chọn biến môi trường thay ghi secret vào Git |
| 10 | HTTP-read-timeout-phase | Phân biệt chờ đọc với deadline toàn job |
| 11 | HTTP-connect-timeout-phase | Xác định giới hạn thiết lập kết nối |
| 12 | retry-jitter-purpose | Phân tán lịch retry giữa client |
| 13 | retry-supported-idempotency-key | Dùng lại khóa cùng thao tác khi server hỗ trợ khử lặp |
| 14 | JSON-parse-versus-schema | Tách cú pháp JSON khỏi hợp đồng dữ liệu |
| 15 | test-fixture-definition | Nhận input và oracle định trước |
| 16 | identifier-leading-zero | Nhận mất leading zero khi ép ID thành int |
| 17 | API-pagination-completeness | Nhận cần đi đủ trang kết quả |
| 18 | dependency-version-reproducibility | Ghi/khóa dependency để tái tạo môi trường |
| 19 | identifier-normalization-role | Nhận chuẩn hóa input theo contract, không huấn luyện model |
| 20 | child-process-environment-allowlist | Dựng mapping env chỉ truyền biến cần thiết trước spawn |
| 21 | validation-versus-heldout-test | Chọn validation để điều chỉnh cấu hình |
| 22 | baseline-comparison-role | Nhận phương án đơn giản làm mốc |
| 23 | confusion-false-negative | Phân loại urgent thật bị dự đoán normal |
| 24 | confusion-false-positive | Phân loại normal thật bị dự đoán urgent |
| 25 | precision-denominator-definition | Chọn predicted-positive làm mẫu số |
| 26 | recall-denominator-definition | Chọn actual-positive làm mẫu số |
| 27 | precision-numeric-calculation | Tính6/(6+2)=0.75 từ TP/FP |
| 28 | recall-numeric-calculation | Tính6/(6+4)=0.6 từ TP/FN |
| 29 | F1-equal-input-calculation | Tính harmonic mean khi precision=recall |
| 30 | accuracy-majority-trap | Nhận majority prediction accuracy cao nhưng bỏ lớp hiếm |
| 31 | group-unit-disjointness | Giữ cùng customer trong một phía train/test |
| 32 | future-feature-leakage | Nhận feature chỉ có sau thời điểm dự đoán |
| 33 | overfitting-generalization-pattern | Nhận biểu hiện dữ liệu điều chỉnh tốt, dữ liệu mới kém |
| 34 | confusion-matrix-role | Nhận bảng kiểu nhầm nhãn thật/dự đoán |
| 35 | timeout-end-to-end-denominator-policy | Giữ timeout trong mẫu số success toàn tác vụ |
| 36 | retry-supported-idempotency-key | Cùng khóa có hỗ trợ khi POST timeout, không có trạng thái server để phân nhánh mới |
| 37 | HTTP-401-nonretry-decision | Dừng retry cùng credential lỗi và sửa auth |
| 38 | record-version-selection | Chọn theo version thay thứ tự nhận và ghi manifest |
| 39 | CSV-quoted-multiline-parsing | Đọc đúng một record có comma/newline trong quoted field |
| 40 | HTTP-202-job-completion-state | Poll cùng job ID theo contract done/result/deadline |
| 41 | Retry-After-date-versus-deadline | Tính12 giây wait vượt5 giây còn lại nên dừng |
| 42 | mock-not-model-quality | Giới hạn kết luận mock/replay ở nhánh kỹ thuật |
| 43 | group-unit-disjointness | Giữ các version cùng ticket trong một nhóm, chưa buộc xử lý group chồng lấn |
| 44 | heldout-contamination-recovery | Xử lý test đã dùng chọn prompt bằng test giữ riêng mới |
| 45 | recall-priority-under-FP-budget | Chọn recall urgent có kiểm soát FP theo chi phí lỗi |
| 46 | preprocessing-fit-on-train-only | Fit scaler trong train/fold rồi transform phần giữ riêng |
| 47 | label-semantic-mapping-before-gap-inference | Sửa mapping label theo manifest rồi chấm lại output đã khóa |
| 48 | timeout-success-rate-numeric-calculation | Gộp20 phản hồi+5 timeout rồi tính18/25 |
| 49 | group-unit-disjointness | Giữ toàn ticket mỗi customer trong fold, không hỏi số fold hoặc label feasibility |
| 50 | label-rubric-disagreement-reconciliation | Làm rõ oracle/rubric trên ca bất đồng trước so model |
