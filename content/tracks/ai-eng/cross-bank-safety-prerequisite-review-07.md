# Bài chuẩn bị cho năm target cross-bank cuối

Đã bổ sung năm module vào hai bài hiện có: `injection-boundaries.md` và `sqlite-ticket-lab.md`. Đây là review nội dung local, không áp dụng stem mới hoặc seed/deploy. Giữ ID của bài/thẻ/câu hiện hành. Hoàn tất prerequisite của ledger42 không có nghĩa hoàn tất semantic review mọi cặp, toàn track hoặc các quyết định card đang chờ.

## Module và bằng chứng thực hành

| Module | Ví dụ trong bài | Kiểm bổ sung | Fixture nháp07 |
|---|---|---|---|
| Redirect gate | Hai HTTP origin loopback, A redirect B | Auto A1/B1 so gate A1/B0; relative hop, loop, thiếu Location, userinfo, shutdown thread | Safety9 B0 trước I/O |
| Citation byte range | A😀B với UTF-8 byte[1,5) | Version/quote sai, partial sequence, bounds, prefix có dấu đổi offset | Safety20 X😀Y strict decode |
| ZIP quota toàn archive | Hai member6KiB, quota10KiB, spy0 | Fixture12+12KiB vượt20KiB, quota đúng, member rỗng, invalid budget/BadZipFile | Safety34 all-or-none publish |
| SQLite authorizer | Main read-only vẫn đọc aux trước gate | SQLITE_ATTACH callback, main SELECT vẫn được, aux không attach, hash DB không đổi/thư mục dọn | Safety28 action cụ thể |
| ACL unknown deny | P/Q/R/S, strict chỉP, COALESCE thêmR | Explicit deny, unknown allow, flags ngoài contract, bảng rỗng | Safety31 Q1[A]/Q2[A,C] |

Native trích và chạy **đúng năm Python block đang hiển thị** trong Markdown rồi dùng chính các hàm đó để transfer năm fixture câu nháp. **42 kiểm tra biên** đạt; mười block Python cũ giữ nguyên theo Counter/hash, không chạy lại mười block ấy ở đợt này. Module HTTP dùng HTTPX0.28.1, hai server thật chạy loopback rồi shutdown/close/join; không còn serve_forever thread của fixture. Không ghi D1 hoặc gọi mô hình.

SQL dùng SQLite thật với file DB giả trong TemporaryDirectory, connection đóng trước dọn thư mục. Authorizer được cài trước statement, cache tắt để quan sát prepare. Helper tạo ZIP và fixture riêng được ghi hash; finalizer mới v5 giữ v4 cũ, thêm binding helper phụ thay sửa bằng chứng lịch sử.

## Giới hạn phải giữ trong bài

- [HTTPX redirects](https://www.python-httpx.org/quickstart/#redirection-and-history): gate theo origin có port rõ và thứ tự hop; chưa kiểm DNS/IP pinning, TLS/proxy, body quota hay deadline cứng. Loopback là ngoại lệ chạy fixture, không phải allowlist production.
- [Unicode](https://docs.python.org/3.14/howto/unicode.html): byte offset không phải code point/grapheme/UTF-16. Quote/version/range khớp chưa chứng minh support toàn claim hoặc cho nguồn authority thực thi.
- [ZIP pitfalls](https://docs.python.org/3.14/library/zipfile.html#decompression-pitfalls): chỉ quota byte đầu ra của vòng Python và spy publish. Chưa chứng minh CPU/memory buffer nội bộ decoder, metadata/member count, nested ZIP hoặc mọi archive độc bị chặn; không extract filesystem.
- [SQLite authorizer](https://docs.python.org/3.14/library/sqlite3.html#sqlite3.Connection.set_authorizer): deny ATTACH là phép kiểm cô lập, chưa sandbox mọi query/UDF/extension hay quyền OS.
- [SQLite NULL](https://www.sqlite.org/lang_expr.html): contract giả yêu cầu allow1 AND deny0. Query không tự xác thực principal/provenance ACL hoặc giải quyết mọi chính sách quyền.

Module HTTP/Citation/ZIP giữ coverage dữ liệu ngoài, citation và ingestion mà các stem trùng cũ nhắc tới; không xóa coverage chỉ để giảm trùng câu. Không dạy đầy đủ một framework, không dùng dữ liệu thật hoặc service có phí.

## Thời gian, map và việc chưa hoàn tất

Bài injection tăng25→85 phút đọc, chia ba lượt25–30 phút; SQL lab65→95 phút, chia bốn lượt20–25 phút. Tổng tăng90 phút đọc, riêng năm module mới thêm **95–150 phút thực hành**. Đây là ước lượng tách riêng, chưa đo người học và chưa đối soát hoàn chỉnh với giờ của path/bậc. Không mô tả bài dài như một lesson25 phút. SQL module đọc sau sql-preparation, HTTP sau http-json-api, trước mốc safety B4; các phần gốc vẫn giữ.

[Map09](question-draft-assessment-map-09.md) sẽ có **71/71 đề xuất**, ba graph tùy chọn, lesson/section và source hash cụ thể. [Catalog15](question-cross-bank-draft-progress-15.json) ghi **42/42 target bổ sung có đề và chủ đề chuẩn bị**; cộng29 đề cũ thành71. Đây chưa là map toàn350 câu, app chưa lọc checkpoint theo chapter; không lấy map đề xuất làm bằng chứng runtime gating. Các thay đổi ID đề xuất vẫn cần duyệt riêng, chưa áp dụng.

Library thật qua GET fixture: hai bài × ba viewport × hai theme = **12 presentation**, kiểm heading/code khớp, không tràn document và code/table scroll được. Chụp thêm năm viewport tại đầu module và xem trực tiếp cùng ảnh toàn trang. Chưa visual audit mọi dòng/hit target, thiết bị thật hoặc assistive technology; navbar/chat cố định có thể che vùng dưới ở vị trí cuộn. Grade50 probe/Exam30 presentation của draft07 được tái dùng theo exact SHA, không nhận vừa chạy lại các input không đổi.

Ảnh full-page SQL lab rất dài có phần đầu hiển thị lặp ở cuối ảnh, tương tự hạn chế đã thấy với ảnh PII ở đợt trước. Không dùng ảnh đó để chứng minh mọi pixel cuối trang đúng. Kiểm bổ sung có đúng một article trong DOM và một instance mỗi heading mới; hai viewport tại module SQL hiển thị đúng section, không phải nội dung đầu bài. Giữ ảnh gốc, không sửa ảnh hoặc kết luận chắc nguyên nhân tạo ảnh; năm viewport chỉ chứng minh những vùng đã chụp.

`validate`, `content:check`, kiểm Node350 live objects/71 proposed ID và chuỗi teaching receipts phải đạt. Quota khó còn thiếu ở safety/RAG/SQL/agents theo projection; thời lượng, semantic toàn bank, card/stem approvals và các track chưa hoàn tất vẫn còn trong phạm vi goal. Không đánh dấu full_track_review_complete hoặc fully_duplicate_free.
