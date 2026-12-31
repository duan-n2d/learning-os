# Review kỹ năng LLM basics sau khi ghép giả định 71 đề xuất

Đã đọc đủ stem/options/answer/explanation của **40 câu `llm-basics`** trong projection350 câu. Ghi **27 quyết định cặp trong bank** và **9 cặp với foundations**. Cộng đợt01 có **90/350 câu được lập profile**, còn260 câu chưa có profile trong lượt rà này. Không suy từ profile90 câu rằng đã so mọi cặp của90 câu hoặc61.075 cặp toàn ngân hàng.

Kết quả mới: **LLM14 là target trùng thêm**, canonical đề nghị giữLLM3. Cộng foundations36/43/49 của đợt trước thành **4 target mới ngoài71 đề đã viết**. Chưa có đề thay đầy đủ hoặc proposed ID mới cho bốn target này. Thêm một điểm scope chưa chốt: LLM34 so foundations18 và các câu manifest của LLMOps. Chưa sửa ngân hàng hoặc ID, chưa seed/deploy.

## Temperature: đổi chiều tham số chưa tạo kỹ năng riêng

LLM3 chọn temperature thấp để giảm ngẫu nhiên khi trích xuất;LLM14 chọn tăng vừa phải để đa dạng tiêu đề. Cả hai chỉ cần cùng quy tắc temperature điều khiển sampling để chọn phương án. Đề14 không có distribution,logits,cumulative mass hoặc output đã đo để buộc một phép kiểm mới. Giữ phần giảng cả hai mục tiêu thực tế, nhưng đề kiểm nên dành một vị trí cho thao tác khác.

Một mục tiêu thay khả dĩ là **nucleus sampling**: cho distribution vàngưỡngp, tính prefix nhỏ nhất đạt cumulative mass theo order/tie policy đã chốt. Đây mới là mục tiêu chờ đối chiếu các bank còn lại, chưa là câu thay đã viết/kiểm hoặc được duyệt. Không tự áp dụng chỉ để tăng số lượng sửa.

## Những cặp cần giữ riêng

| Cặp | Ranh giới kỹ năng |
|---|---|
| LLM22/23 | Nullable là miền giá trị cho null;required là key phải có. Required+nullable vẫn có thể cùng đúng |
| LLM16/17 | Nhận weighted-value operation khác tính0.25×2+0.75×6=5 |
| LLM24/36 | Enum membership khác đọc error path qua index0-based của nested list |
| LLM26/32 | Nhận thư viện validate khác quyết định strict-int có nhận chuỗi3 qua Python dict không |
| LLM28/38 | Quan hệ end≥start khác tính hợp lệ ngày lịch31/02;hai oracle không thay thế nhau |
| LLM11/30 | Document JSON truncated do output cap khác byte sequence tạm dở qua transport chunk |
| LLM33/37 | Báo marginal field score khác tính joint exact-match giữ alignment từng record |
| LLM31/39 | Ranh giới app/SDK khác thiết kế client injectable để phủ các nhánh offline |
| Foundations4/LLM25 | HTTP thành công chưa chứng minh schema;schema-pass lại chưa chứng minh task correctness |
| Foundations42/LLM39 | Giới hạn báo cáo mock khác cách đưa client mock vào code để kiểm success/refusal/timeout |

Giữ LLM5/7 vì freshness vàcontext selection là hai yêu cầu khác: nguồn nhỏ nhưng đổi liên tục cần cập nhật;corpus static lớn vẫn cần chọn đoạn để giảm dư thừa. Giữ LLM4/12 vì nhận diện hallucination khác đánh giá nhiều mệnh đề về grounding/confidence/giới hạn temperature0. Các quyết định này có lý do cụ thể trong [JSON](question-projected-kernel-decisions-02.json), không dựa vào tên kernel khác nhau để tự gán mọi cặp là distinct.

## Một scope cần đối chiếu tiếp

Foundations18 hỏi vì sao ghi dependency version để tái tạo môi trường. LLM34 chọn prompt/config/dataset version để tái chạy eval. Hai câu có granularity khác nhưng đều có đáp án rất dễ từ quy tắc “ghi version để tái tạo”. LLM34 chưa đưa manifest thiếu thành phần hoặc case cần đối soát để chứng minh kỹ năng riêng về scope.

Ghi **scope-review**, chưa gán duplicate chắc chắn hoặc xóa câu. Cần đọc cùng các câu eval/release manifest của LLMOps để quyết định canonical vàcách đo khác biệt. Nếu giữ, nên có dữ liệu buộc người học xác định thành phần thiếu hoặc compatibility;không chỉ đổi từ dependency sang prompt rồi gọi là bài kiểm mới.

## Factual scope không được bỏ qua

LLM8 vẫn có lỗi stem gọi cảhai cụm là tiếng Việt dù `refund policy` là tiếng Anh. Đề sửa vàold→new đã có ở [pending-stem.json](practice/runtime-evidence/llm-question-review/pending-stem.json), chưa áp dụng;đây là pending cũ,không cộng vào target semantic mới.

LLM1 chỉ có thể đưa tokenizer/usage thành **giả thuyết** khi phí tăng;explanation hiện hành đã yêu cầu so usage,model/config vàsốrequest. Không nhận đã chứng minh mọi tokenizer tách tiếng Việt nhiều hơn hoặc ngôn ngữ là nguyên nhân hóa đơn thực. LLM9 chỉ chứng minh exact dot=cosine khi hai phía norm1,khác việc chứng minh ANN/backend nhanh hơn. Review đợt này không chạy model/tokenizer/ANN hoặc billing provider vàkhông sửa stem các câu đó.

## Bằng chứng và giới hạn độ phủ

[Receipt02](practice/runtime-evidence/question-projected-kernel-review-02/review.json) bind quyết định với toàn nội dung câu trong inventory projection01, hash8 file câu hỏi và11 file nháp, cùng receipt/verification trước. Recorder so các hash hiện hành để bảo đảm profile vẫn nói về đúng350 câu và71 đề xuất. Các profile40 câu không chồng50 foundations;danh sách90 key được ghi trong `coverage.json`.

Tổng hai đợt có **53 quyết định cặp trong từng bank** và **10 cặp chéo bank** được ghi riêng. Con số này không thay số cặp có thể so: riêng40 câu LLM có780 cặp. Hash vàscript kiểm toàn vẹn/độ phủ khai báo, không tự chứng minh kết luận ngữ nghĩa;`automatic_semantic_decisions=0`. Không tái sử dụng kết luận của cặp câu gốc để gọi câu đề xuất khác stem đã hết trùng.

350 câu live,71 proposal vànguồn bài giảng giữ nguyên. Full duplicate-free/full-track vẫn false. Việc tiếp theo là profile các bank còn lại,đối chiếu các scope mở rồi mới viết phương án thay cho target mới;quota difficulty,giờ học/mốc vàcác quyết định ID vẫn cần xử lý riêng.

## Profile40 câu

<!-- Generated from authored profiles, not an automatic semantic verdict. -->

| # | Kernel | Assessed operation |
|---|---|---|
| 1 | tokenizer-language-usage-hypothesis | Nhận tokenizer/usage là giả thuyết tăng phí cần kiểm,không suy mọi tokenizer giống nhau |
| 2 | conversation-context-state-passing | Nhận request thiếu lịch sử/tham chiếu state chứ không tự mất kiến thức đã train |
| 3 | temperature-diversity-control | Chọn sampling thấp cho ít ngẫu nhiên khi được hỗ trợ |
| 4 | hallucination-identification | Nhận endpoint tự tin nhưng không có nguồn hỗ trợ |
| 5 | retrieval-for-knowledge-freshness | Chọn cập nhật tài liệu context thay train lại chỉ để đổi chính sách |
| 6 | context-budget-components | Phân biệt context token gồm chỉ dẫn/lịch sử/phần sinh với model weights |
| 7 | retrieval-for-context-selection | Giảm context dư bằng chọn đoạn liên quan,khác freshness của nguồn |
| 8 | multilingual-embedding-expectation | Kỳ vọng gần chủ đề qua ngôn ngữ,không đồng nhất vector;stem ngôn ngữ còn pending |
| 9 | unit-norm-dot-cosine-equivalence | Dùng tính tương đương exact score khi hai phía norm1,không suy latency ANN |
| 10 | encoder-index-space-compatibility | Chặn query/doc vector khác chiều/không gian encoder |
| 11 | incomplete-JSON-output-budget | Dựa stop reason length để xử lý output budget vàvalidate lại |
| 12 | hallucination-mitigation-limits | Chọn đủ phát biểu về confidence/grounding,không coi temperature0 loại lỗi |
| 13 | token-unit-name | Nêu tên token,không quy mọi dòng hóa đơn về cùng đơn giá |
| 14 | temperature-diversity-control | Tăng sampling vừa phải cho đa dạng;chưa có phép đo hoặc decision ngoài cùng cơ chế của3 |
| 15 | context-not-weight-update | Tách inference context khỏi cập nhật tham số |
| 16 | attention-weighted-value-definition | Nhận attention tổng hợp value bằng trọng số |
| 17 | attention-weighted-sum-calculation | Tính0.25×2+0.75×6=5 |
| 18 | attention-key-not-API-credential | Phân biệt representation key với secret xác thực |
| 19 | causal-position-mask | Nhận chặn nhìn token tương lai theo vị trí |
| 20 | logit-score-definition | Nhận score ứng viên trước chuẩn hóa |
| 21 | softmax-normalization-role | Nhận chuyển score hữu hạn thành trọng số tổng1,không truth probability |
| 22 | nullable-value-domain | Nhận null thuộc miền giá trị,không đồng nghĩa missing key |
| 23 | required-key-presence | Nhận key bắt buộc xuất hiện,không tự cấm null |
| 24 | enum-value-membership | Nhận ràng buộc thành viên tập giá trị |
| 25 | schema-pass-not-task-correctness | Không suy schema đúng thành nội dung đúng theo nguồn/rubric |
| 26 | Pydantic-runtime-validator-role | Chọn Pydantic làm validation theo schema/config |
| 27 | Python-typehint-not-runtime-enforcement | Nhận annotation Python không tự kiểm runtime |
| 28 | cross-field-business-relation | Nhận end-date không trước start-date là ràng buộc quan hệ |
| 29 | coverage-and-answered-accuracy-dual-gate | Tính hai metric vàchọn policy qua cả80% coverage/90% answered accuracy |
| 30 | incremental-UTF8-decoder-state | Giữ byte dở qua chunk vàflush strict ở EOF thật |
| 31 | thin-SDK-application-contract-boundary | Tách hợp đồng app khỏi SDK cụ thể |
| 32 | Pydantic-strict-int-input | Nhận dict qty chuỗi bịstrict-int từ chối,khác int thật |
| 33 | per-field-metric-reporting | Báo metric từng field với mẫu số vàpolicy missing/timeout |
| 34 | eval-run-manifest-scope | Chọn prompt/config/dataset version để tái chạy;scope cần đối chiếu foundations18 vàLLMOps |
| 35 | attention-query-versus-retrieval-query | Phân biệt hai tầng query/metric/value dù cùng tên |
| 36 | Pydantic-nested-error-location | Đọc loc items,1,priority thành ticket thứ2 bị lỗi |
| 37 | record-joint-correctness-versus-marginal | Giữ alignment các field theo record để tính exact-match X50%/Y0% |
| 38 | calendar-date-validity-enforcement | Chặn ngày31/02 bằng parser/format validation phù hợp |
| 39 | mock-client-branch-injection | Inject client để kiểm success/refusal/timeout/schema lỗi offline |
| 40 | JSON-duplicate-key-policy-before-dict | Dùng object_pairs_hook từ chối key lặp trước mất bằng chứng trong dict |
