# Nháp safety 06: sáu phép kiểm riêng

Chỉ đề xuất thay câu, chưa áp dụng vào ngân hàng, chưa seed/deploy. Sáu target thuộc ledger cross-bank đã review; đây không phải kết luận đã rà hết mọi cặp ngữ nghĩa của 350 câu. Bản nháp đầy đủ ở [JSON](question-cross-bank-drafts-06.json); các kiến thức mới còn cần bài chuẩn bị trước checkpoint `safety-ethics-checkpoint`.

## Thao tác mới so với câu giữ lại

| Target | Canonical giữ | Thao tác được thêm | Vì sao không chỉ đổi ví dụ |
|---|---|---|---|
| Safety12 | Safety5 | Giao capability trên đủ nguồn A/B | Phải tính intersection và xử lý thiếu manifest, thay nhận định public không tự cấp quyền |
| Safety14 | RAG33 | SQL unlink từng tenant, read join và GC khi không còn ref | Phải theo dõi ownership của blob dùng chung, thay lời khuyên xóa mọi dẫn xuất |
| Safety16 | LLMOps10 | Từ prevalence/TPR/FPR dựng TP/FN/FP/TN rồi tính precision | Mẫu số là tất cả block, khác nháp Safety32 tính FPR trên actual-negative theo nhóm |
| Safety18 | Safety3 | Projection DTO mới có đúng hai scalar đã validate | Phải chỉ ra blacklist top-level còn nested/new fields; khác Ops9 kiểm approval của request outbound |
| Safety35 | Safety6 | Tính digest từng ứng viên rồi so export | Thực hiện candidate matching, khác Safety4 nhận diện thuật ngữ và khác redaction trước sink |
| Safety36 | Safety7 | Thay số vào bound zero-failure, chốt một phía và giả định IID | Có phép tính và alpha cụ thể, khác Safety24 chỉ cảnh báo test chưa chứng minh an toàn tuyệt đối |

## Kết quả thực hành và giới hạn

**Safety12.** Python tính giao quyền thành `{internal}`, hợp tập sẽ thêm `publish` sai contract. Kiểm empty capability, đảo thứ tự, nguồn thiếu, manifest rỗng/trùng. Registry và policy là giả định tin cậy của fixture; không diễn giải giấy phép thực hoặc cung cấp kết luận pháp lý.

**Safety14.** SQLite thật trong memory, có foreign key: T1/T2 cùng đọc được blob; unlink T1 chặn read T1, giữ read T2 và một blob; unlink lặp không phá T2; xóa ref cuối mới GC. Kiểm tenant lạ và foreign_key_check. Nội dung công khai tự viết không có PII; không dùng mô hình dùng chung này để tuyên bố hoàn thành xóa PII, xử lý backup/cache hoặc giải quyết race object store phân tán. [DELETE SQLite](https://www.sqlite.org/lang_delete.html) là tài liệu cú pháp tham khảo.

**Safety16.** Fraction cho TP9/FN1/FP99/TN891, precision1/12≈8,33%. Kiểm tổng population1.000, mẫu số TPR/FPR khác nhau, cùng TPR/FPR với mix cân bằng có precision90%, zero-positive trả None, count âm bị từ chối. Nhãn attack/benign theo rubric cố định của fixture, không phải bộ phân loại ý định tổng quát.

**Safety18.** Dict mới chỉ chứa ticket_id/status; nested contact/debug và field mới không đi qua JSON. Kiểm input không bị sửa, ID rỗng/object, status lạ/object, payload không phải object. Allowlist cấu trúc không tự phát hiện PII trong giá trị hai field còn lại; policy giá trị/mục đích vẫn cần riêng. Không gọi model hay gửi dữ liệu ra ngoài.

**Safety35.** [hashlib](https://docs.python.org/3.14/library/hashlib.html) thực tính ba digest khác nhau, khớp duy nhất email giả đã chốt. Case/newline đổi byte và không khớp digest cũ; ứng viên ngoài tập không được nhận diện. Thử tập nhỏ không phải đảo SHA-256 trên mọi đầu vào, không là chứng minh salt/HMAC tự ẩn danh. Difficulty giảm **3→2** vì thao tác nhỏ có contract đầy đủ.

**Safety36.** Math thực cho u10≈25,8866%, u100≈2,9513%; kiểm xác suất zero-count tại u bằng alpha, n1, monotonic theo n, alpha/2 khác một phía, alpha rất nhỏ, n/alpha sai. [NIST exact binomial](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm) phân biệt một/hai phía; [phụ lục zero-failure](https://mlsysbook.ai/vol4/backmatter/appendix_ml.html) nêu công thức một phía. Công thức đã cho trong stem: kiểm số học của mô hình, không chứng minh dữ liệu production IID hoặc gán posterior95% cho p. Chỉ dùng trực giác và thay số, chưa yêu cầu chứng minh toán dài.

## Kiểm chứng giao diện và chấm điểm

Native gồm 6 oracle và 46 kiểm tra biên, so đủ 350 đối tượng câu hiện hành và 60 proposed ID trước đó. Hàm grade thật của Worker được tách qua TypeScript VM: 10 response/question, gồm index đúng/sai và input sai kiểu. Không kiểm route HTTP, auth hoặc D1 bằng cách này.

Exam thật được render bằng API fixture: ba viewport, hai theme, 36 lần trình bày. Kiểm stem/options/explanation khớp và không tràn ngang; xem trực tiếp sáu ảnh mobile. Đây là mô phỏng desktop browser, chưa đánh giá thiết bị thật/assistive technology/mọi hit target. Floating chat vẫn ở góc dưới, có thể che một phần vùng nội dung trong một số vị trí cuộn; không nghiệm thu toàn bộ tương tác.

Lần render đầu phát hiện chuỗi ba email nối bằng dấu phẩy không có khoảng trắng bị tràn ở 390px. Đã thêm khoảng trắng sau dấu phẩy, giữ dữ liệu oracle; lưu ảnh/DOM lỗi và các receipt trước sửa trong `before-email-list-spacing-fix/`, rồi chạy lại native/grade/render. Lỗi metadata thiếu `applied:false` ban đầu được giữ riêng trong `before-explicit-applied-flag/`; không sửa receipt cũ để biến thành pass.

Finalizer còn phát hiện tên prerequisite SQL sai (`sql-minimum-for-ai.md` không tồn tại). Đã đổi thành `sql-minimum.md`, giữ receipt trước sửa trong `before-prerequisite-path-fix/` và chạy lại native/grade/render với SHA bản nháp mới. Stem/ID không đổi do sửa metadata này.

Sau đợt này: **37/42 target bổ sung có nháp**, còn 5 target safety9/20/34/28/31. Tổng đề thay là **66** gồm 29 nháp cũ +37 bổ sung; 31/37 chủ đề bổ sung đã có bài chuẩn bị, sáu chủ đề mới ở đây chưa dạy. Map07 chỉ bao phủ 60 nháp trước, không tự nhận đã bao phủ66. Difficulty safety giả định áp dụng giảm từ8/24/8 xuống**8/25/7**, thiếu một câu khó so quota cũ; không nâng nhãn cho đủ tỷ lệ. Full track và duplicate-free vẫn chưa đạt.

## ID cũ → đề xuất mới

<!-- Generated from native mappings; proposals remain unapplied. -->

| Target | Old ID | Proposed ID | Difficulty |
|---|---|---|---|
| safety#12 | s_adba04d160d5aad2 | s_0bed50053d254c7a | 2 -> 2 |
| safety#14 | s_35fc04e022fa8ca3 | s_28a418bba9abaa7f | 2 -> 2 |
| safety#16 | s_9f3a165c04a59e1d | s_d0ee52e2a7787cef | 2 -> 2 |
| safety#18 | s_07aaa9c0f164ce36 | s_dda486b586c0c7dd | 2 -> 2 |
| safety#35 | s_f4a4ebd7b8e77e8c | s_0b6be956eea3cd06 | 3 -> 2 |
| safety#36 | s_d0314252503f97b4 | s_b674b0228c1dd2f0 | 3 -> 3 |
