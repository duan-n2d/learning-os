# System Design — Bước 0: kiểm kê

Ngày 2026-12-04. Đây là kiểm kê nguồn và khoảng thiếu, chưa phải nghiệm thu nội dung hoặc blueprint mới. Không sửa deck, câu hỏi, library, learn hoặc path trong đợt này; không seed/deploy.

## Tổng quan và mốc ID

**4 deck / 211 thẻ; 106 câu; 0 library; 30 learn / 233 step.** Path có 0 chapter / 0 lesson / 0 phút học khai báo. Chưa có dự toán giờ thực hành riêng đã được review.

Có **211 ID thẻ** và **106 ID câu** duy nhất. Lưu văn bản, hash từng file và ID ở `practice/runtime-evidence/initial-inventory.json`. ID câu neo theo domain cấp file như seed; retag domain từng câu không đồng nghĩa đổi neo file.

Trùng front chuẩn hóa: **4 nhóm**; trùng stem chuẩn hóa: **0 nhóm**. Đây là so khớp chính xác sau bỏ khác biệt hoa/thường và khoảng trắng, chưa phải review trùng ý.

## Deck

| Deck | Thẻ |
|---|---:|
| `sd-architecture` | 46 |
| `sd-comm-reliability` | 54 |
| `sd-data-storage` | 59 |
| `sd-foundations-scaling` | 52 |

## Domain và difficulty

| Domain | Dễ/TB/khó | Tổng | Single/multi/text/essay | Trọng số app |
|---|---:|---:|---:|---:|
| `architecture` | 3/13/6 | 22 | 20/1/1/0 | 20 |
| `communication` | 2/9/3 | 14 | 13/1/0/0 | 14 |
| `data` | 3/12/9 | 24 | 23/1/0/0 | 24 |
| `foundations` | 4/8/2 | 14 | 13/1/0/0 | 10 |
| `reliability` | 3/9/2 | 14 | 12/1/1/0 | 14 |
| `scaling` | 2/11/5 | 18 | 17/1/0/0 | 18 |

Tổng dễ/TB/khó: **17/62/27**. Difficulty hiện là nhãn biên soạn, chưa đo bằng dữ liệu người học. Chưa chọn tỷ lệ/số câu mục tiêu theo bậc ở Bước 0.

## Chapter và toàn bộ lesson path

| Chapter | Lesson | Phút | Checkpoint theo quy ước |
|---|---|---:|---|
| Chưa có path | — | 0 | Chưa có |

## Library

| Bài | Phút khai báo | Concept đã gắn |
|---|---:|---|
| Chưa có | — | — |

## Learn

| Bài | Phút khai báo | Step | Câu check |
|---|---:|---:|---:|
| `apis` | 12 | 7 | 3 |
| `authentication-authorization` | 12 | 9 | 3 |
| `batch-stream` | 13 | 7 | 4 |
| `caching` | 14 | 9 | 4 |
| `cap-consistency` | 13 | 8 | 4 |
| `cdn` | 10 | 8 | 3 |
| `cicd-deployments` | 12 | 8 | 3 |
| `consistent-hashing` | 12 | 8 | 3 |
| `design-chat` | 12 | 9 | 3 |
| `design-data-pipeline` | 14 | 9 | 4 |
| `design-news-feed` | 12 | 7 | 3 |
| `design-url-shortener` | 12 | 8 | 3 |
| `indexes` | 12 | 8 | 3 |
| `latency-throughput` | 10 | 8 | 3 |
| `load-balancing` | 12 | 8 | 3 |
| `napkin-math` | 10 | 7 | 2 |
| `observability` | 12 | 7 | 3 |
| `pubsub-events` | 11 | 7 | 3 |
| `queues` | 12 | 7 | 3 |
| `rate-limiting` | 11 | 7 | 3 |
| `redundancy-failover` | 12 | 7 | 3 |
| `replication` | 12 | 8 | 3 |
| `request-lifecycle` | 10 | 8 | 2 |
| `sharding` | 12 | 7 | 3 |
| `sql-nosql` | 10 | 7 | 2 |
| `stateless` | 12 | 8 | 3 |
| `storage-engines` | 12 | 8 | 3 |
| `timeouts-retries` | 13 | 7 | 4 |
| `transactions-isolation` | 14 | 9 | 4 |
| `vertical-horizontal` | 10 | 8 | 2 |

Không cộng cơ học phút learn/library vào phút path: có thể các bài được đọc trong cùng buổi. Cần blueprint xác định thời gian học và thực hành trước khi đưa tổng giờ cho người học.

## Khoảng thiếu và giới hạn đã xác định

- Có 30 learn/233 step nhưng không có path.yaml và không có library. Không gọi 30 learn là 30 lesson path hoặc một lộ trình theo bậc đã hoàn thành.
- Bốn cặp front trùng cần review back/tags và quyết định giữ/xử lý từng ID. Chưa xóa hoặc đổi front. Stem không trùng chính xác không chứng minh không trùng ý.
- Cả bốn deck đang trong khoảng 25–60 thẻ. Không tách deck chỉ vì có hơn 50 thẻ khi vẫn trong khoảng cho phép.
- Cần 4–6 bậc, điều kiện vào/ra, checkpoint và dự án nối tiếp từ hệ thống nhỏ sang đo tải/failure/trade-off. Các bài URL shortener/chat/feed/pipeline hiện có sẽ được giữ tối đa và ánh xạ sau khi duyệt blueprint.
- Chưa có concept gắn vào nội dung. Cần đối chiếu các chủ đề storage, idempotency, streaming, Kafka và orchestration với registry trước khi bổ sung bài, tránh lặp nội dung data-eng/Kafka.
- Sơ đồ chưa render trong đợt kiểm kê này. Không dùng kết quả Databricks hoặc Đức để nghiệm thu 233 step của System Design.

## Từng front trùng và ID hiện có

| Front | Thẻ thứ nhất | Thẻ thứ hai |
|---|---|---|
| Session store dùng chung | `decks/sd-architecture.yaml` #3 · `s_fd058e2fc009812f` | `decks/sd-foundations-scaling.yaml` #33 · `s_c53277991caa3609` |
| JWT | `decks/sd-architecture.yaml` #9 · `s_c46931daec3fd9d1` | `decks/sd-foundations-scaling.yaml` #34 · `s_263a24da5cb2619a` |
| Single point of failure (SPOF) | `decks/sd-comm-reliability.yaml` #33 · `s_439b6deb3a7ab8bd` | `decks/sd-foundations-scaling.yaml` #20 · `s_868814c2ec3c0fa3` |
| Split-brain | `decks/sd-comm-reliability.yaml` #37 · `s_07cf292c8c701c76` | `decks/sd-data-storage.yaml` #30 · `s_09942c4287ad075b` |
## Link và nguồn chưa kiểm

Đã đối chiếu tồn tại 0 tham chiếu nội bộ; không có link nội bộ thiếu đích. Registry có 0 concept được tham chiếu, thiếu đích: 0.

Direct GET: 0/0 URL nguồn trả 200; 0 cần kiểm lại; 0 host ví dụ không truy cập. Kết quả có thời điểm và URL đích ở `practice/runtime-evidence/source-links.json`. HTTP 200 không chứng minh tính đúng của tài liệu hoặc ví dụ.

## Bước tiếp theo

Trình duyệt kiểm kê Bước 0, sau đó mới lập blueprint và track point theo 4–6 bậc. Giữ tối đa nội dung, thêm kiến thức thiếu trước chỗ cần dùng, ghi rõ tiêu chí thực hành và từng bài cần ôn. Chưa có bậc nào được đánh dấu review hoàn tất trong đợt kiểm kê này.
