# Review queue, pub/sub và batch/stream

Ngày 2026-12-04. Đọc đủ `queues`, `pubsub-events`, `batch-stream`, mỗi bài 7 step:
**21 step, 10 check**. Đối chiếu communication Q6–Q14 và các thẻ queue/pubsub/stream
trong `sd-comm-reliability`. Chỉ ghi phát hiện và đề sửa; chưa sửa nguồn/ID khi
blueprint còn chờ duyệt. Không seed/deploy lô này.

## Queue: review từng bước

| Step | Review và phần cần bổ sung |
|---|---|
| 1. Gọi đồng bộ | Queue là một lựa chọn tách thời gian/tốc độ. Producer vẫn phụ thuộc khả năng nhận message của broker, không tự hết mọi lỗi dây chuyền |
| 2. Bộ đệm bền | Phải nêu queue/message durability, xác nhận publish, retention/TTL và quota. Queue không mặc nhiên lưu vô hạn cho tới khi consumer thành công |
| 3. Competing consumers | Một delivery attempt được giao cho một consumer trong mô hình xét; redelivery có thể đến consumer khác, thậm chí chồng lúc xử lý. Thêm consumer còn bị giới hạn bởi partition/order, sink và tài nguyên |
| 4. ACK/at-least-once | Tách publisher confirm khỏi consumer ACK/DeleteMessage. Không diễn đạt “không mất” thành bảo đảm vô điều kiện, bất kể TTL, purge, ACK sớm hay lỗi lưu trữ |
| 5. Idempotent | Cần atomic dedup marker + tác dụng DB, key/payload ổn định và thời hạn dedup. Upsert không làm mọi side effect khác idempotent; không gọi end-to-end exactly-once chỉ vì đã lưu message ID |
| 6. DLQ | Cần chính sách retry/redrive cấu hình cụ thể. Poison message có thể chặn một key/group hoặc làm tốn tải, không nhất thiết chặn mọi message trong mọi queue. Replay cần giữ ID và kiểm tác dụng đã xảy ra |
| 7. Backpressure | Giữ nguyên tắc queue không sinh năng lực xử lý. Thêm rate, in-flight, tuổi message và khả năng sink; queue thực có giới hạn nên có thể hết quota/expire thay vì dài vô hạn |

[SQS delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)
nêu khả năng nhận lại bản sao và yêu cầu xử lý idempotent.
[Visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)
không là khóa tuyệt đối ngăn mọi duplicate trong SQS. Cần timeout/extension phù
hợp và xử lý trùng; không coi tăng timeout là thay thế correctness của consumer.

[RabbitMQ confirms/acknowledgements](https://www.rabbitmq.com/docs/confirms)
phân biệt xác nhận phía publisher và phía consumer. ACK của một phía không chứng
minh business effect ở phía khác đã bền vững. Chưa chạy SQS hoặc RabbitMQ thật.

## Khoảng lỗi giữa marker, tác dụng và ACK

`practice/check_message_effects.py` chạy SQL thật trên bốn SQLite in-memory riêng
và gửi HTTP thật đến server `127.0.0.1` cổng ngẫu nhiên. Các điểm dừng được lập lịch
có chủ ý; không giả mạo kết quả SQL/HTTP, cũng không gọi chúng là crash OS thật.

| Trường hợp | Quan sát | Phạm vi chứng minh |
|---|---|---|
| Marker commit trước tác dụng, lỗi ở giữa | Retry thấy marker nên bỏ qua, balance vẫn 0 thay vì 100 | Tách marker thành transaction riêng có thể mất tác dụng |
| Tác dụng commit trước marker, lỗi ở giữa | Retry cộng lại, balance thành 200 thay vì 100 | Lưu marker sau tác dụng cũng có khoảng lỗi |
| Marker và cộng balance cùng transaction | Lỗi trước commit rollback cả hai. Retry commit một lần, lần giao lại sau đó không cộng thêm; balance=100, marker=1 | Giữ một tác dụng DB trong đúng lịch thử; chưa kiểm nhiều consumer đồng thời |
| Cùng event ID nhưng payload amount khác | Bị từ chối thay vì âm thầm coi là trùng hợp lệ | Dedup cần ràng buộc ý nghĩa ID/payload |
| Gọi HTTP xong rồi rollback DB | HTTP đã ghi nhận; retry gửi lần hai, hai notification cùng event | SQL rollback không hoàn tác HTTP đã thực hiện |
| Order và outbox cùng commit; relay gửi HTTP rồi chưa đánh dấu sent | Intent vẫn unsent để retry; HTTP sink nhận hai lần trước khi sent=1 | Outbox giữ intent nhưng không tự cung cấp exactly-once ở sink ngoài DB |

Có **6 request HTTP loopback** trong toàn bộ fixture: hai notification HTTP1,
hai OUT1 và hai request kiểm thứ tự ở phần dưới. Bốn connection và HTTP server
đã đóng. Có ghi fixture DB; không ghi D1/database dự án, không gửi email/thu tiền.
Không kiểm broker ACK thật, process crash thật hoặc độ bền khi mất điện.

Đã có bài CDC/replay ở data-eng nên không tạo một bài giảng mới trùng nội dung.
Fixture này chỉ bổ sung các khoảng lỗi và side effect ngoài DB cần để review
khẳng định idempotency ở ba bài hiện có.

## Pub/sub: review từng bước

| Step | Review và phần cần bổ sung |
|---|---|
| 1. Nhiều người nghe | Giữ ví dụ Billing/Email/Analytics. Publisher không biết từng consumer vẫn phải giữ hợp đồng sự kiện và semantics của OrderPlaced |
| 2. Phát rồi xong | Publisher có thể phải chờ broker confirm/transaction. Business commit và publish là dual write nếu thiếu phối hợp; cần dẫn tới outbox đã có trong deck |
| 3. Fan-out | Mỗi subscription có luồng nhận độc lập, không nhất thiết đúng một lần. Offset riêng là mô hình log/consumer group đang xét, không phải mọi pub/sub đều có offset/durability |
| 4. Replay | Chỉ đọc được dữ liệu còn giữ và được phép đọc. Offset đầu hiện hữu không luôn là 0; retention/compaction có thể không còn toàn bộ lịch sử. Replay cần schema/code/state/sink phù hợp |
| 5. Ordering | Cùng key là nền tảng định tuyến khi partitioner/mapping ổn định, chưa đủ bảo đảm business effect đúng thứ tự. Xét producer retry, nhiều writer, thay partition và xử lý song song ở consumer |
| 6. Event mỏng/dày | Giữ trade-off, bổ sung dữ liệu nhạy cảm, quyền truy cập, snapshot tại lúc phát so với trạng thái hiện tại và tiến hóa schema |
| 7. Giá phải trả | Giữ duplicate/late/tracing; bổ sung correlation ID, version, replay và thứ tự. Không để tracing bị hiểu thành cơ chế tự sửa mất/trùng dữ liệu |

[Kafka topic configs](https://kafka.apache.org/44/configuration/topic-configs/)
có các chính sách retention/cleanup. Không hứa topic giữ đủ mọi event để dựng lại
mọi trạng thái chỉ vì được gọi là log bền. [Producer configs](https://kafka.apache.org/44/configuration/producer-configs/)
có điều kiện retry/idempotence/in-flight liên quan ordering. Cần giới hạn thẻ
consumer group theo mô hình consumer partition assignment đang dạy, thay cho
tuyên bố universal về mọi kiểu nhóm hoặc worker của Kafka.

Trong fixture HTTP, đọc/sắp lịch task sequence 1 trước 2 nhưng cho task 1 đợi;
task 2 gửi trước rồi task 1 mới gửi. Sink quan sát **2 → 1**. Đây là phản ví dụ
application concurrency làm đảo tác dụng dù đầu vào được đọc theo thứ tự; không
phải kiểm log Kafka. Không cần tạo một broker giả để tuyên bố đã kiểm Kafka thật.

[Kafka delivery semantics](https://kafka.apache.org/44/design/design/)
phân biệt transaction Kafka topic/offset với đích ngoài Kafka. Exactly-once phải
nêu ranh giới và sự phối hợp của sink; idempotent producer không tự bảo vệ email,
payment hoặc HTTP side effect ở consumer.

## Batch/stream: review từng bước

| Step | Review và phần cần bổ sung |
|---|---|
| 1. Dữ liệu liên tục | Giữ câu hỏi yêu cầu độ tươi và chi phí. Phân biệt bounded/unbounded với cách trigger xử lý |
| 2. Batch | Không mặc định rẻ, đơn giản hoặc luôn phút–giờ. Có batch nhỏ/subsecond, backfill cũng có quota, shuffle và retry |
| 3. Stream | Không hứa kết quả luôn trong giây. State không bắt buộc cho mọi map/filter, nhưng cần thiết cho nhiều aggregate/join; latency phải đo cả sink |
| 4. Lambda | Hai đường logic là chi phí thật; batch không tự chính xác và speed layer không mặc nhiên sai. Cần cùng semantics, cutover/merge và tránh đếm đôi |
| 5. Kappa | Replay cùng logic cần input/schema/version, state reset, retention và sink an toàn. Một đường logic không có nghĩa chỉ một deployment hoặc không có backfill hữu hạn |
| 6. Window | Giữ ba kiểu, thêm interval boundaries, event/processing time và session có thể merge khi event muộn nối gap. Hopping là cách sliding theo bước cụ thể |
| 7. Watermark | Sửa “đã thấy mọi event” thành ước lượng/giả định tiến độ. Event-time không bắt buộc cho mọi bài toán. Trigger phát kết quả khác purge state; late policy/output mode và engine quyết định nhận lại, cập nhật hay bỏ |

[Flink windows](https://nightlies.apache.org/flink/flink-docs-stable/docs/dev/datastream/operators/windows/)
tách trigger, vòng đời state, allowed lateness và late firing. Vượt cuối window
có thể phát kết quả nhưng chưa xóa state; dữ liệu muộn trong giới hạn có thể cập
nhật/phát lại. Không dạy một quy tắc đóng/bỏ duy nhất cho mọi window/engine.

## Tái dùng thực hành Spark, không viết lại

Chạy lại [runner có sẵn](../data-eng/practice/b4_spark.py), không sửa file data-eng,
và lưu `practice/runtime-evidence/spark-reused-results.json` riêng tại sysdesign:

- Spark **4.3.0**, Java **21.0.13.1**, WSL Linux, `local[2]`, UTC.
- File source JSON, watermark **2 phút**, window **1 phút**, append vào memory sink.
- Output ba window 00:00/00:01/00:10 lần lượt tổng **100/200/300**.
- Progress `numRowsDroppedByWatermark` tổng **1**, đúng dòng late amount=999.
- Append output chưa có window 00:20 sau lịch input này. Không biến chuỗi
  `still_open_window` do runner gắn nhãn thành một phép đo state nội bộ bổ sung.
- Batch SQL còn kiểm join/shuffle và tổng EU=16.000/APAC=3.000 cent; không dùng
  các con số fixture làm benchmark production hoặc khẳng định batch rẻ hơn stream.

[Spark Structured Streaming 4.3](https://spark.apache.org/docs/4.3.0/streaming/apis-on-dataframes-and-datasets.html)
mô tả watermark/output mode và yêu cầu của source/sink. Lần này dùng memory sink,
không broker, không thử restart/checkpoint recovery hoặc exactly-once end-to-end.
Runner dừng query/SparkSession trong finally và terminal đã kết thúc exit 0;
không seed/deploy hoặc ghi D1.

Lượt đầu terminal exit 1 vì JAVA_HOME trỏ vào thư mục cha chưa có bin/java. Sau
khi kiểm đường dẫn JRE thật, chạy lại đạt exit 0. Giữ cả
`spark-shared-run.log` (lỗi) và `spark-shared-rerun.log` (đạt); không gộp lần lỗi
thành một lần kiểm thành công liên tục. Hash runner khớp kết quả thực thi.

## Check, ngân hàng và trạng thái

- Ba check queue: giữ hướng xử lý trùng/DLQ/backpressure, nhưng why cần các điều
  kiện độ bền và transaction ở trên. Chưa coi một ACK là proof của mọi side effect.
- Ba check pub/sub: giữ fan-out/replay còn retention; check order_id phải bổ sung
  các điều kiện producer/consumer, không hứa key một mình đủ cho xử lý tuần tự.
- Bốn check batch/stream: giữ tumbling và chọn batch cho backfill không gấp;
  sửa watermark thành tiến độ để kích hoạt chính sách của engine, không phải
  chứng nhận đã nhận hết dữ liệu. Giá/latency không được coi là bảo đảm cố định.
- Communication Q6/Q9/Q12/Q14 giữ đáp án tốt nhất theo các lựa chọn, thêm giới
  hạn như review; chưa phát sinh đề thay stem từ nhóm này.
- Q7/Q8/Q10/Q11/Q13 có [đề sửa explanation cụ thể](messaging-question-proposals.md),
  giữ toàn bộ stem/ID/options/answer. Chưa áp dụng.

Ledger tích lũy **20/30 learn, 155/233 step** đã review và ghi phát hiện, chưa
nghiệm thu. Tổng **16 đề xuất câu**, chỉ hai stem Q4/Q20 ở các lô trước cần duyệt
ID; năm đề xuất lô này không đổi ID. Thẻ nguồn giữ nguyên; bốn nhóm front trùng
và blueprint còn chờ quyết định.

`npm run validate` và `npm run content:check` đều exit 0. Return code thực và
hash log lưu ở `practice/runtime-evidence/messaging-review-validation.json`;
hash nguồn và runner dùng chung được kiểm lại trước khi cập nhật ledger.
Validate không thay thế review tính đúng hoặc kiểm trùng ý.
