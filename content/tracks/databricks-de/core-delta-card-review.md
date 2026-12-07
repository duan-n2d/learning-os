# 30 thẻ Delta được đọc/review — chưa sửa

Giữ front/ID nguồn; nhận xét pending, không nhận nội dung deck đã đạt.

| # | Front | ID | Nhận xét |
|---|---|---|---|
| 1 | ACID trong Delta Lake nghĩa là gì? | `s_4da8c594b382e30f` | ACID không bảo đảm mọi business invariant; durability phụ thuộc supported storage/protocol, không chống mọi external deletion. Giới hạn transaction từng bảng. |
| 2 | Delta transaction log (_delta_log) | `s_97b681163747505f` | Classic JSON/Parquet checkpoint là mô hình nhập môn; không hard-code cứ10 commits hay chỉ một file cho mọi protocol. Reader phải hiểu table features. |
| 3 | Optimistic concurrency control trong Delta | `s_c544eabcbb0c9199` | Conflict behavior theo isolation/runtime/file/row-level concurrency; chưa native concurrent-writer test. Không hứa mọi khác partition/file luôn thành công. |
| 4 | Schema enforcement | `s_36a21562d7c71ef6` | Schema enforcement khác business quality; casts/evolution/nullable và engine feature có điều kiện. Không chỉ dựa schema để nhận row đúng. |
| 5 | Schema evolution với mergeSchema | `s_99f2afa2b05894ae` | Giữ explicit mergeSchema thêm cột; kiểm reader/sink contract và feature/type widening. Không khuyến nghị auto evolution toàn session không kiểm soát. |
| 6 | overwriteSchema | `s_037caa94cf9479d7` | Overwrite schema thay schema/data theo scope write, không chuyển type an toàn tự động. Phải kiểm downstream dependencies và backup/rollback. |
| 7 | Time travel bằng version và timestamp | `s_21b5478784a1d60f` | Giữ cả log và data retention; timestamp/version cố định phải có fixture. Native lab kiểm old snapshot, không chạy Databricks SQL time travel. |
| 8 | RESTORE TABLE | `s_e847bfe8d27ad7c0` | RESTORE tạo commit mới đúng, không backup độc lập hoặc rollback ngoại tác. Streaming/CDF downstream có thể xem thay đổi như data mới. |
| 9 | delta.logRetentionDuration vs delta.deletedFileRetentionDuration | `s_d110cf8d19eb53a2` | Giữ phân biệt log30/data7 mặc định theo docs, nhưng effective retention/features phải kiểm. Không lấy log còn là đủ đọc historical data. |
| 10 | VACUUM DRY RUN | `s_e6fa33d813151edd` | DRY RUN không xóa đúng; vẫn cần kiểm candidate/path/retention/active readers. Không coi dry-run list là kế hoạch purge đã được duyệt. |
| 11 | Vì sao không nên VACUUM với retention dưới 7 ngày? | `s_22c630d62b866699` | Giữ nguy cơ reader/history với retention ngắn; không dạy tắt guard như hướng xử lý thường. Product/table settings có thể thêm ràng buộc. |
| 12 | Small file problem | `s_a39ea535c8c564c2` | Small-file overhead đúng; giải pháp tùy workload/cost/engine. Compaction không tự sửa row count hoặc business duplicate. |
| 13 | Optimized writes và auto compaction | `s_540b70ca0dd42582` | Optimized write trước commit khác auto compaction sau write; managed defaults/settings đổi theo runtime/UC. Chưa chạy native Databricks flags. |
| 14 | Data skipping và file statistics | `s_4bb3e07d7e85f10f` | Mốc32 cột không là mọi UC managed tables/predictive stats; cần version/table config và measured pruning. Stats không tự sắp xếp file. |
| 15 | Partitioning vs liquid clustering — khi nào dùng? | `s_713285343fc52fb4` | High-cardinality partition nguy hiểm, liquid keys linh hoạt; đổi key không đồng nghĩa dữ liệu cũ đã cluster mà không maintenance/rewrite. |
| 16 | CREATE TABLE ... CLUSTER BY | `s_f264b641ce808a63` | Giữ CLUSTER BY và incompatibility theo supported runtime; OPTIMIZE behavior/cost phải đo, không claim local delta-rs đã kiểm liquid clustering. |
| 17 | Automatic liquid clustering (CLUSTER BY AUTO) | `s_10a8fadf445fcdba` | CLUSTER BY AUTO cần supported managed UC/predictive optimization/runtime; không có UC lab nên chưa nghiệm thu snippet. |
| 18 | ZORDER BY có nhược điểm gì so với liquid clustering? | `s_198674450ba44b6a` | So ZORDER/liquid theo workload và maintenance thực; bỏ luôn tốn kém hơn như luật chung nếu không benchmark. |
| 19 | MERGE INTO — các mệnh đề | `s_de4f26f5ec895976` | Snippet chèn unmatched DELETE và không chặn stale update. Native lab tái hiện; cần version/tombstone/source dedup và không anti-delete theo partial batch. |
| 20 | MERGE dùng cho upsert (SCD Type 1) | `s_8898241dd4b36b5b` | Pure SCD1 upsert đúng khi source key/version được kiểm. Duplicated match semantics khác theo DBR/WHEN conditions, không mọi multiple match đều cùng lỗi. |
| 21 | Insert-only merge để dedupe | `s_ef6af3c6ab111226` | Insert-only merge không dedup các duplicate mới ngay trong source batch nếu target chưa có; dedup batch trước và kiểm key. foreachBatch cần idempotency cả sink path. |
| 22 | Change Data Feed — bật và đọc | `s_1ff9e7107491de18` | CDF bắt đầu khi bật, còn retention/start version/compatibility. Chưa chạy CDF trong lô này; đừng coi dữ liệu change feed tồn tại vô hạn. |
| 23 | Cột metadata của CDF | `s_e67509cb3856cf6d` | Giữ metadata/pre-post image phân loại; downstream phải chọn loại sự kiện đúng, không SUM cả preimage/postimage thành doanh thu trùng. |
| 24 | NOT NULL và CHECK constraint | `s_326f7c94d599d7ca` | NOT NULL/CHECK có enforcement theo supported Delta engine; CHECK amount>0 với NULL có thể khác NOT NULL. Cần test null và add constraint trên data cũ. |
| 25 | PRIMARY KEY / FOREIGN KEY trên Databricks | `s_eb5f5c6f61b1d82c` | PK/FK informational trong UC đúng scope, không là unique validation pipeline. Generated/identity có ràng buộc riêng, tránh câu chỉ hai constraints bao quát mọi invariant. |
| 26 | Generated columns và identity columns | `s_a1485e2c3a620a10` | Identity không gapless/order-of-business-event; generated expression có support limits/concurrency. Chưa Databricks runtime test hai feature. |
| 27 | CTAS vs DEEP CLONE vs SHALLOW CLONE | `s_148cb26cb91ddd50` | Clone không copy transaction history như backup đầy đủ; shallow lifecycle/UC behavior có khác. Cần kiểm quyền/retention độc lập trước dùng làm backup. |
| 28 | CONVERT TO DELTA | `s_269958c333b97224` | Conversion tại chỗ cần format/schema/partition và UC support; không tác động thư mục user khi chưa có fixture/backup. Không native test CONVERT ở đây. |
| 29 | Deletion vectors | `s_1db4d7d8c4b99bc0` | Deletion vectors cho thấy MERGE không luôn rewrite toàn file ngay. Reader protocol support cần thiết, performance improvement không tự bảo đảm mọi workload. |
| 30 | DROP TABLE với managed table Unity Catalog | `s_2660687fdfb15068` | DROP/UNDROP scope UC/table type và retention hiện hành, không thời hạn khoảng7 ngày chắc chắn cho mọi table. Không chạy delete/drop trên dữ liệu thật. |
