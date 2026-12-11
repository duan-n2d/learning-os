# Review kỹ thuật Kafka — nội dung còn chờ sửa

Ngày 2026-12-04. Đã đọc đủ hai learn/10 step/3 check, hai library, 25 thẻ, 12 câu và 11 guide trong path. Đã chạy broker Kafka thật và Avro thật như bên dưới; chưa nghiệm thu sáu chặng hoặc dự án CDC đầu-cuối. Không sửa nội dung nguồn, ID hoặc taxonomy; không seed/deploy lô này. Sửa bố trí sơ đồ đã được phát hành riêng ở `da24ea8`.

## Learn: kafka-event-flow

| Step | Nhận xét và đề sửa |
|---|---|
| 1. Producer gửi key | Nêu producer/partitioner quyết định partition, không phải topic là router độc lập. Cùng key có ích khi serialization/partitioner/partition count ổn định; explicit partition và config có thể thay mapping. Ordering còn phụ thuộc producer retry/in-flight và thứ tự ứng dụng phát. |
| 2. Topic/partition | Giữ log/offset riêng, không có thứ tự chung. Hai nhánh sơ đồ là các record/key khác nhau chứ không broadcast một record sang hai partition. Topic là tên logic, broker/leader phục vụ log; không tự là một tiến trình trung gian. |
| 3. Consumer đọc offset | Phân biệt record offset, consumer position sau poll và committed offset là vị trí tiếp theo cần đọc. Offset không phải số record đã hoàn tất xử lý, không liên tiếp bắt buộc khi compaction/transaction tạo khoảng trống. Đọc không tự xóa record; retention/compaction có thể khiến replay không còn đủ. |
| 4. Sink rồi commit | Phải tắt hoặc phối hợp auto-commit và chỉ commit tiến độ đã xử lý an toàn theo từng partition. Lab offset 1 hoàn tất nhưng offset 0 chưa xong: commit 2 làm lần khởi động sau bỏ 0. Không chỉ nói một message xong thì được commit hết position đã poll. |
| 5. Replay | Cần group/boundary/offset range/schema/retention và quyền chạy; không reset group đang hoạt động tùy tiện. Timestamp tìm offset theo timestamp policy, không tự là business version. Replay cần giữ chống stale overwrite/delete resurrection và audit riêng. |

Hai check có đáp án phù hợp. Check ordering cần giới hạn thứ tự log trong một partition, không suy xử lý async xong đúng thứ tự. Check crash-before-commit được broker/SQLite xác nhận thật; thêm ví dụ committed offset 1 sau record offset 0 để tránh nhầm last-vs-next.

Sơ đồ cần đề sửa kiến thức: edge `consumer → sink` đang ghi “process then commit”, dễ tưởng sink nhận Kafka offset commit. Sau duyệt nên tách ghi sink với commit tiến độ về coordinator (hoặc note rõ hai boundary), rồi kiểm lại render các step chịu tác động. Chưa áp dụng sửa này.

## Learn: kafka-cdc-contracts

| Step | Nhận xét và đề sửa |
|---|---|
| 1. Snapshot | Giữ phân biệt dữ liệu khởi tạo với change mới. Cần snapshot mode, nhất quán snapshot/log handoff, quyền và dữ liệu còn giữ. Snapshot ban đầu có thể scan bảng, không đồng nhất CDC với không bao giờ đọc bảng. |
| 2. WAL/change event | Debezium PostgreSQL cần logical replication/slot/publication/replica identity phù hợp. Event có `op`, `before`/`after`, source metadata theo envelope/config; không giả định mọi event sẵn có `event_id` chung hoặc chỉ một LSN đã là ID duy nhất của mọi row change. Theo dõi lag/slot/WAL retention và delete/tombstone. |
| 3. Schema contract | Registry/serializer tùy cấu hình: schema có thể được đăng ký trước hoặc cache, không phải mọi message đều register lại. Compatibility phụ thuộc format/mode/subject/transitivity và reader/writer direction. Avro field default dùng khi reader đọc dữ liệu cũ thiếu field, không cho writer bỏ field bắt buộc. |
| 4. Quality gate/DLQ | Phân biệt lỗi deserialize/schema với nghiệp vụ, transient với permanent. DLQ phải durable trước khi tiến độ bỏ qua record được chấp nhận, vẫn có thể phát DLQ trùng; cần quyền, PII/secret redaction, retention và quy trình sửa/replay. Không biến mọi lỗi thành DLQ rồi tuyên bố dữ liệu đầy đủ. |
| 5. Upsert/audit | Business key + source version/position phải có thứ tự so sánh đúng nguồn. `updated_at` có thể trùng/lệch; MERGE không tự bảo đảm dedup/concurrency/delete. Snapshot và change cần chung contract version; audit count/lag chưa thay đối soát khóa, số tiền và tombstone. |

Check metadata chọn đúng vai trò, cần why nói rõ scope nguồn/transaction và không suy riêng LSN thay thế mọi unique event ID. Chưa chạy Debezium/Schema Registry/Delta/Iceberg thật; không dùng broker/Avro dưới đây để đánh dấu check này đã kiểm đủ pipeline.

## Hai bài library

| Bài/phần | Review và phần cần bổ sung |
|---|---|
| delivery-semantics: mở đầu/ba mô hình | Giữ trọng tâm failure boundary. At-most-once cần nêu giả định producer/consumer/retry và logical record; commit trước xử lý không tự làm mọi external effect không thể lặp. At-least-once đòi retry/recovery và log còn giữ, không bảo đảm trước mọi lỗi. |
| delivery-semantics: exactly-once | Giữ giới hạn Kafka-to-Kafka. Cần `read_committed`, producer transaction/offset commit cùng transaction đúng API và isolation; chưa chạy transaction test trong lô này. Không biến bật idempotent producer thành end-to-end EOS. |
| delivery-semantics: ví dụ crash/giải pháp | Broker + child process đã xác nhận sink commit/Kafka chưa commit sẽ replay. Unique event ID cần cùng ranh giới commit với side effect; unique constraint ở receipt tách khỏi effect vẫn có khoảng lỗi. Thêm contiguous completion per partition và auto-commit. |
| delivery-semantics: event_id/version | Giữ phân biệt update hợp lệ với duplicate. `updated_at` chỉ an toàn khi contract bảo đảm thứ tự/độ phân giải; không lấy timestamp bất kỳ làm total order, không bỏ delete/version cũ. |
| delivery-semantics: replay/observability | Bổ sung poison record, DLQ publish/commit, lag theo offset khác elapsed freshness, reconciliation và quyền chạy replay. Không chỉ đếm record là đủ. |
| roadmap: sáu năng lực | Là mục tiêu, chưa phải giáo trình tự học đủ. Thiếu cấu hình tự chứa, dữ liệu mẫu, lệnh chạy, đầu ra mong đợi, điểm lỗi/khôi phục và checkpoint. ksqlDB cũng có stateful aggregation; không chia đơn giản “ksqlDB phép đơn giản” đối lập “Flink/Spark có state”. |
| roadmap: project PostgreSQL→Parquet | Cần tách nhiều mốc thực hành, chuẩn bị SQL/Python/HTTP/schema/Java hoặc Docker và budget máy. Query DuckDB cục bộ khả thi, Athena cần tài khoản/chi phí. Thêm DELETE, currency/grain, late data, replay/backfill/compaction/ACL; không nghiệm thu dự án vì chỉ chạy được broker. |
| roadmap: portfolio/vận hành | Giữ giới hạn guarantee và failure modes. DE vẫn cần hiểu broker durability/replication/retention để thiết kế pipeline, không bỏ phần đó vì giao SRE vận hành. |

## 25 thẻ — nhận xét từng mục

| # | Front | Nhận xét/đề sửa |
|---|---|---|
| 1 | Kafka lưu message ở đâu? | Giữ partition log; thêm replica/leader và retention, không gọi read là xóa hoặc append-only nghĩa dữ liệu không bao giờ bị dọn. |
| 2 | Ordering trong Kafka được đảm bảo ở phạm vi nào? | Cùng partition là phạm vi log order; cùng key không phải điều kiện cần duy nhất (explicit partition cũng có thể), và không tự đủ qua đổi mapping/retry config. Tách rõ scope khỏi vai trò key ở thẻ 3. |
| 3 | Key của Kafka message dùng để làm gì? | Giữ partitioner, bổ sung serialized bytes/partition count/explicit partition. Key cũng là danh tính cho compaction, không chỉ lặp lại định nghĩa ordering của thẻ 2. |
| 4 | Consumer group là gì? | Giữ mô hình consumer group subscribe thông thường. Example sai khi nói chỉ tăng throughput nếu còn partition “chưa phân công”: một consumer đang giữ nhiều partition vẫn có thể chia lại khi thêm consumer. |
| 5 | Consumer lag đo điều gì? | Phân biệt LEO, log-start, position, committed và last-stable tùy isolation/metric. Chênh offset không luôn là số business event chưa xử lý hoặc độ trễ thời gian; lag có thể do commit chậm. |
| 6 | Retention khác log compaction thế nào? | Compaction bất đồng bộ, không lập tức một record/key, giữ offset identity và có tombstone/delete retention. `compact,delete` có thể cùng áp dụng; replay lịch sử có giới hạn. |
| 7 | KRaft giải quyết vấn đề gì? | Giữ controller metadata quorum, phân biệt quorum metadata với replication data partition. Broker đơn của lab không kiểm HA. |
| 8 | At-least-once delivery có rủi ro gì? | Giữ replay/crash; unique/upsert chỉ đủ khi bảo vệ đúng effect và commit boundary. Là thẻ phân tích guarantee; thẻ 23 phải dạy thuật toán tiến độ, tránh lặp cùng ví dụ. |
| 9 | Exactly-once có nghĩa là gì? | Giữ logical result/transaction boundary, nêu isolation và external effect ngoài transaction. Không suy từ producer idempotence đã bật trong lab. |
| 10 | DLQ dùng khi nào? | Giữ reason/source metadata; thêm PII/access/retention, commit/DLQ publication và replay sau sửa. DLQ không tự xử lý thành công bản ghi. |
| 11 | Kafka Connect có lợi ích gì? | Giữ lifecycle/offset framework; guarantee/retry/parallelism tùy connector/config, phải kiểm connector có đáp ứng delete/schema/commit hay không. |
| 12 | Debezium CDC phát hiện thay đổi bằng cách nào? | Giới hạn ví dụ PostgreSQL log-based. Snapshot có thể đọc bảng; Debezium không luôn bắt buộc phát vào Kafka nếu dùng Engine/Server. Không dạy mọi connector giống nhau. |
| 13 | Snapshot trong CDC là gì? | Giữ bootstrap/mode và dedup; snapshot và stream có thể phối hợp theo mode, không hứa một quy trình bắt buộc cho mọi snapshot/incremental snapshot. |
| 14 | Schema Registry bảo vệ pipeline ra sao? | Schema compatibility không chứng minh nghiệp vụ/currency đúng. Format/subject/mode và consumer schema lookup/cache cần rõ; JSON tự do không phải đối lập duy nhất với Registry. |
| 15 | Backward compatibility nghĩa là gì? | Đúng hướng new-reader/old-writer; giới hạn default ở Avro và theo đúng kiểu field. Xóa field đôi khi backward-compatible; không coi mọi xóa đều kém an toàn theo mọi hướng. |
| 16 | Tại sao event_id cần có trong event? | Stable identity hữu ích, nhưng không phải mọi envelope có sẵn hoặc buộc thêm một field tên này. Cần namespace/source scope; khác với business key và version. |
| 17 | Tumbling window là gì? | Giữ cửa sổ không chồng lấp, nêu timezone/alignment và khoảng nửa mở; timestamp đúng biên 10:05 thuộc cửa sổ sau. |
| 18 | Watermark giải quyết vấn đề gì? | Watermark là tiến độ/giả định, không chứng nhận mọi event trước đó đã đến; khi phát/đóng/retract và late policy tùy engine/operator. |
| 19 | Event time khác processing time thế nào? | Giữ timestamp nghiệp vụ vs xử lý. Event 10:04 đến 10:07 thuộc window theo event time nhưng có được cập nhật output hay không còn tùy watermark/lateness. |
| 20 | Idempotent sink là gì? | Bổ sung atomic receipt/effect, grain, version/delete/concurrency. Example MERGE theo order_id/updated_at chưa đủ khi timestamp trùng hoặc event cũ đến sau. |
| 21 | Partition count ảnh hưởng gì? | Giữ assignment limit, mapping và skew. Không đồng nhất số partition với hard limit mọi parallel processing; xử lý async cần giữ per-partition commit/order contract. |
| 22 | Data skew trong Kafka là gì? | Giữ hot key; salting phải có cách tổng hợp/thứ tự đúng, không băm lại đơn thuần chữa hot entity. |
| 23 | Offset commit nên diễn ra khi nào? | Dạy committed-next theo contiguous completed progress từng partition. Lab hoàn tất 1 trước 0 rồi commit 2 cho thấy mất cơ hội replay 0; không lặp nguyên thẻ 8. |
| 24 | Replay message cần những thông tin gì? | Thêm group/scope/retention/schema/key/version/delete và approval/audit production; record có thể đã bị retention/compaction dọn. Timestamp lookup không tự chọn đúng phiên bản nghiệp vụ. |
| 25 | Khi nào không nên dùng Kafka? | Giữ quyết định theo replay/multi-subscriber/throughput/chi phí; managed queue vẫn có thể đáp ứng một số yêu cầu đó, không dùng checklist tên tính năng thay đánh giá workload. |

Không có front trùng chính xác ở mốc này. Các thẻ 2/3 và 8/23 cần tách mục tiêu như bảng; chưa đổi front/ID hoặc tuyên bố hết mọi trùng ý sau sửa.

## Bank và path

12 câu đã đọc đầy đủ. Q1/Q2/Q4/Q5/Q6/Q7/Q8/Q9 có [đề sửa explanation](question-review-decisions.md), giữ stem/ID/options/answer; Q3 crash-replay, Q10 external transaction boundary, Q11 metric và Q12 offset có đáp án phù hợp, cần các điều kiện được dạy trong bài trước khi kiểm. Không có stem/ID đề nghị thay trong lô này. Thứ tự/difficulty hiện vẫn 3/6/3, chưa phân bậc.

| Guide trong path | Thiếu/đề bổ sung sau duyệt blueprint |
|---|---|
| kafka-architecture | Phân biệt record/position/commit/coordinator; chuẩn bị môi trường, classic group lab có output kiểm chứng. |
| kafka-retention-compaction | Lab retention vs compaction/tombstone, không hứa replay đầy đủ mọi phiên bản. |
| kafka-connect-debezium | PostgreSQL slot/snapshot/envelope/DELETE/quyền và failure recovery tự chứa. |
| kafka-sinks-lake | Cấu hình connector/MinIO/Parquet, source offset→file commit, dedup/delete và đọc lại bằng DuckDB. |
| kafka-schema-registry | Tách Avro resolution đã kiểm với Registry REST/serializer/subject chưa kiểm. |
| kafka-schema-evolution | Reader/writer directions, default, transitive và rollout; so expected output với actual failures. |
| kafka-stream-processing | Window/timestamp/watermark, state/checkpoint; không phân chia framework theo có/không có state. |
| kafka-delivery-semantics | Gắn lab crash/commit-gap với receipt/effect, DLQ/retry có PII policy. |
| kafka-lakehouse | Chọn một format và kiểm commit/version/delete, không tạo ba bài gần giống chỉ đổi tên format. |
| kafka-local-cloud | Java hoặc Docker prerequisite, resource budget, monitoring và dọn đúng process/volume. |
| kafka-cdc-portfolio | Mini-project nối tiếp có dữ liệu/expected totals, failure injection/replay và báo cáo giới hạn; chưa triển khai đầy đủ. |

Sáu domain path hiện không khớp `kafka-foundations` của toàn bộ bank. `domain-filter-check.json` trước đó kiểm thân worker bằng fixture: sáu filter 400, domain thật/no-filter chọn 10 câu; không phải test D1/UI live. Sau blueprint có thể dùng per-question domain để giữ neo ID hoặc thống nhất path, nhưng cần ngân hàng phủ thật, không retag cho đủ sáu domain. Chưa thay code/taxonomy.

## Thực hành đã kiểm thật

- Kafka **4.1.2** (bản pin theo nhánh tài liệu 4.1, không nhận là mới nhất), JRE 21, `kafka-python 3.0.13`; binary SHA-512 khớp Apache, chưa kiểm PGP. Broker/controller cùng process, plaintext chỉ 127.0.0.1, replication factor 1, cluster/sink trong thư mục tạm riêng.
- 24 record qua producer/network/broker/consumer; mỗi key một partition và seq 0–11 đúng thứ tự. Idempotent producer bật nhưng không inject lỗi retry producer, không coi đây là kiểm exactly-once.
- Ba consumer thread subscribe cùng group, assignment 1/1/0; broker log xác nhận group ổn định với **3 members**. Không suy throughput/load capacity từ 24 record.
- Child process exit 23 sau SQLite commit, trước Kafka commit. Restart thấy lại offset 0; sink append 2 dòng, unique sink 1; commit lưu **1** (next offset). Group độc lập vẫn đọc offset 0, chứng minh read không xóa record trong lab.
- Hai lịch lỗi có kiểm soát: commit trước effect bỏ record khi restart; xử lý offset 1 trước 0 rồi commit 2 làm 0 không còn replay từ committed position. Lịch thứ hai không giả vờ đã chạy worker song song/TCP reorder.
- Avro **1.12.1** encode/decode binary thật: new reader thêm default đọc old event có currency VND; old reader bỏ qua field mới; field mới required không default không đọc old event; đổi long→string bị từ chối; writer bỏ currency dù có default cũng bị từ chối. Chưa chạy Registry REST hoặc kiểm transitive policy.

Bằng chứng: [broker](practice/runtime-evidence/kafka-broker-check.json), [broker log](practice/runtime-evidence/broker-runtime.log), [Avro](practice/runtime-evidence/avro-resolution-check.json), [binary checksum](practice/runtime-evidence/kafka-binary-setup.json). Hai lần đầu runner dùng config cũ `api_version_auto_timeout_ms` không còn được client chấp nhận; đã bỏ config này, dừng broker từng lần và chạy lại đạt. Receipt lỗi gần nhất được giữ, không tính là kiểm đạt. Broker cuối dừng bằng SIGTERM (143), client/fixture đã đóng/xóa; binary/venv cache còn để tái chạy.

Chưa kiểm broker failover/replication, compaction cleaner, Kafka transactions/read_committed, Connect/Debezium/Registry, Flink/ksqlDB, S3/MinIO hoặc full project. Không ghi database dự án/production.

## Tài liệu đối chiếu và tình trạng

[Kafka 4.1 quickstart](https://kafka.apache.org/41/getting-started/quickstart/) cho môi trường KRaft; [Kafka design](https://kafka.apache.org/41/design/design/) cho log/consumer/guarantee. [Debezium PostgreSQL](https://debezium.io/documentation/reference/stable/connectors/postgresql.html) cho snapshot/metadata/delete. [Confluent compatibility](https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html) cho hướng reader/writer và mode; [Avro specification](https://avro.apache.org/docs/1.12.0/specification/) cho default và resolution. Các số liệu bên trên là kết quả fixture reviewer, không sao chép benchmark từ tài liệu.

Review đủ nội dung đang có không đồng nghĩa đủ sáu chặng. Blueprint, checkpoint/mini-project, sửa những nhận xét trên, phủ question domain, kiểm trùng lại và dự án CDC đầu-cuối vẫn còn. Bước 0 chưa được duyệt nên chưa lập blueprint hoặc thay bài nguồn. Đề xuất code riêng: chưa cần field mới; chọn taxonomy và domain mapping trước, sau đó kiểm UI/worker có thể tạo bài test theo mốc với bank đủ câu.
