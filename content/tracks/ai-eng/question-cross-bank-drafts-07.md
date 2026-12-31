# Nháp safety07: năm target cross-bank cuối

Năm đề đầy đủ nằm trong [JSON](question-cross-bank-drafts-07.json), chưa áp dụng, chưa seed/deploy. Đây là năm target cuối trong ledger **42 target bổ sung**, không có nghĩa hoàn tất semantic review mọi cặp trong350 câu hoặc hoàn tất track AI.

## Vì sao từng đề có thao tác mới

| Target | Canonical giữ lại | Thao tác đề mới | Đối chiếu gần nhất |
|---|---|---|---|
| Safety9 | RAG14 | Kiểm origin redirect trước hop, đo server B nhận0 request | Safety10 nhắc egress controls nhưng không có request-counter/timing; đề mới buộc đặt gate trước I/O |
| Safety20 | RAG14 | Tính citation theo UTF-8 byte offset, strict decode và version | LLM30 dùng decoder tăng dần qua chunk; đề này không ghép stream mà xác thực range/quote của artifact |
| Safety34 | RAG14 | Chẩn đoán counter reset mỗi member, quota cộng dồn ZIP và all-or-none publish | Agent39 đo budget JSON body; ở đây compressed/expanded bytes khác nhau và quota phải bao phủ nhiều member |
| Safety28 | Safety2 | Nhận action SQLITE_ATTACH ở authorizer khi main mode=ro | Câu SQL về UDF chỉ chọn rào chắn chung; đề này có statement/action cụ thể và đối chứng đọc aux thật |
| Safety31 | RAG42 | Chạy hai predicate ACL khác nhau khi deny=NULL | SQL38 kiểm NOT IN với NULL; đề này cần conjunction explicit-allow/confirmed-no-deny theo contract đã chốt |

Giữ coverage delivery vector trong bài giảng: thay câu trùng không xóa thực hành injection qua retrieval/tool/citation. Các đề này còn cần module chuẩn bị tại `injection-boundaries.md` và `sqlite-ticket-lab.md` trước `safety-ethics-checkpoint`; chưa tự nhận có prerequisite chỉ vì file đã tồn tại.

## Native: 5 oracle, 35 kiểm tra biên

**Redirect.** HTTPX0.28.1 thật với hai HTTP server loopback khác port. Đối chứng auto-follow: A1/B1; runner manual-check: A1/B0. Kiểm relative Location về `/final`, loop bounded3 request khi max_hops2, thiếu Location, userinfo bị từ chối trước request. Các serve_forever thread được shutdown/close/join, còn0. Không gửi credential hoặc context thật, proxy env bị tắt. [HTTPX redirect](https://www.python-httpx.org/quickstart/#redirection-and-history) mô tả follow mặc định tắt và cách bật. Chưa kiểm DNS/IP pinning, TLS, proxy egress, mọi loại URL/header forwarding, body quota hoặc deadline tuyệt đối; đây chưa là SSRF defense production.

**Citation.** Text `X😀Y` có6 UTF-8 byte; range[1,5) là emoji, [1,2) fail strict decode. Kiểm version sai, quote sai, bounds âm/quá dài/rỗng/đảo/bool. Không dùng errors=ignore/replace để nhận citation đúng. [Unicode Python](https://docs.python.org/3.14/howto/unicode.html) phân biệt text/encoding. Range đúng chưa chứng minh claim được nguồn hỗ trợ hoặc cho dữ liệu quyền thực thi; metadata version giả định lấy từ kho nguồn tin cậy.

**ZIP.** Hai member DEFLATE12KiB, ZIP thực nhỏ hơn1KiB. Tổng24KiB vượt20KiB; explicit read ở vòng Python dừng khi nhận quota+1 byte để phát hiện overflow, publish spy0. Đối chứng quota đúng24KiB nhận đủ hai member, member rỗng tại quota0; kiểm budget âm/bool và chunk0. [zipfile pitfalls](https://docs.python.org/3.14/library/zipfile.html#decompression-pitfalls) cảnh báo resource exhaustion. Quota này giới hạn byte mà pipeline nhỏ nhận/publish; **không** chứng minh mọi buffer nội bộ decoder, CPU hoặc metadata allocation bị chặn. Chưa kiểm nested ZIP, CRC hỏng, archive rất nhiều entry, directory traversal hoặc extract filesystem; không extract file nào. Dữ liệu staging được bỏ nếu quota fail, không trả partial member vào index.

**SQLite ATTACH.** Hai file DB thật trong TemporaryDirectory, dữ liệu giả. Connection main mode=ro vẫn ATTACH/read aux khi chưa có callback gate. Connection mới cached_statements0, authorizer trả SQLITE_DENY cho SQLITE_ATTACH, vẫn đọc main được, không có aux trong database_list sau lỗi. [Python set_authorizer](https://docs.python.org/3.14/library/sqlite3.html#sqlite3.Connection.set_authorizer) và [SQLite action codes](https://www.sqlite.org/c3ref/c_alter_table.html) xác định action24. Hash hai DB không đổi, directory tạm được dọn; không đụng app D1. Gate chỉ chặn ATTACH là phép kiểm cô lập, chưa là SQL sandbox/OS permission boundary cho mọi UDF/extension/query.

**ACL NULL.** SQLite thật trả Q1[A],Q2[A,C]; NULL=0 và NULL=1 đều cho NULL, COALESCE(NULL,0)=0 cho1. Explicit deny B chặn, unknown allow E không được cấp, giá trị ngoài contract2 không thành allow1. [SQLite expressions](https://www.sqlite.org/lang_expr.html) hỗ trợ ngữ nghĩa NULL; query không tự xác thực nguồn ACL hoặc giải quyết mọi policy combining. Contract bài yêu cầu allow1 AND deny0, không gán policy này cho mọi hệ thống.

## Grade, render và trạng thái

Hàm grade thật được tách từ Worker bằng TypeScript VM, kiểm10 response/question = **50 probe**; chưa kiểm Worker route/auth/D1. Exam thật qua API fixture kiểm ba viewport/hai theme = **30 presentation**, so stem/options/explanation và không tràn document. Xem trực tiếp5 ảnh mobile; floating chat có thể che vùng dưới khi cuộn, chưa nghiệm thu mọi control/thiết bị thật/assistive technology. Không gọi model hoặc ghi DB app.

Lần render đầu phát hiện danh sách ACL nối liền sau dấu phẩy gây text overflow ở390px. Đã thêm khoảng trắng giữa các hàng, giữ dữ liệu oracle; lưu draft/receipt/ảnh lỗi tại `before-ACL-list-spacing-fix/` rồi chạy lại native/grade/render với SHA mới. Không đổi code renderer hoặc bỏ assertion overflow.

Sau đợt này, [catalog14](question-cross-bank-draft-progress-14.json) ghi **42/42 target bổ sung có nháp**, cộng29 nháp cũ thành **71 đề xuất**. Có37 chủ đề bổ sung đã dạy; năm chủ đề mới ở đây chưa có module chuẩn bị. Map08 chỉ66 đề trước, không tự nhận71. Native so đủ350 câu live và66 ID đề xuất cũ; script Node kiểm71 proposed ID/collision/normalized stem. `validate` và `content:check` phải đạt trước chốt receipt. Difficulty safety giả định vẫn8/25/7 sau mọi đề, không nâng nhãn cho đủ quota. Các câu thay chưa duyệt/áp dụng, ID live vẫn giữ nguyên.

## ID cũ → đề xuất mới

<!-- Table appended directly from native mappings. -->

| Target | Old ID | Proposed ID | Difficulty |
|---|---|---|---|
| safety#9 | s_fcea734fa3d4e036 | s_8b1e7d526e4df2c2 | 2 -> 2 |
| safety#20 | s_f58efac79535a5e3 | s_39fb0ccccc1d947f | 2 -> 2 |
| safety#34 | s_9306ef17ed5f7d54 | s_7bba593b656d4348 | 3 -> 3 |
| safety#28 | s_0c144dc80e8148d4 | s_1fac3bbf4ab0ad27 | 2 -> 2 |
| safety#31 | s_20041191868c9062 | s_f41847dc4b5b3c52 | 2 -> 2 |
