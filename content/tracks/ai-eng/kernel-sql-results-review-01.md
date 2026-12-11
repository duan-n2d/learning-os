# B4: mã chuỗi và result bag

Đã review hai khoảng thiếu rồi thêm [bài thực hành riêng](library/sql-result-contracts.md), không dồn thêm vào lab ticket 95 phút. Bài mới chia hai phiên: dự đoán ID khớp trong SQLite, rồi phát hiện sai multiplicity dù cardinality và set giống nhau. Có dữ liệu, SQL/Python chạy độc lập, expected/actual, bài biến đổi và gợi ý khi kẹt.

Thêm hai lesson 25 phút trước sql-execution-evaluation và sql-apps-checkpoint: sql-code-identity, sql-result-bags. Giữ nguyên cả 73 đối tượng lesson cũ, thứ tự tương đối, chapter và mốc cũ. Hiện 75 lesson, 40 library, 30 learn; 39 library cũ giữ nguyên. Tăng 50 phút học trong path; 35 phút đọc nằm trong hai phiên, không cộng lần nữa. Thực hành thêm 35–50 phút là ước lượng, chưa đo người học; chưa đối soát lại toàn quỹ giờ track.

## Nội dung đã kiểm

SQLite 3.50.4 trong Python local xác nhận: với code TEXT COLLATE BINARY, bind integer 1 chỉ khớp mã "1"; bind text "01" khớp mã "01"; CAST cột sang INTEGER gộp "01"/"1"/"001". Có thêm real 1.0, NULL, literal comparison, tám biến đổi số 0 đầu, mã "1x" và cột NUMERIC để tránh dạy quy tắc quá rộng. Chỉ database trong bộ nhớ, không D1/warehouse.

Bag có gold east/open hai lần, west/closed một lần; query join sai đảo counts nhưng vẫn có ba hàng và cùng set. Counter tìm thiếu một east/open, thừa một west/closed. Chạy 7.225 cặp bag độ dài 0–3 từ bốn tuple gồm NULL/chuỗi rỗng, kiểm đảo thứ tự và bảy input sai schema. Bộ so cố ý giới hạn hai cột text/NULL, không tự chấm mọi kiểu SQL hoặc biết lineage từng ticket.

Đối chiếu nguồn chính thức: [SQLite datatype/affinity](https://www.sqlite.org/datatype3.html), [CAST](https://www.sqlite.org/lang_expr.html#cast_expressions), [Python Counter](https://docs.python.org/3/library/collections.html#collections.Counter). Đã kiểm URL HTTP 200; code được chạy bằng engine local, không suy tương đương mọi engine/dữ liệu.

## Hai đề chưa áp dụng

| Câu thay | Câu giữ | ID hiện tại → đề nghị | Kỹ năng |
|---|---|---|---|
| Text-to-SQL31 | LLM25 | s_80f306c3ae88f51c → s_30a44e4a630f9264 | Tính ID khớp từ DDL/kiểu parameter/CAST |
| Text-to-SQL35 | Text-to-SQL12 | s_535a5d6e8b8c779e → s_a3c76519389a3845 | Tính bag thiếu/thừa khi set và cardinality cùng bằng |

[Draft04](question-kernel-replacement-drafts-04.json) giữ difficulty 2/3 của hai câu cũ. Câu31 khác giữ leading zero ở Python/CSV, parameter value-vs-identifier và integer division. Câu35 khác gọi tên execution accuracy hoặc nhận diện fanout: phải tính counts/output cụ thể. RAG37 đếm nguồn phân biệt nên cũng khác oracle bag có multiplicity. Đây là phân biệt kỹ năng của hai nháp, chưa phải chứng minh toàn ngân hàng hết trùng.

[Map14](question-draft-assessment-map-14.md) có 79 nháp chưa áp dụng, hai hàng mới trước sql-apps-checkpoint, ba graph vẫn tùy chọn. Không lọc chapter ở runtime. [Catalog05](question-kernel-draft-progress-05.json) ghi tám target kernel đã viết/dạy, 30 chưa viết. Giữ SHA của 77 nháp trước và full payload/ID của 350 câu đang dùng; 324 thẻ không đổi.

## QA và giới hạn

[Native evidence](practice/runtime-evidence/kernel-sql-results-review-01/native.json): hai khối Python hiển thị chạy độc lập, SQLite thực và các phép kiểm nêu trên. Hàm grade/normalize thực của Worker qua 20 probes cho hai đề; không phải kiểm Worker HTTP/auth/D1 hoặc model.

Render mới sáu lượt bài đọc (390/844/1440 × sáng/tối), sáu lượt Focus, hai viewport đầu phần, 12 lượt câu hỏi. API fixture được chặn, không gọi model/ghi dữ liệu. Đã xem ảnh hai phần bài, Focus mobile và câu hỏi mobile; bảng/code rộng cuộn ngang trong khung. Chưa kiểm thiết bị vật lý hoặc accessibility toàn diện. Không có Mermaid mới.

Chain giảng dạy phase21 gắn SHA source, helper và bằng chứng; reader v3 giữ nguyên reader/receipt cũ và chỉ thêm phạm vi bài/path B4 này. validate và content:check đạt. Không seed/deploy, không thay stem/ID đang dùng, chưa nghiệm thu toàn track hoặc giải quyết 23 thẻ cũ chờ duyệt.
