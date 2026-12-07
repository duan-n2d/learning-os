# Review bốn bài thiết kế hệ thống — phát hiện chưa áp dụng

Ngày 2026-12-04. Đọc đủ 33 step, 13 check của bốn learn; architecture Q5–Q18 và 28 thẻ tag `design`/`data-pipeline`. Bảng dưới là nhận xét từng bước và đề sửa, chưa phải bài giảng đã sửa hoặc nghiệm thu. Không thay nguồn bài/thẻ/câu hỏi, không seed/deploy lô này. Bản sửa bố trí sơ đồ đã phát hành trước đó được theo dõi riêng.

## URL shortener — 8 step, 3 check

| Step | Đánh giá và đề sửa cụ thể |
|---|---|
| 1. Yêu cầu/quy mô | 100 triệu link/30 ngày = 38,58 create/s; read:write 100:1 cho 3.858 read/s trung bình. 40/4.000 là làm tròn hợp lý, nhưng phải phân biệt peak, redirect QPS và số người. Read-heavy chưa chứng minh có hot set hoặc cần replica ngay. |
| 2. API | Sai khi nói riêng `302` khiến mọi lượt qua server. Chrome thực nhận 302 có `max-age=600` chỉ gọi origin một lần cho hai fetch. Đề dạy status cùng Cache-Control; analytics phải định nghĩa request, click, bot/prefetch và khử trùng. `no-store` cũng không chứng minh đếm chính xác con người. |
| 3. Counter/base62 | `62^7 = 3.521.614.606.208` đúng. Không đụng chỉ khi cấp ID nguyên tử trong namespace không tái dùng, giới hạn chiều dài và mã dành riêng được xử lý. Range allocator cần không cấp trùng sau restart/failover. |
| 4. Hash/ngẫu nhiên | Hash URL biết trước không tự khó đoán; phân biệt hash xác định, CSPRNG và quyền truy cập. Với 100 triệu code độc lập đều trên không gian bảy ký tự, kỳ vọng khoảng 1.419,8 cặp đụng; phải có unique constraint/retry. Lab cố ý chèn cùng code, không tìm collision hash thật. |
| 5. Mapping | SQL primary key và KV là các lựa chọn theo yêu cầu. 50 GB/tháng là dung lượng payload giả định 500 byte × 100 triệu, chưa có index/replica/overhead/backup; không khẳng định dữ liệu nhỏ tuyệt đối. |
| 6. Cache | Phải đo phân bố truy cập/hit ratio. Chọn TTL/eviction theo cấu hình; Redis không mặc định luôn LRU. Link hết hạn, bị chặn hoặc thay quyền cần kiểm chính sách khi đọc, tránh cache phục hồi link đã thu hồi. Diagram `cache → DB` phải làm rõ API đọc DB khi miss trong cache-aside. |
| 7. Shard/replica | Hash cân bằng khóa không đảm bảo cân bằng lượt đọc: một viral link vẫn là hot key. Replica có lag; consistent hashing giảm phần ánh xạ đổi, không tự copy dữ liệu. Cần liên kết bài sharding/caching đã có. |
| 8. Vận hành | Giữ TTL/chống spam/URL độc hại, thêm tiêu chí redirect an toàn và chính sách xóa/thu hồi. Ghi analytics vào queue phải nêu ranh giới mất/trùng sự kiện và tác động tới latency, tái dùng bài outbox thay vì viết lại. |

Check 1 (base62) đúng. Check 2 cần thay cả câu/why để bỏ bảo đảm đếm mọi click bằng 302. Check 3 đúng với giả định tập link nóng đã nêu trong đáp án; cần dạy/đo giả định này trước khi kiểm. Q5 của bank chỉ nêu tỷ lệ đọc/ghi nên explanation không được tự coi hot set là dữ kiện chắc chắn. Q6 cần duyệt stem mới; Q7 giữ nguyên và thêm ví dụ unique constraint trong bài khi được phép sửa.

## News feed — 7 step, 3 check

| Step | Đánh giá và đề sửa cụ thể |
|---|---|
| 1. Bài toán | Tách freshness, p95/p99, số bài/trang, ranking, quyền riêng tư và tải follower. Không hứa mili-giây trước khi có budget và phép đo. |
| 2. Pull | Mô tả đúng đánh đổi cơ bản. Ví dụ 500 người theo dõi không đồng nghĩa bắt buộc 500 request tuần tự: batching/index/cache có thể giảm, vẫn phải đo chi phí merge. |
| 3. Push | Dựng sẵn ID giảm công việc khi đọc, chưa bao gồm hydration/ranking/ACL. Retry fan-out cần khóa duy nhất `(viewer_id, post_id)` hoặc phiên bản phù hợp. Lab hai delivery tạo hai entry ở bảng naïve, một entry với unique key. |
| 4. Queue | Lưu bài rồi publish riêng có khoảng lỗi mất sự kiện; dùng tham chiếu bài outbox. Queue không tự bảo đảm đăng bài và sự kiện nguyên tử hoặc retry không trùng. Node đang đặt worker là `kind: queue` cần tách nghĩa worker/service và queue trong đề sửa sơ đồ kiến thức. |
| 5. Celebrity | 10 triệu follower tạo tối đa cỡ 10 triệu đích cho một lượt fan-out đầy đủ; cần tính active followers, post rate, batch writes và budget. Không dùng follower count là tín hiệu duy nhất. |
| 6. Hybrid | Push/pull có thể chồng bài: dedup theo ID, thứ tự có tie-break, xác định cursor/snapshot khi ranking thay đổi. Lab UNION ALL trùng P2; merge unique, lọc quyền và sort cho P3/P2. Đây không chứng minh ranking cursor ổn định toàn hệ thống. |
| 7. Vận hành | ID cache không tự làm sửa/xóa/unfollow an toàn. Lab ID P1 vẫn nằm trong cache sau unfollow/xóa, nhưng join quyền và trạng thái lọc đúng. Cần chính sách block, tombstone/version và cleanup; chưa kiểm phân quyền đa service. |

Cả ba check chọn đúng đánh đổi trong các phương án hiện có. Why cần giới hạn “đọc nhanh” ở phần lookup feed và không coi queue là bảo đảm retry/đăng thành công; hybrid là ứng viên cần đo theo workload. Bank Q8/Q9 giữ stem/đáp án trong lô này, bài cần bổ sung các điều kiện trên khi được duyệt.

## Chat — 9 step, 3 check

| Step | Đánh giá và đề sửa cụ thể |
|---|---|
| 1. Transport | WebSocket phù hợp hai chiều, không phải lựa chọn duy nhất: SSE cho server→client và long polling cũng tồn tại. RFC 6455 mô tả WebSocket trên TCP; tránh quy hết mọi triển khai giao thức mới thành một TCP connection. Không nói HTTP chỉ có polling. |
| 2. Gateway | Tách kết nối và nghiệp vụ là hợp lý; hàng trăm nghìn connection phải có benchmark FD/RAM/heartbeat/backpressure, chưa được kiểm ở đây. Gateway vẫn giữ state kết nối; service stateless vẫn phụ thuộc durable store. |
| 3. Lưu trước giao | Gắn cấp thứ tự/ID với commit và receipt nhận gửi. Phân biệt accepted/delivered/read, yêu cầu membership trước ghi/đọc, retry gửi cần client request ID. Lưu DB trước không tự làm mọi notification thành công. |
| 4. Presence | `user → gateway` chỉ đủ cho mô hình một phiên. Multi-device cần nhiều session; disconnect cũ không được xóa phiên mới. SQL mô phỏng: delete chỉ theo user xóa nhầm; delete thêm session cũ ảnh hưởng 0 dòng và giữ gateway mới. Chưa chạy Redis/gateway race thật. |
| 5. Routing | Pub/sub có thể dùng báo tin sẵn sàng; durability/replay phụ thuộc bus. Redis Pub/Sub không tự có replay. Fan-out nhóm phải kiểm membership, giới hạn tải, backpressure và đọc lại từ message store. |
| 6. Receipt/dedup | Thiếu ACK có thể do client đã nhận rồi ngắt, không chỉ mất gói. ACK ứng dụng khác TCP ACK. ID giúp bỏ hiển thị lặp trong phạm vi state được giữ, chưa chứng minh exactly-once qua crash/thiết bị hoặc external notification. Read receipt cũng không chứng minh người đã đọc hiểu. |
| 7. Thứ tự | Sequencer cần một thứ tự commit đáng tin trong hội thoại, xử lý failover và thứ tự phân phối. Sort theo seq không tự phát hiện/khôi phục thiếu. Không bắt mọi hệ thống có seq liên tiếp vì có thể có số bỏ trống hợp lệ hoặc tin bị xóa. |
| 8. Offline/reconnect | “Seq cuối đã có” dễ bị hiểu thành max đã thấy: lab nhận 1/3, resume >3 bỏ mất 2. Với fixture seq commit liên tiếp, resume từ prefix 1 trả 2/3; client dedup còn ba ID. Sản phẩm cần contract cursor/ACK an toàn, retention và đồng bộ lại khi cursor quá cũ; push chỉ là gợi ý. |
| 9. Storage | Wide-column là một ứng viên, SQL cũng có thể phù hợp. Phải tính hot conversation, phân trang/retention, kích thước partition và backup. Chưa chạy Cassandra/HBase hoặc load test; không suy lựa chọn từ tên workload. |

Ba check giữ đáp án hiện tại. Why cần nêu transport phù hợp trong các phương án, seq theo contract commit, và dedup có phạm vi. Bank Q12/Q13 đề sửa explanation, Q10/Q11 giữ nguyên trong lô này. Long polling không luôn tốn nhiều connection hơn WebSocket: cả hai có thể giữ một kết nối mỗi client; phải phân tích reconnect/HTTP overhead và multiplexing của transport.

## Data pipeline — 9 step, 4 check

| Step | Đánh giá và đề sửa cụ thể |
|---|---|
| 1. Yêu cầu | Giữ hướng yêu cầu trước công nghệ; thêm grain/owner, freshness đo theo event/ingest/publish, hoàn tất dữ liệu và recovery budget. |
| 2. Ingest | CDC có nhiều cách; ví dụ đọc log không đại diện mọi CDC. Cần initial snapshot, quyền/log retention, schema evolution và phát hiện gap. `updated_at` đơn thuần không bắt delete và có thể thiếu record khi timestamp trùng; cursor cần contract nguồn. Lab tái dùng trigger SQLite, chưa chạy Debezium. |
| 3. Log | Cần giải thích cùng key→partition ổn định với chiến lược phân vùng tương ứng, không hứa thứ tự qua repartition/multi-source. Retention hữu hạn nên phải có giám sát lag và nguồn khôi phục khi mất cửa sổ replay. |
| 4. Stream | Event time/watermark có đánh đổi latency–late data; watermark không xác nhận toàn bộ sự kiện quá khứ đã đến. Tham chiếu lab Spark ở lô messaging; không chạy lại Spark cho cùng nguồn. |
| 5. Batch | Batch thường hợp báo cáo ngày, chưa chắc luôn rẻ hơn nếu quét lớn hoặc chạy dư. Hai job ghi cùng lakehouse không tự có single source of truth; cần owner, metric/grain và transaction/publication contract. |
| 6. Medallion | Pattern phân lớp không tự tạo một transaction ACID xuyên toàn pipeline. Khả năng time travel tùy table format/config/retention. Bronze “luôn bất biến/luôn dựng lại” phải giới hạn bởi retention, xóa dữ liệu cá nhân, code/schema/reference data còn lưu. |
| 7. Serving | Semantic layer giúp dùng chung định nghĩa, vẫn phải thống nhất thời điểm chốt, grain, filter và quyền truy cập. Serving cache có freshness/ACL contract; không viết lại nội dung data-eng về semantic layer/PII. |
| 8. Orchestration/DQ | MERGE hoặc overwrite chỉ an toàn khi khóa/grain/version/delete/range/concurrency và ranh giới commit đúng. Tái dùng tám test CDC: rollback dữ liệu cùng progress, chống replay/stale resurrection, gate trước publish, đúng key chứ không chỉ tổng. |
| 9. Đánh đổi | Giữ batch là ứng viên cho báo cáo ngày, đo chi phí/freshness thay cho lời hứa luôn rẻ hơn. Nêu lineage/row-column ACL và yêu cầu xóa ngay từ đầu, liên kết bài data-eng đã có. |

Check 1 cần nói rõ log-based CDC và điều kiện quyền/snapshot/retention; check 2 cần giới hạn retention/chính sách xóa; check 3 đúng khái niệm idempotent nhưng why phải ràng buộc cùng input/logic/phạm vi; check 4 batch hợp freshness ngày nhưng chi phí cần đo. Đề sửa explanation bank Q14–Q17 chưa áp dụng; Q18 giữ nguyên.

## Thẻ liên quan và tránh trùng

Receipt `practice/runtime-evidence/system-design-card-review.json` lưu đủ 28 front/row/ID/hashes. Các nhóm phải sửa cùng bài: 301/302; hash khó đoán; counter namespace; hot set/LRU; hash không cân bằng hot key; fan-out retry/quyền; session nhiều thiết bị; receipt/reconnect cursor; CDC; watermark; bronze/time travel; MERGE/backfill. Không sửa front để lách yêu cầu giữ ID. Long polling và lưu ID feed cũng cần bớt khẳng định tuyệt đối như đã chỉ ra trên.

Tham chiếu bài nền tảng/cache/sharding/messaging/auth đã có trong track và `data-eng` CDC, watermark, metric, PII; chưa viết thêm bản sao library. Bốn nhóm front trùng trước đó vẫn còn, không âm thầm xóa hoặc archive. Đọc các thẻ liên quan ở đây không chứng minh đã rà trùng ý mọi thẻ/câu trong track.

## Bằng chứng và giới hạn

- [Chrome/HTTP redirect và unique constraint](practice/runtime-evidence/shortener-redirect-check.json): bốn fetch, origin 302 cache một lần, 302 no-store hai lần; không phải analytics con người hoặc load test.
- [Feed SQLite](practice/runtime-evidence/feed-permission-check.json): replay 2→1 entry, unfollow/xóa lọc đúng, merge không trùng; chưa dùng Redis hoặc kiểm ACL phân tán.
- [WebSocket 17.3 thật](practice/runtime-evidence/chat-replay-check.json): ba phiên, delivery 1/3/2/3, ba message ID duy nhất. Server cố ý bỏ tin 2 ở lớp ứng dụng; không giả vờ đây là TCP reorder. State dedup trong RAM, chưa kiểm crash client, TLS/auth, APNs/FCM.
- [Tái dùng tám test CDC](practice/runtime-evidence/system-design-cdc-reuse.json) và [log](practice/runtime-evidence/system-design-cdc-reuse.log): exit 0, SQLite local riêng, không sửa nguồn data-eng; không chứng minh Debezium/Kafka/Delta runtime.
- Mỗi artifact gắn hash nguồn hiện tại; process/server/SQLite của các fixture đã đóng. Không ghi DB dự án hoặc production.

Nguồn chính thức đã đọc: [RFC 9111 về cache](https://www.rfc-editor.org/rfc/rfc9111.html), [RFC 6455 về WebSocket](https://www.rfc-editor.org/rfc/rfc6455.html), [WHATWG EventSource](https://html.spec.whatwg.org/multipage/server-sent-events.html), [Redis Pub/Sub và delivery semantics](https://redis.io/docs/latest/develop/pubsub/). Các kết luận số học và phản ví dụ phía trên là quan sát/tính toán của reviewer trong fixture được mô tả.

## Tình trạng và code

Sau lô này, 30/30 learn, 233/233 step và 92 check đã được đọc/ghi phát hiện; **chưa sửa kiến thức hoặc nghiệm thu toàn track**. Có tám đề xuất câu mới ở [system-design-question-proposals.md](system-design-question-proposals.md), một stem cần duyệt; tổng các lô là 36 đề xuất/5 stem. Blueprint/path/mốc bậc, bốn nhóm front trùng và nghiệm thu sửa lỗi vẫn còn.

Không đề xuất đổi code app trong lô này: ví dụ feed/chat là lab reviewer, không phải chức năng Learning OS. Các đề sửa sơ đồ về nghĩa (ID generator ghi DB, cache-aside, worker khác queue, ACK về service) cần duyệt như sửa bài, rồi chạy lại render toàn bộ trạng thái bị tác động.

## Cập nhật nguồn sau review

Đã hiệu chỉnh cả bốn bài theo các findings ở trên, không đổi stem của câu hỏi ngân hàng.
Shortener hiện phân biệt redirect status với cache policy/analytics, nêu collision và
allocator namespace; sơ đồ ghi mapping qua API và thể hiện cache-aside đúng hướng. Feed
phân biệt worker với durable queue/outbox, dedup fan-out, cohort/merge và ACL. Chat phân
biệt transport/ACK, session từng thiết bị, recovery cursor và giới hạn exactly-once. Pipeline
giới hạn semantics CDC/retention/watermark, không coi cùng lakehouse là atomic source of truth,
và ràng buộc replay với idempotency/state/privacy policy.

Các nguồn thực nghiệm trước được giữ nguyên với giới hạn của chúng: HTTP/SQLite redirect,
feed permission, WebSocket replay và CDC fixture không được mô tả thành benchmark/production
proof. Current render đạt cho 22 bài cuối (169 step/676 trạng thái); composite audit bao phủ
30/30 bài, 233/233 step, 932 trạng thái cùng sáu checkpoint path. Không có page error/overflow;
211 card IDs, 106 question IDs và lesson IDs giữ nguyên. Validate/content:check/typecheck,
68 Worker tests và build production đạt. Không seed/deploy.
