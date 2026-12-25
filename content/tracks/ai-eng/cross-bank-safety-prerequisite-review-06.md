# Sáu module chuẩn bị safety06 trong hai bài hiện có

Đã bổ sung sáu module thực hành vào `pii-rights-bias.md` và `evaluation-rubric-lab.md`. Giữ ID bài, thẻ và câu hỏi hiện hành. Đây là review bài giảng local, chưa áp dụng 66 đề thay, chưa seed/deploy và chưa nghiệm thu toàn track.

## Bài giảng và ví dụ

| Module B4 | Bài hiện có | Ví dụ đọc | Phép tự kiểm |
|---|---|---|---|
| Giao capability của đủ nguồn | PII/quyền/bias | A internal/export, B internal/review → internal | Đổi thứ tự, thiếu nguồn, manifest rỗng/trùng, nguồn không quyền |
| DTO đóng schema | PII/quyền/bias | DEMO-8/status closed, bỏ contact/debug trước serialize | Nested/new field không đi qua; input không đổi, ID/status sai phải fail |
| Thử hash tập nhỏ | PII/quyền/bias | Ba email giả lan/minh/nam, tính digest thật và khớp minh | Byte contract, newline/case khác, target ngoài tập không khớp |
| Unlink và GC | PII/quyền/bias | P/Q cùng ref doc-green công khai giả, unlink P giữ Q | Read gate theo tenant, repeat unlink, blob khác còn ref, GC lỗi rollback |
| Precision và base rate | Rubric/eval | TP16/FN4/FP18/TN162 → precision8/17 | Mix khác, mẫu số khác, zero block None, rate/count không hợp lệ |
| Zero-failure bound | Rubric/eval | n20/alpha0.05 → u≈0.139108 | n10/n100, một/hai phía, alpha/n sai, xác suất zero-count tại u |

Ví dụ bài giảng dùng dữ liệu khác câu nháp để kiểm chuyển kiến thức, không chép đáp án số. Native chạy đúng sáu Python block được trích từ Markdown, giữ nguyên bảy block Python trước đó, rồi dùng chính hàm trong bài để chạy lại sáu fixture nháp. Tổng **55 kiểm tra biên**, gồm SQLite thật trong memory và trigger gây lỗi GC để xác nhận rollback unlink cuối. Không chạy lại bảy block cũ ở đợt này; receipt cũ vẫn giữ bằng hash.

Quyền nguồn dùng policy giả tin cậy, không diễn giải luật/giấy phép. Blob dùng chung là nội dung công khai tự viết **không chứa PII**; không suy từ lab rằng dữ liệu cá nhân có thể giữ vì tenant khác còn ref. Schema projection không tự phát hiện PII trong giá trị scalar. Candidate hash matching không phải phá SHA-256 hay chứng minh HMAC/salt làm vô danh. [hashlib](https://docs.python.org/3.14/library/hashlib.html) và [SQLite DELETE](https://www.sqlite.org/lang_delete.html) được dùng đúng phạm vi công cụ.

Precision dùng counts theo rubric cố định; zero-failure bound chỉ thay số trong mô hình IID Bernoulli đã cho. [NIST exact binomial](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm) và [phụ lục công thức một phía](https://mlsysbook.ai/vol4/backmatter/appendix_ml.html) là nguồn kiểm công thức. Không nhận đã kiểm IID của production, posterior95% của p, fairness tuyệt đối hoặc mọi loại guardrail. Hàm bound dành riêng 0 lỗi; có lỗi phải đổi phương pháp, không loại ca lỗi.

## Thời lượng và thứ tự học

PII/quyền/bias tăng50→110 phút đọc, rubric55→90 phút; tổng tăng95 phút. Mỗi bài chia module/lượt đọc20–30 phút, không mô tả nó như một lesson25 phút. Phần B6 được ghi rõ để không bắt đọc trước mốc B4. Sáu module mới cần thêm **90–140 phút thực hành**, tách riêng và là ước lượng biên soạn chưa đo người học. Còn phần practice cũ của từng bài: không cộng lặp reading lịch sử. Khung giờ path/toàn bậc chưa đối soát hoàn chỉnh; không nhận đã khớp kế hoạch ban đầu.

SQL module cần `sql-preparation` trước `safety-ethics-checkpoint`; metric modules cần baseline/evaluation protocol và safety-evaluation. Dùng bài SQL hiện có thay viết lại JOIN/NOT EXISTS. [Map08](question-draft-assessment-map-08.md) ghi lesson/section cụ thể cho **66/66 đề xuất**, ba graph vẫn tùy chọn. Đây chưa là map toàn350 câu hoặc bộ lọc runtime của app. Bài `pii-rights-bias` cũng phục vụ B6 outbound; map chỉ yêu cầu section B4 tương ứng cho sáu câu này.

## Kiểm chứng và việc còn lại

Library thật qua GET fixture: hai bài × ba viewport × hai theme = **12 presentation**. Kiểm heading/code so với Markdown, không tràn document và vùng code/table cuộn được; xem trực tiếp hai ảnh mobile. Không có AI hay ghi DB, không đánh giá mọi hit target/thiết bị thật/assistive technology. Grade60 probe/UI36 presentation của nháp06 được tái dùng theo exact SHA, không tuyên bố chạy lại chúng sau khi chỉ sửa bài giảng.

Ảnh full-page PII cao17.515px có đoạn đầu trang hiển thị lặp ở cuối ảnh. Vì vậy **không dùng ảnh dài đó để chứng minh mọi pixel cuối trang đúng**. Kiểm bổ sung DOM có đúng một article và mỗi heading mới có đúng một instance; chụp thêm sáu viewport390×844 tại đầu sáu module và xem trực tiếp. Các ảnh viewport hiển thị đúng module, không lặp nội dung ở các vị trí đã chụp. Bằng chứng này chưa xác định nguyên nhân tạo ảnh dài và chưa là visual audit mọi dòng. Navbar/chat cố định che một phần vùng dưới viewport; không nhận đã kiểm mọi hit target. Giữ nguyên ảnh dài gốc và crop chẩn đoán, không sửa ảnh thành pass.

`validate` và `content:check` phải đạt; kiểm Node so350 live objects,66 đề xuất, không collision hoặc đổi ID live. [Catalog13](question-cross-bank-draft-progress-13.json) sẽ ghi37/42 target thêm có đề và cả37 chủ đề đã dạy; còn5 target safety9/20/34/28/31 chưa có đề. Difficulty giả định safety8/25/7 còn thiếu một câu khó so quota cũ. Các quyết định card/stem chưa duyệt, semantic toàn bank, thời lượng và runtime gating vẫn chưa hoàn tất.
