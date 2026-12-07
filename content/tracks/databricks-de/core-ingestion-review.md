# Review nền Delta/ingestion dùng chung — 2026-12-04

Lô này không chọn Associate/Professional hoặc lập blueprint. Đã đọc `delta-transaction-log` (9 step/4 check), `auto-loader-ingestion` (8 step/3 check), bốn library Delta/Auto Loader/medallion/PySpark, deck Delta30 thẻ, ingestion Q1–13 và processing Q1–14 (27 câu). Tất cả nhận xét/sửa đề xuất chưa áp dụng; source hiện có chỉ khác kiểm kê ở một sửa trình bày Auto Loader đã phát hành trước.

## Learn delta-transaction-log: từng bước

| # | Nhận xét |
|---|---|
| 1 | Parquet directory không tự cung cấp transaction/table protocol đúng. Câu không có cách rollback quá tuyệt đối nếu hệ thống bên ngoài có manifest/versioning; nên giới hạn thư mục plain Parquet trong ví dụ. |
| 2 | Giữ log quyết định active snapshot. Lab thực ghi thêm một Parquet orphan không có add action: Delta reader bỏ qua. Đừng dùng mọi add trong lịch sử để nhận file hiện vẫn active. |
| 3 | 20-digit JSON commit là minh họa classic file-based protocol. Protocol hiện có catalog-managed/coordinated commits; không mô tả mọi Databricks table chỉ cần tự ghi file kế tiếp. Atomicity phụ thuộc storage/protocol client được hỗ trợ. |
| 4 | OCC có điều kiện conflict/row-level concurrency/runtime/isolation. Chưa chạy hai writer đồng thời; không suy mọi khác file/partition đều chắc thành công hoặc client tự retry mọi lỗi. |
| 5 | Reconcile add/remove cùng metadata/protocol để có snapshot. Snapshot nhất quán từng bảng, không tự là batch nhất quán nhiều bảng hoặc dữ liệu nghiệp vụ đúng. |
| 6 | Checkpoint rút replay đúng; không chỉ một file Parquet hoặc luôn đúng mỗi10 commits. V2/sidecars/JSON checkpoint là protocol variants; native lab chỉ explicit classic checkpoint, không kiểm mọi loại. |
| 7 | Time travel cần log và data files còn đủ, không phải chỉ replay JSON bất kể retention. Fixed version5/date cũ phải có fixture/horizon; chưa chạy Databricks SQL DESCRIBE HISTORY. |
| 8 | MERGE công bố table transaction đúng; physical rewrite add/remove là một mô hình, deletion vectors có thể đổi cách cập nhật. Cần kiểm semantics matched/delete/not-matched và event ordering, không lấy atomic commit để nhận CDC đúng. |
| 9 | VACUUM bỏ file không cần cho current snapshot có thể làm hỏng history. Time travel còn phụ thuộc log retention/table features; không đồng nhất horizon chỉ với VACUUM. |

Check1 nên nói active add sau reconciliation, không bất kỳ add action trong lịch sử; check2/3 giữ ý chính nhưng giới hạn per-table/supported protocol. Check4 đã dùng có thể lỗi là phù hợp. Chưa sửa check hoặc nhận đã kiểm concurrently đọc/ghi trong Databricks.

## Learn auto-loader-ingestion: từng bước

| # | Nhận xét |
|---|---|
| 1 | Bài toán incremental files đúng; thêm file identity/immutability và phân biệt file dedup với record dedup. |
| 2 | Guide mặc định listing + useNotifications bỏ qua managed file events và thay đổi default theo runtime. Docs DBR18.1 ghi tự dùng events khi external location được cấu hình và không có option override; không áp default vĩnh viễn. |
| 3 | readStream cloudFiles là ý đúng. Trước copy-run cần source/table/schema/checkpoint paths, UC quyền và runtime hỗ trợ; không chỉ khai báo format là mọi tracking đã đủ. |
| 4 | Inference sampled, JSON/CSV strings mặc định đúng scope. Schema hints chỉ dẫn reader, không phải business cast/validation đảm bảo kiểu thật. Chưa chạy cloudFiles thật. |
| 5 | addNewColumns mặc định khi không supplied schema; supplied schema thường none, type widening có mode/runtime riêng. Rescued data không hứa giữ mọi corrupt record bất kể parser/drop/fail configuration. Sink Delta evolution phải tương thích source schema. |
| 6 | Exactly-once cần checkpoint bền, immutable source và sink/transaction phù hợp; foreachBatch/custom sink cần idempotency. Không hứa checkpoint bảo đảm mọi record/tác dụng ngoài chỉ xảy ra một lần. |
| 7 | AvailableNow xử lý backlog được xác định cho lần trigger, có thể nhiều micro-batches; file tới sau ranh giới lần chạy có thể chờ lần sau. Không bảo đảm mọi file tới đến lúc query dừng đều được nạp. |
| 8 | Auto Loader/COPY INTO so theo vận hành/schema/volume, không ngưỡng nghìn/triệu file như cutoff cứng. SQL read_files/streaming table cần supported environment và quyền. |

Check cloudFiles giữ. Check rescued data và checkpoint cần thêm các điều kiện trên; đáp án một file đúng một lần hiện quá rộng nếu file overwrite/force/recreated checkpoint/custom callback. Không dùng file-stream OSS Spark để nhận đã kiểm Auto Loader.

## Bốn library

### Delta Lake essentials

Giữ Delta log/retention/RESTORE/CDF/schema/constraints nhưng gắn version/protocol/UC scope. `RESTORE` là commit mới, không backup độc lập; CDF có retention và không được bật ngược quá khứ. Liquid clustering đổi key metadata không có nghĩa dữ liệu cũ tự đổi layout không cần maintenance; không hứa mọi đổi key luôn không rewrite.

Mẫu MERGE có ba vấn đề: DELETE không match vẫn vào INSERT; late update ghi đè newer version; physical delete mất version/tombstone nên late update có thể làm sống lại key. Native delta-rs đã tái hiện cả ba trên fixture tự sinh. Dedup nguồn cần source ordering/tie policy; `WHEN NOT MATCHED BY SOURCE` không dùng để xóa hàng loạt khi source chỉ là partial incremental feed. Duplicated-match behavior còn khác theo DBR và WHEN MATCHED conditions; không suy delta-rs behavior là DBR16 behavior. [MERGE](https://docs.databricks.com/aws/en/delta/merge).

Physical description cần scope classic file-based log: [Delta protocol](https://github.com/delta-io/delta/blob/master/PROTOCOL.md) có checkpoint variants và catalog-managed reader/writer rules. Lab orphan-file/checkpoint không chứng minh mọi UC managed table đọc được trực tiếp bằng delta-rs path.

### Auto Loader và COPY INTO

Giữ schema/checkpoint distinction và mode table nhưng bổ sung supplied schema/default none, hints vs casting, corrupt vs type mismatch và sink schema evolution. File notification classic khác managed file events; không copy tên option từ cloud/runtime khác rồi gọi là default. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema), [file events](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-events-explained), [DBR18.1 release](https://docs.databricks.com/aws/en/release-notes/runtime/18.1).

Exactly-once ở source/file+Delta sink không bằng record dedup hoặc external side-effect atomicity. Same payload trong hai file path có thể là hai input hợp lệ; overwrite/checkpoint reset/COPY force cần lifecycle/replay design. `schemaLocation`/checkpoint cần durable permissions và không nằm trong source scanner path. [FAQ](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/faq), [processing guarantees](https://docs.databricks.com/aws/en/ldp/best-practices/processing-guarantees). Chưa chạy cloudFiles/COPY INTO/read_files/Lakeflow runtime nên các SQL/SDK snippets chưa nghiệm thu.

### Medallion architecture

Giữ thiết kế tùy nhu cầu và Gold có thể là dimensional/features, không chỉ aggregate. Bronze append/replay phụ thuộc retention, deletion policy, source availability và lịch sử đủ; không hứa full-refresh luôn rebuild được.

Silver snippet CAST có thể ném lỗi trước expectation hoặc biến thành NULL theo ANSI/runtime; chỉ valid_id không bảo vệ amount/date/duplicate key. Cần try_cast/quarantine và deterministic event ordering trước CDC. Gold SUM phải kiểm grain/currency/business rules. Quyền `GRANT SELECT ON SCHEMA prod.gold` chưa đủ nếu thiếu USE CATALOG/USE SCHEMA; còn phải tránh broad grants ở bronze/raw. [UC privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference). Không giả lập UC authorization bằng local SQL grant khác engine.

### PySpark DataFrame essentials

Lazy evaluation hữu ích nhưng schema inference/planning có thể cần I/O; join không mặc định luôn shuffle vì có broadcast/bucketing/AQE. Built-in không luôn nhanh hơn mọi UDF trên mọi workload, dù thường là lựa chọn đầu để optimizer xử lý; phải đo supported operations/Photon fallback.

Window giữ latest theo customer_id/order_date có thể gộp mất các đơn khác của cùng khách, và tie date không có tiebreaker. Cần nêu grain trước partitionBy, source version/ingest sequence khi dedup. `initials(name)` lỗi với null/empty/whitespace; xác định null policy trước áp UDF. from_json/explode có thể mất empty-array rows hoặc không parse theo schema mong muốn; thêm malformed/empty/NULL fixtures. Append `saveAsTable` thiếu explicit Delta format không portable sang OSS Spark; overwrite là thao tác thay dữ liệu, cần scope target đúng.

Tái dùng nguyên tắc grain/join/version của data-eng, không chép bài nền. Lô này chỉ native Delta helper, chưa chạy UDF/JSON/window snippets của article; không nhận đã nghiệm thu mọi code chỉ vì library đã đọc.

## Thực nghiệm mới

[Runner](practice/check_delta_merge_reference.py), delta-rs1.7.0/pyarrow26.0.1, thư mục tạm tự sinh:

Runner dùng native Delta API tương đương các nhánh MERGE của ví dụ; không chạy
nguyên SQL trong bài trên Databricks. Bằng chứng chứng minh lỗi của logic nhánh
trên fixture, không chứng minh mọi khác biệt runtime/SQL đều tương đương.

- Target A=100/version10; Parquet orphan=999 không có Delta add bị reader bỏ qua.
- MERGE không guard chèn DELETE của keyD chưa tồn tại; late A/version9 ghi đè thành90; xóa A/version12 rồi nhận update/version11 lại tạo A=110.
- Phiên bản tham chiếu giữ tombstone+version: bỏ stale update, giữ deleted A/version12 trước event cũ, cho phép business update mới version13 thành130; replay cùngversion13 không update row. Quy tắc này giả định source version có thứ tự đáng tin, equal-version conflict/tombstone retention/PII lifecycle còn phải thiết kế.
- Object snapshot cũ vẫn đọc A100; explicit checkpoint ghi version hiện tại rồi reader đọc lại cùng rows. Chưa chạy concurrent writers, v2/catalog-managed protocol, Databricks SQL, CDF, Auto Loader hoặc UC.

Fixture được dọn; không user/prod data, D1 hoặc source edit. Không gọi helper này là pipeline CDC production đầy đủ.

## 27 câu được đọc

| Phạm vi | Kết luận |
|---|---|
| ingestion Q1–2 | Chọn Auto Loader/COPY retry đúng điều kiện mặc định; bổ sung immutable/file identity/sink lifecycle. |
| ingestion Q3 | schemaLocation đúng; giữ, tránh khuyến nghị dùng chung folder như bắt buộc. |
| ingestion Q4–6 | Reader evolution/rescue/inference đúng ý chính; sink evolution, corrupt records và hints cần scope. |
| ingestion Q7 | AvailableNow đúng lựa chọn; giữ, nêu ranh giới backlog trong bài giảng. |
| ingestion Q8–9 | Checkpoint và events đúng hướng; không hứa exactly-once ngoại tác hoặc listing không bao giờ dùng. |
| ingestion Q10–12 | cloudFiles/mergeSchema/read_files phù hợp; chưa chạy API Databricks, giữ source. |
| ingestion Q13 | Incremental theo checkpoint/load state, không record dedup tự động; bổ sung conditions. |
| processing Q1–2 | Not-matched insert đúng pure upsert; source duplicates cần ordering/dedup và DBR conditions, không mọi MERGE đều cùng lỗi. |
| processing Q3–5 | Replace/history/time travel/restore đúng hướng khi retention và target support đủ; chưa chạy DBR commands. |
| processing Q6 | Phiên bản10 ngày cũ không tự chắc mất file sau VACUUM; đề làm rõ file của version đã thành obsolete và bị xóa. |
| processing Q7 | Liquid clustering phù hợp cardinality high, không tự reorganize lịch sử chỉ từ ALTER key. |
| processing Q8–11 | explode/from_json/filter/PIVOT phù hợp mục tiêu; null/empty/malformed/grain còn cần fixture. |
| processing Q12–14 | HISTORY/CDF/saveAsTable đúng ý chính; metadata có thể thiếu theo writer, CDF retention và provider default cần scope. |

[14 đề sửa](core-ingestion-question-proposals.md), một stem cần duyệt. Deck Delta có nhận xét riêng từng thẻ trong [card review](core-delta-card-review.md). Chưa review ba learn/tám library và phần bank/deck còn lại; chưa gán bậc hoặc nghiệm thu track.
