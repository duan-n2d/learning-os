# B4 SQL: chuẩn bị cho bảy đề nháp xuyên bank

Đã sửa [SQL lab](library/sqlite-ticket-lab.md) và [SQL minimum](library/sql-minimum.md), giữ ID/slug và toàn bộ **bốn block Python, hai fence SQL cũ**. Thêm bảy block Python độc lập, có dữ liệu giả và kết quả đối chiếu; không sửa bank, path, learn, deck hoặc các file đề nháp. Bảy câu lô 02 vẫn chưa được duyệt/áp dụng.

| Bài | Phần thêm | Phân lượt đọc |
|---|---|---|
| SQL lab | WHERE/HAVING; EXISTS tương quan; ba loại COUNT với NULL; cast trước/sau chia; thứ tự timestamp có offset; LIKE literal-prefix | Ba lượt khoảng 20–25 phút: filter/grain, join/count/existence, type/time/pattern |
| SQL minimum | WAL, hai connection, BEGIN deferred khác first read; count/list trong cùng snapshot; explicit COMMIT và giới hạn quyền | Hai lượt: nền NULL/runner/eval, rồi snapshot sau SQL lab |

Giờ đọc metadata hai bài tăng **50 → 105 phút** (lab 30→65, minimum 20→40). Thực hành phần bổ sung dự kiến **90–150 phút**, tách riêng; chưa đo thời gian người học. Các lượt đọc là cách chia bài dài, không thêm năm lesson hay giả rằng đọc/chạy hết trong một focus 25 phút. Phân bổ tổng B4 cần được rà cùng blueprint sau các quyết định nội dung còn lại; không tự coi giờ metadata là bằng chứng mọi công việc đã vừa khung cũ.

Tái dùng [SQL grain/NULL của data-eng](/library/data-eng/b1-sql-grain-and-null) và [transaction ingestion](/library/data-eng/b1-ingestion-and-transactions) qua link tại chỗ cần dùng. Không chép lại toàn bài hoặc sửa source data-eng. Counterexample mới tập trung vào thao tác đề mới cần kiểm. Dùng các concept ai/text-to-sql, data/semantic-layer đã có; không tạo thêm concept chỉ để đặt tên từng toán tử.

## Thực hành và chuyển fixture

[Native receipt](practice/runtime-evidence/cross-bank-sql-prerequisite-review-02/native.json) chạy đúng **bảy block mới, bảy lượt chuyển query sang fixture đề nháp và 30 ca biên**, SQLite 3.50.4. Bốn block Python/hai fence SQL cũ giữ nguyên nội dung; không tuyên bố đã chạy lại phần cũ trong lô này.

- WHERE/HAVING dùng số liệu bài khác đề: hai order A=4+4 vẫn qua ngưỡng nhóm 7 dù từng dòng không qua. Query lấy từ bài chạy lại trên fixture đề ở ngưỡng 10 cũng khớp oracle; kiểm nhóm mới, input rỗng và aggregate sai trong WHERE.
- EXISTS: bài cho order của Q, đề cho order của A; query tương quan đúng cả hai. Orders rỗng, NULL key, khách ngoài tập và nhiều order cùng customer kiểm riêng; không tự nối theo tên cột hoặc nhân hàng như join.
- COUNT: bài có ba event của X, hai kind NULL; đề có hai event của A. Cả hai tách row/key/attribute; thêm event thật thiếu kind không được diễn giải thành không có event.
- Chia/cast: bài dùng 3/8, đề 2/5; query giữ đúng integer/REAL và vị trí cast. Kiểm số âm cắt về 0, zero denominator và SUM rỗng; không gán NULL thành tỷ lệ thành công.
- Timestamp: bài dùng ngày/giờ khác đề, cùng minh họa raw-text order khác instant order. Query của bài chạy trên dữ liệu đề bằng tên bảng lab moments; chỉ đổi tên bảng fixture events→moments, không sửa query để hợp expected. Kiểm cùng instant khác offset, tie ID và chuỗi không parse được. Không nhận mọi timestamp/DST/precision đều đã kiểm.
- LIKE: function từ bài áp vào prefix của đề; kiểm !, quote, %, _, prefix chung nhiều hàng, input rỗng và input không phải text. Fixture ASCII cùng case, không thay policy Unicode/collation.
- Snapshot: hàm bài chạy với T0/T1/T2 rồi A/B/C của đề, cho count 2/danh sách hai ID trước COMMIT và ba ID sau. Bổ sung lịch first-read sớm, đọc autocommit riêng và deferred-BEGIN chưa đọc. File temporary nằm trong thư mục tạo riêng đã kiểm scope; connection đóng trước cleanup. Đây là interleave hai connection trong một process, không phải race nhiều thread, benchmark hoặc kiểm mọi đường lock/error.

Các connection writer thuộc dữ liệu giả của lab, không phải quyền runner cho model. Không ghi DB ứng dụng/production, không gọi model hoặc đo SQL generation quality. Thêm giải thích Write-Ahead Logging sau lượt đầu; source/receipt trước giải thích được giữ trong before-WAL-explanation. Receipt cuối gắn source cuối.

## Render và chấm đề chưa áp dụng

[Library render](practice/runtime-evidence/cross-bank-sql-prerequisite-review-02/render.json): **12 presentation**, hai bài × ba viewport × hai theme. Mọi heading/code khớp, không page error hoặc tràn ngang toàn trang, code/table cuộn hết được. Đã xem hai ảnh mobile và kiểm lại bản cuối sau bổ sung WAL.

[Worker grading](practice/runtime-evidence/cross-bank-sql-prerequisite-review-02/draft-worker-grading.json): **70 probe** trên body grade/normalize thực từ worker/exam.ts. [Render bảy đề](practice/runtime-evidence/cross-bank-sql-prerequisite-review-02/draft-render.json): **42 presentation**, stem/bốn lựa chọn/explanation khớp, chọn đúng và nhận feedback qua API fixture. Đã xem bảy ảnh mobile. Không kiểm Worker HTTP/auth/D1 integration, độ phân biệt của đề trên người học, mọi hit target, thiết bị vật lý hoặc AT. Launcher chat còn có thể che một đoạn explanation ở vị trí cuộn đã chụp; chưa sửa app trong lô này và không nhận UI hoàn toàn không chồng lấp.

Validate/content:check và hai Node ID checker đạt: 350 câu hiện hành và 42 proposed ID, **0 ID hiện hành đổi**. Teaching chain hiện có **10 transition, 21/88 source đổi, 67 giữ nguyên** so với card first-pass; hai bài này đã nằm trong 21 bài đổi từ các lô trước nên không cộng thành 23. Không đổi ID thẻ/câu/bài. Chưa commit/seed/deploy hai bài sửa mới.

## Assessment và việc còn lại

[Map 03](question-draft-assessment-map-03.md) có **42 hàng proposal**, ba hàng graph tùy chọn. Bảy nháp SQL được gắn chính xác section cần đọc, sau SQL preparation/semantic layer/execution evaluation tương ứng, trước sql-apps-checkpoint. Các chủ đề prerequisite nay đã có bài/ví dụ; app vẫn chỉ lọc domain, chưa cưỡng chế chapter và chưa có sự duyệt stem/ID mới.

Vẫn còn **29 target thêm chưa có đề đầy đủ**. Projection difficulty SQL khi áp các nháp vẫn 8 dễ/26 trung bình/6 khó so bảng cũ 8/24/8: chưa giải quyết thiếu hai khó bằng việc đổi nhãn cho đẹp. Còn phải rà phân bố, mapping toàn 350 câu, các quyết định thẻ/stem và capstone theo phạm vi thực; toàn track chưa được nhận là không còn trùng ý hoặc hoàn tất.
