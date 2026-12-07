# Review SQL/NoSQL, index và storage engine

Ngày 2026-12-04. Đọc đủ ba bài: `sql-nosql` (7 step/2 check), `indexes`
(8/3), `storage-engines` (8/3): **23 step, 8 check**. Đối chiếu thêm tám câu
đầu của `questions/data.yaml`; không coi đây là review toàn bộ ngân hàng.
Đây là báo cáo phát hiện và đề xuất, chưa sửa bài giảng, check, câu hỏi hoặc ID.
Blueprint/track point vẫn chờ duyệt.

## SQL hay NoSQL: review từng bước

| Step | Kết luận | Phần cần sửa/bổ sung khi được duyệt |
|---|---|---|
| 1. Bắt đầu từ access pattern | Giữ | Thêm ví dụ đơn hàng: tra theo mã đơn, tìm theo khách, trừ kho cùng tạo đơn; nêu consistency và failure mode cần đáp ứng |
| 2. Relational | Cần giới hạn | Bảng không tự động được chuẩn hóa chỉ vì dùng SQL. Transaction phụ thuộc engine, isolation và ranh giới giao dịch; SQL cũng hỗ trợ JSON |
| 3. Document | Giữ hướng tiếp cận aggregate; cần điều kiện | Một document có thể giúp lấy đủ một aggregate, nhưng không phải mọi read đều một lần hoặc mọi document đều denormalize. Ví dụ địa chỉ snapshot trong đơn khác địa chỉ khách đang cập nhật |
| 4. Key-value | Sai khi áp tuyệt đối cho sản phẩm được nêu | Mô hình get/put theo key hữu ích để nhập môn, nhưng Redis không chỉ hiểu blob và DynamoDB không chỉ có ba thao tác. Bỏ khẳng định không thể truy vấn nội dung value và tự động rất nhanh/dễ scale |
| 5. Wide-column | Cần giới hạn theo engine | Giữ partition key/access pattern. Khả năng và tốc độ ghi phụ thuộc phân bố key, replication, consistency, batch và dung lượng; không dùng tên họ dữ liệu làm cam kết latency |
| 6. Quy tắc chọn | Giữ mặc định thực dụng; bổ sung trade-off | SQL không đồng nghĩa chỉ một node; NoSQL không tự giải quyết đa vùng. Đo latency, throughput, chi phí vận hành và consistency trước khi thay hệ |
| 7. Tóm tắt | Cần đồng bộ với các bước trên | Polyglot persistence thêm replication, đồng bộ, backup và vận hành; không khuyến khích thêm database chỉ vì mỗi họ có một ưu điểm |

[Redis data types](https://redis.io/docs/latest/develop/data-types/) có các kiểu
cấu trúc như hash/list/set. [DynamoDB transactions](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transaction-apis.html)
có thao tác nhóm nhiều hành động cùng thành công hoặc thất bại. Hai tài liệu này
đủ để bác cách mô tả mọi key-value chỉ hiểu blob và không có transaction đa item;
không có nghĩa mọi sản phẩm hỗ trợ cùng API hoặc isolation. Chưa gọi Redis/AWS thật.

Fixture SQL đã chạy trên SQLite riêng:

- Hai JSON có field khác nhau vẫn lưu trong cột được kiểm `json_valid`; truy vấn
  trả `VN/array` và `DE/null`. Đây là ví dụ SQL chứa JSON linh hoạt, không kiểm MongoDB.
- Trừ kho rồi thêm đơn, gây lỗi có chủ ý trước commit và rollback: stock=1, orders=0.
  Lần commit thành công: stock=0, orders=1. UPDATE có điều kiện khi hết kho ảnh hưởng
  0 dòng. Chưa kiểm nhiều transaction cạnh tranh hoặc overselling phân tán.

## Index: review từng bước

| Step | Kết luận | Phần cần sửa/bổ sung khi được duyệt |
|---|---|---|
| 1. Full scan | Cần giới hạn ví dụ | Với mô hình bảng thường và không có access path phù hợp, quét bảng là cách khả dĩ; không suy mọi engine luôn đọc đủ 100 triệu dòng cho mọi dạng query |
| 2. B-tree | Giữ trực giác tìm theo cây | O(log n) mô tả số bước tìm kiếm; 3–5 tầng không phải số physical I/O được bảo đảm. Fanout, kích thước key, cache và số dòng trả về có ảnh hưởng |
| 3. Lấy dòng thật | Cần nêu engine | Mô hình secondary index → heap hợp PostgreSQL. Không phải mỗi dòng luôn một I/O riêng; các dòng có thể cùng page/cache. InnoDB dùng primary key để tìm clustered index |
| 4. Range/ORDER BY | Cần điều kiện | Xét thứ tự cột, hướng sort, collation/operator và chi phí planner. LIKE prefix không tự được index hỗ trợ trong mọi cấu hình |
| 5. Composite/leftmost | Khẳng định tuyệt đối sai | Dạy prefix liên tục làm cơ sở, sau đó phân biệt full index scan và skip-scan. Không viết thiếu cột đầu thì index hoàn toàn vô ích |
| 6. Covering | Thiếu điều kiện quan trọng | Với PostgreSQL, chứa đủ cột là điều kiện cho index-only scan; visibility map/MVCC quyết định có cần heap fetch. INCLUDE không tự bảo đảm heap fetch=0 |
| 7. Selectivity | Cần sửa cardinality thành selectivity của predicate | Boolean có hai giá trị vẫn có thể rất lệch phân bố. Partial/covering index hoặc ORDER BY có thể hữu ích; không dạy cardinality cao là điều kiện bắt buộc |
| 8. Chi phí ghi | Giữ trade-off | Nêu index liên quan phải duy trì, dung lượng/bộ nhớ và chi phí thực cần đo. Không suy một opcode thêm tương đương mức chậm cố định |

Tài liệu [PostgreSQL multicolumn indexes](https://www.postgresql.org/docs/current/indexes-multicolumn.html)
mô tả skip-scan và vai trò điều kiện bằng trên các cột đứng đầu. Cần xét toàn bộ
workload khi chọn thứ tự; không loại một index chỉ vì cột ít giá trị đứng đầu nếu
truy vấn đang ràng buộc bằng cả hai cột đầu.

[PostgreSQL index-only scans](https://www.postgresql.org/docs/current/indexes-index-only-scans.html)
giải thích secondary index tách heap và visibility map. [InnoDB clustered/secondary indexes](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html)
mô tả dữ liệu hàng trong clustered index và primary key trong secondary index.
Không dùng một sơ đồ heap để khẳng định layout chung cho hai engine.

## Query plan thực tế đã quan sát

`practice/check_sql_index_assumptions.py` chạy SQLite 3.50.4, tắt automatic index,
tạo bảng/index thật và chạy ANALYZE. Không ép planner bằng INDEXED BY.

| Fixture | Kết quả quan sát | Giới hạn |
|---|---|---|
| 8.000 dòng, 4 country, index `(country,city,age)`, chỉ lọc city | `SEARCH ... (ANY(country) AND city=?)`, 4 dòng khớp | Có một trường hợp skip-scan thực; không hứa mọi phân bố/planner đều chọn |
| Chỉ SELECT country/city/age so với SELECT payload | Truy vấn đầu có `USING COVERING INDEX`, truy vấn sau không covering | Kiểm SQLite; không dùng làm bằng chứng visibility map của PostgreSQL |
| 5.000 dòng, 25 active, partial index trên id WHERE active=1 | `SCAN flags USING INDEX idx_rare_active`, 25 dòng | Đây là partial index phục vụ boolean hiếm; không chứng minh mọi index đơn trên boolean đều nhanh |
| Hai index `(customer_id,status,created_at DESC)` và `(status,customer_id,created_at DESC)` | Thử từng index riêng: cả hai SEARCH bằng customer/status, trả cùng 20 dòng, không temp B-tree sort | 30.000 dòng synthetic, không benchmark bảng 200 triệu dòng, không kết luận chi phí hai index bằng nhau cho mọi workload |
| EXPLAIN INSERT trước/sau thêm index | IdxInsert từ 0 lên 1 | Minh họa công việc duy trì index, không đo độ trễ |

[SQLite optimizer overview](https://www.sqlite.org/optoverview.html) có mô tả
skip-scan/covering và ảnh hưởng thống kê. Kết quả trong bảng trên lấy từ lần chạy
cục bộ, không phải số hiệu năng sao chép từ tài liệu. Summary đang hứa nhanh
“hàng nghìn lần” nên đổi thành mô tả có điều kiện hoặc kèm benchmark cụ thể.

## Storage engine: review từng bước

| Step | Kết luận | Phần cần sửa/bổ sung khi được duyệt |
|---|---|---|
| 1. Storage engine | Cần mở phạm vi | Engine không chỉ nằm dưới SQL. Phân biệt kiểu dữ liệu/SQL API với cách lưu vật lý; B-tree/LSM không mô tả đủ mọi thành phần database |
| 2. Sửa page tại chỗ | Cần sửa mô hình quá trực tiếp | UPDATE không đồng nghĩa lập tức ghi đè page xuống đĩa. Dạy buffer/cache, logging và flush/checkpoint; phân biệt heap của PostgreSQL với InnoDB clustered index |
| 3. WAL/crash | Cần nêu ranh giới bền vững | Phân biệt log record trong RAM, WAL durable, dirty page và commit. Độ bền còn phụ thuộc chế độ sync và hạ tầng; không biến “có WAL” thành bảo đảm không mất dữ liệu |
| 4. Memtable | Giữ luồng chính; bỏ cam kết tốc độ | WAL/flush/compaction và thiết bị vẫn tốn I/O. Có cấu hình tắt WAL hoặc không sync mỗi write; tốc độ/độ bền phải đi cùng điều kiện |
| 5. SSTable | Giữ immutable/tombstone | Bản mới không sửa trực tiếp SST cũ; thời điểm bản cũ được bỏ phụ thuộc snapshot/replication và chính sách engine |
| 6. Compaction | Giữ write amplification | Không xóa tombstone chỉ vì qua một thời gian bất kỳ. Cần điều kiện an toàn riêng của engine; compaction có thể tạo write stall và ảnh hưởng tail latency |
| 7. Đọc/Bloom | Giữ trực giác bỏ qua file | Bloom đúng cấu hình có thể báo nhầm có; “không có” chỉ đúng trong tập filter đại diện và các giả định thuật toán. Không bỏ qua block cache, index hoặc range scan |
| 8. Chọn workload | Cần thay khẩu quyết tuyệt đối | B-tree đọc/LSM ghi là gợi ý ban đầu. Transaction không độc quyền B-tree; cần đo point/range, tỷ lệ update, amplification, p99 và chi phí vận hành |

[RocksDB overview](https://github.com/meta/rocksdb/wiki/RocksDB-Overview) mô tả
memtable, WAL có thể cấu hình và transaction. Tài liệu giúp xác định phần cần
giới hạn; chưa chạy RocksDB/LSM engine trong đợt này.

`practice/check_wal_process_crash.py` tạo SQLite WAL riêng với synchronous=FULL,
tắt auto checkpoint trong process con. Process con commit dòng 1, mở transaction
ghi dòng 2 rồi `os._exit(23)`, không đóng connection bình thường. Quan sát:

1. Process trả đúng exit 23; WAL còn 4.152 byte.
2. Hash file database chính chưa đổi so với trước process con ghi.
3. Mở lại chỉ thấy `(1, committed)`; không có dòng 2 chưa commit.
4. integrity_check=ok, checkpoint không busy; connection đóng và thư mục fixture được dọn.

[SQLite WAL](https://www.sqlite.org/wal.html) mô tả commit có thể xảy ra trong
WAL trước khi checkpoint cập nhật file chính, cùng đánh đổi của chế độ sync.
Ví dụ này chứng minh khôi phục sau **crash tiến trình** trong cấu hình đã chạy;
không kiểm mất điện, crash host, fsync giả, replication, PostgreSQL hay LSM.

## Tám check cuối bài

| Bài/check | Quyết định review |
|---|---|
| SQL/NoSQL 1: đặt hàng và transaction | Đáp án relational hợp các lựa chọn; sửa why vì không thể khẳng định mọi key-value thiếu transaction đa key |
| SQL/NoSQL 2: denormalize | Giữ ý chi phí cập nhật dữ liệu dùng chung; bổ sung ví dụ snapshot địa chỉ để không coi mọi bản sao khác nhau là lỗi |
| Index 1: thiếu country | Cần ghi rõ mô hình prefix đang xét và ngoại lệ skip-scan; “không tận dụng tốt” vẫn phụ thuộc dữ liệu |
| Index 2: boolean | Chỉ giữ khi nói predicate khớp phần lớn bảng; bổ sung phản ví dụ nhóm hiếm, không suy cardinality=2 luôn selectivity thấp |
| Index 3: covering | Sửa lợi ích thành có thể giảm heap access, nêu visibility map khi nói PostgreSQL |
| Storage 1: LSM ghi | Giữ memtable/flush theo lô, thêm WAL/sync/compaction; không hứa luôn nhanh hơn |
| Storage 2: Bloom | Giữ nguyên lý một phía trong giả định thuật toán; nói rõ filter của từng file, không phải trả lời toàn database |
| Storage 3: workload | Phương án luồng sự kiện hợp nhất trong lựa chọn đã có; không coi đây là benchmark hay lời khuyên bỏ qua read workload |

## Ba câu ngân hàng cần quyết định

Chi tiết đề thay và ID ở [question-review-decisions.md](question-review-decisions.md).
Chưa áp dụng đề xuất nào.

| Câu trong data.yaml | Vấn đề | Đề xuất |
|---|---|---|
| Q3 `s_7ade7aade653b6d6` | Hai phương án dùng được với đúng truy vấn hai equality đã nêu; lý do loại status đứng đầu không đúng | Giữ stem/ID, thay distractor `(status,customer_id,created_at)` bằng `(status,created_at)` và sửa explanation |
| Q4 `s_73123a5ddb1f460b` | Không thể loại khả năng thu hẹp tìm kiếm qua skip-scan bằng stem hiện tại | Đề stem giới hạn prefix liên tục, bỏ qua skip-scan; đổi stem cần duyệt ID riêng |
| Q6 `s_3c9364fe89d52584` | Đáp án hứa INCLUDE tự loại mọi heap read | Giữ stem/ID; sửa phương án đúng và explanation thành có điều kiện visibility map |

Q5 đã nói 99% false và lọc false nên giữ lập luận khớp nhiều dòng; phản ví dụ
partial index cho nhóm hiếm không bác Q5. Q1 cần nêu dưới 1 ms là mục tiêu phải đo,
không phải bảo đảm sản phẩm. Q2 chọn database có ACID là hợp lý. Q7 về LSM và Q8
Bloom cần cùng giới hạn như bài học. Chưa thay đáp án hoặc bất kỳ source row nào.

## Bằng chứng và trạng thái

## Cập nhật source-only ngày 2026-12-07

Đã áp dụng sửa nội dung không đổi ID cho `learn/sql-nosql.yaml`,
`learn/indexes.yaml`, `learn/storage-engines.yaml` và giải thích câu Q3/Q6 trong
`questions/data.yaml`. Các phần cập nhật giới hạn cam kết quá rộng về SQL/NoSQL,
aggregate document, throughput wide-column, MVCC visibility map, WAL sync và
LSM throughput; thêm ví dụ/chỉ dấu cần đo để người học tự phân biệt trường hợp.
Q3 giữ stem/ID/options đúng, nhưng distractor không còn bị loại sai chỉ vì
`status` có cardinality thấp. Q6 nói rõ index-only scan có thể phải thăm heap.
Q4 vẫn giữ nguyên ID và nguồn vì thay stem cần duyệt riêng.

Chạy lại validate, content check và các fixture/runtime phù hợp sau khi lô này
hoàn tất; kết quả được ghi vào validation hiện hành. Chưa seed/deploy.

- `practice/runtime-evidence/sql-index-assumption-check.json`: query plan, dữ liệu
  trả về, JSON và transaction thực; hash của ba learn và file câu hỏi.
- `practice/runtime-evidence/wal-process-crash-check.json`: exit process, WAL,
  recovery và cleanup.
- Hai fixture có ghi database SQLite riêng. **D1/database dự án không bị ghi**;
  không diễn đạt thành không có thao tác ghi DB nào.
- Ledger tích lũy: **11/30 learn, 87/233 step** đã đọc và ghi phát hiện, chưa
  nghiệm thu kỹ thuật. Nguồn ba bài và mọi thẻ/câu hỏi không đổi trong lô này.
- `npm run validate` và `npm run content:check` đều exit 0; log riêng của lô là
  `practice/runtime-evidence/data-storage-validate.log` và `data-storage-content-check.log`.
- Bản phát hành `da24ea8` trước lô review này chỉ đưa sửa hiển thị lên production;
  không bao gồm các đề xuất kỹ thuật ở báo cáo này. Lô này không seed/deploy.
