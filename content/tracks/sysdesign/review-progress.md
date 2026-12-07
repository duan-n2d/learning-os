# Tiến độ review System Design

## 2026-12-07 — sửa kỹ thuật replication và partitioning

Đã cập nhật ba bài `replication`, `sharding`, `consistent-hashing` theo các phát
hiện từng bước trong review: ACK/apply/durability, lag và read-your-writes,
fencing/failover, giới hạn scale đọc, hot key/salting, scatter-gather/reshard,
expected remap và virtual-node. Không đổi stem/ID. Lúc ghi nhận ban đầu môi trường
chưa có Node/npm hoặc Python
Playwright trên PATH. Sau đó dùng Node/Playwright portable: validate, typecheck,
68 Worker tests, 184 render states trong lô sáu bài (có mouse next-button), và
composite render/ID audit đã đạt. Không seed/deploy.

## 2026-12-07 — source corrections: SQL/NoSQL, indexes, storage engines

Đã áp dụng các sửa kỹ thuật đã ghi trong `data-storage-review-findings.md` cho ba
learn (`sql-nosql`, `indexes`, `storage-engines`) và Q3/Q6 domain `data`. Không
đổi card/question/lesson ID; Q4 cần thay stem vẫn để chờ. Python/PyYAML parse cả
learn/deck/question YAML, tái tính đủ **211 card IDs và 106 question IDs** khớp
inventory ban đầu. Chưa render lại source sau sửa. `npm run validate`,
`npm run typecheck` và `npm run test:brain` chưa chạy được vì môi trường hiện tại
không có `npm`/`node`; do đó chưa đánh dấu batch này đã kiểm tra đầy đủ. Không
seed/deploy.

## 2026-12-07 — hoàn tất hiệu chỉnh nguồn 30/30 bài learn

Đã sửa tiếp bốn bài `design-url-shortener`, `design-news-feed`, `design-chat` và
`design-data-pipeline` theo bảng review từng step: cache header/analytics và xác suất
collision; outbox, idempotent fan-out, ACL và merge cursor; transport/presence multi-device,
ACK/cursor/recovery; CDC snapshot/retention, watermark, batch/stream publication, medallion,
privacy và replay semantics. Cùng với các lô trước, cả **30/30 bài, 233/233 step, 92 check**
đã có technical corrections được ghi nhận. Không đổi ID deck/câu hỏi/path; không seed/deploy.

Render current source: 30 lesson/233 step/932 browser states desktop/mobile sáng/tối qua hai
receipt (8 + 22 bài); latest batch 22/169/676, mouse navigation đạt. Sáu path checkpoints/24
trạng thái render lại; 0 page errors/overflow. Composite audit: 211 card IDs và 106 question
IDs unchanged. `npm run validate`, `npm run content:check`, `npm run typecheck`,
`npm run test:brain` (68/68) và `npm run build` đạt. Receipt:
`practice/runtime-evidence/2026-12-07-system-design-source-correction.json`.

**Part 9 chưa nghiệm thu toàn track:** còn 51 đề xuất câu, 10 đề thay stem chờ quyết định ID,
4 nhóm front trùng thẻ chưa xử lý; semantic duplicate audit toàn bank chưa hoàn tất. Cần áp
dụng những thay đổi không làm đổi ID có thể, rà theo từng ID và chốt các thay đổi ID cần thiết.
Các giới hạn runtime/vendor và link cần người dùng kiểm được ghi tại findings; source correction
không chứng nhận triển khai production.

## 2026-12-07 — sửa timeout/retry, observability và CI/CD

Đã sửa ba bài theo review từng step: deadline end-to-end và timeout theo chặng; điều kiện
retry/idempotency, số attempt qua các ranh giới, kiểu jitter/budget, breaker probe và fallback;
log redaction/cardinality, propagation/sampling của trace, SLI request vs time, error budget
và alert capacity; distinction delivery/deployment, artifact digest, rollout overlap, canary
cohort, flag side effect và expand/contract khi old writer còn hoạt động. Giữ card/question/
lesson IDs. Runtime receipts trước đó kiểm HTTP/SQLite, OTel SDK và migration fixture; chúng
không chứng minh mọi client/cloud/Kubernetes/provider hoặc tình huống production.

Render lô hiện tại đạt **18 bài/136 step/544 trạng thái** desktop/mobile sáng/tối; mouse
navigation đạt, 0 page errors/overflow. Composite source audit hiện bao phủ **26 bài/200
step/800 trạng thái**, sáu path checkpoints/24 trạng thái, 211 card IDs và 106 question IDs
không đổi. `npm run validate`, `npm run content:check`, `npm run typecheck`, `npm run
test:brain` (68/68) và `npm run build` đạt; không seed/deploy. Receipt:
`practice/runtime-evidence/2026-12-07-ops-source-correction.json`.

**Còn Part 9:** bốn bài thiết kế hệ thống (33 step) còn findings: URL shortener, news feed,
chat và data pipeline. Sau chúng vẫn cần rà các câu hỏi/độ trùng, deck trùng, link nguồn và
nghiệm thu tổng thể; 26 bài learn đã sửa không có nghĩa track đã hoàn tất.

## 2026-12-07 — sửa nguồn API, AuthN/AuthZ và rate limiting

Đã áp dụng review vào ba bài `apis`, `authentication-authorization` và `rate-limiting`:
định ranh giới idempotency theo actor/payload/thời hạn; không mặc định REST cache được,
gRPC nhanh hơn hoặc cursor luôn nhanh; mô tả GraphQL theo chi phí resolver/query; phân
biệt redirect, callback code, code exchange, token response và API call trong sơ đồ OAuth;
bổ sung JWT/opaque token validation, PKCE, object-level authorization, giới hạn cookie,
fixed/sliding window, token-bucket envelope, atomicity và lựa chọn fail-open theo rủi ro.
Giữ nguyên card/question/lesson IDs. Không kiểm OAuth provider hoặc TLS/CSRF production.

**Bằng chứng nguồn hiện tại:** 15 bài đã sửa gần nhất (bao gồm 12 bài data/replication/
messaging và ba bài này), 114 step, 456 trạng thái render desktop/mobile sáng/tối; mouse
next-button đạt, 0 page errors/overflow. Composite audit xác nhận tổng cộng 23 bài/178 step
được render từ nguồn hiện tại, 211 card IDs/106 question IDs không đổi và sáu checkpoint
path vẫn render được. `npm run validate`, `npm run content:check`, `npm run typecheck` và
`npm run test:brain` đều đạt (68/68); không seed/deploy. Receipt:
`practice/runtime-evidence/2026-12-07-api-auth-rate-source-correction.json`.

**Còn Part 9:** 7/30 bài có findings kỹ thuật chưa sửa (55 step): timeout/retry,
observability, CI/CD và bốn bài thiết kế URL shortener/news feed/chat/data pipeline.
Đây chưa phải nghiệm thu track: còn review câu hỏi/ngân hàng, 4 cụm front trùng, nguồn
ngoài và các giới hạn thực hành/runtime được liệt kê ở các báo cáo findings.

## 2026-12-07 — blueprint và sửa kỹ thuật nguồn theo bậc

Đã lập [blueprint sáu bậc và track points](blueprint-track-points.md), ánh xạ đủ 30 bài learn, bốn deck và sáu domain câu hỏi. Ước tính workload là 6,5 giờ học có hướng dẫn và 22 giờ thực hành riêng. Path source gồm sáu checkpoint; validate, browser render và quiz UI đã đạt với fixture, chưa seed.

Đã sửa giữ ID cho `request-lifecycle`, `latency-throughput`, `napkin-math`, `vertical-horizontal`, `load-balancing`; chỉ đổi explanation của một câu foundations, giữ stem/ID. Arithmetic fixture, sizing fixture, loopback HTTP fixture, census ID audit cùng `npm run validate` và `npm run content:check` đạt. 211 card IDs và 106 question IDs unchanged. Receipts: `foundation-technical-amendments.json`, `scaling-technical-amendments.json`, `foundation-assumption-check.json`, `scaling-assumption-check.json`, `health-detection-http-check.json`.

Đã kết hợp receipt render: 22 bài không đổi vẫn khớp lượt 699 trạng thái cũ; tám bài đã sửa đạt 256 trạng thái mọi bước desktop/mobile sáng/tối; path đạt 24 trạng thái và sáu lần gọi checkpoint. `check_current_source_render.py` xác nhận coverage/hash, 0 lỗi page, 0 tràn ngang và ID không đổi. Browser dùng API fixtures, không ghi production.

**Chưa nghiệm thu:** câu HTTPS trong bank vẫn thiếu transport ở stem; năm stem đề xuất và bốn cụm front trùng chưa có quyết định nên không áp dụng migration/archive. 22 bài learn còn findings; semantic review, phần lớn nội dung/câu hỏi và nghiệm thu toàn track vẫn còn. Không seed/deploy.

## 2026-12-04 — hoàn tất lần đọc đầu thẻ và ngân hàng câu hỏi

Đã ghi nhận xét riêng cho [75 thẻ còn thiếu receipt](remaining-card-review.md), hợp với 136 ID có bằng chứng trước thành **211/211 thẻ**. Đã đọc đủ stem/options/answer/explanation của **106/106 câu** trong sáu bank, ghi [nhận xét theo domain và hai cặp gần trùng](question-bank-review.md). Đây là phủ lần đọc đầu, không phải nội dung đã được sửa/nghiệm thu.

Có [15 đề sửa bổ sung](bank-completion-question-proposals.md), gồm năm stem mới cần duyệt. [Old→new cụ thể](bank-completion-id-map.md). Tổng hiện hành **51 đề xuất/10 stem**, không đếm data Q6 hai lần. Hai đề thay câu gần trùng giữ số lượng bank: reliability Q14 thay bài hỏi lại p99, architecture Q2 thay bài lặp tình huống local session sau LB. Bốn cặp front trùng vẫn chưa xử lý.

`record_bank_card_review.py` đã đối chiếu nội dung đầy đủ/ID của 211 thẻ và 106 câu với mốc kiểm kê: **0 thay đổi nội dung, 0 đổi ID**; kiểm hash 30 bài/233 step/92 check cũng đạt. `validate` và `content:check` exit 0. Sửa kiến thức, blueprint/path/mốc bậc và kiểm trùng lại sau sửa còn chờ; chưa seed/deploy lô này.

## 2026-12-04 — review bốn bài thiết kế hệ thống

Đã đọc URL shortener, news feed, chat và data pipeline: 33 step/13 check, architecture Q5–Q18 và 28 thẻ liên quan. Chrome kiểm 302 có freshness vẫn được cache; SQLite kiểm fan-out replay/quyền xem; ba phiên WebSocket thật kiểm replay thiếu tin/dedup. Tám test CDC tái dùng từ data-eng đạt, không viết lại nội dung chung. [Báo cáo theo từng step, check và giới hạn](system-design-review-findings.md).

Tổng **30/30 learn, 233/233 step, 92 check** đã đọc/ghi phát hiện, **chưa sửa kiến thức hoặc nghiệm thu toàn track**. Có tám đề xuất câu mới, chỉ architecture Q6 đề nghị đổi stem: `s_2f02322aae099f25` → `s_a2360fdab4797dab`. Tổng 36 đề xuất/năm stem chưa áp dụng. `validate` và `content:check` exit 0. Blueprint/path/mốc bậc và bốn nhóm front trùng vẫn chờ giải quyết. Không seed/deploy lô review này; bản sửa hiển thị `da24ea8` đã phát hành riêng.

## 2026-12-04 — review timeout/retry, observability và CI/CD

Đã đọc thêm ba bài/22 step/10 check, 12 câu liên quan và 19 thẻ. HTTP/SQLite kiểm tác dụng còn xảy ra sau timeout, 27 call qua ba lớp retry và breaker reviewer; OTel SDK 1.45.2 truyền context thật qua HTTP, năm span; SQL kiểm old-writer sau backfill và reader cũ sau contract. Workflow hiện có hai build, chưa sửa hoặc trigger. [Báo cáo chi tiết và đề xuất code riêng](reliability-operations-review-findings.md).

Tổng **26/30 learn, 200/233 step** đã review/ghi phát hiện, chưa nghiệm thu. Năm đề xuất câu mới chưa áp dụng, gồm hai stem; tổng 28 đề xuất, bốn stem data Q4/Q20 và reliability Q8/Q13 cần duyệt ID. Không thay bài/thẻ/câu hỏi nguồn, không seed/deploy. Blueprint và bốn nhóm front trùng vẫn chưa giải quyết.

## 2026-12-04 — review API, auth và rate limiting

Đã đọc thêm ba bài/23 step/9 check, 12 câu liên quan và 25 thẻ. Chrome/HTTP/SQLite kiểm quyền tài nguyên, HttpOnly, receipt idempotency và pagination; Redis 7.0.15 riêng trên WSL kiểm TTL/race, Lua, sliding/token bucket và 20 request HTTP đồng thời (3 đạt/17 trả 429). Process/server/browser fixture đã dừng. Chưa kiểm OAuth/OIDC/JWT, TLS/CSRF xuyên site hoặc GraphQL/gRPC runtime. [Review chi tiết](api-auth-rate-review-findings.md).

Tổng **23/30 learn, 178/233 step** đã review/ghi phát hiện, chưa nghiệm thu. Bảy đề xuất explanation mới giữ ID, chưa áp dụng; tổng 23 đề xuất, vẫn hai stem data Q4/Q20 cần duyệt. Không sửa nội dung bài/thẻ/câu hỏi nguồn; không seed/deploy. Blueprint và bốn nhóm front trùng vẫn còn.

## 2026-12-04 — review queue, pub/sub và batch/stream

Đã đọc thêm ba bài/21 step/10 check, communication Q6–Q14 và 22 thẻ cùng tag. Kiểm SQLite và HTTP loopback các khoảng lỗi dedup/side effect/outbox cùng xử lý song song đảo thứ tự. Chạy lại runner Spark 4.3.0 có sẵn ở data-eng trên WSL, lưu kết quả riêng tại sysdesign; không viết lại bài hoặc sửa nguồn data-eng. [Review chi tiết và giới hạn](messaging-stream-review-findings.md).

Tổng **20/30 learn, 155/233 step** đã review/ghi phát hiện, chưa nghiệm thu. Năm đề xuất explanation mới giữ stem/ID, chưa áp dụng; tổng 16 đề xuất, hai stem Q4/Q20 vẫn chờ duyệt. Không sửa bài/thẻ/câu hỏi nguồn, không seed/deploy. Blueprint và bốn nhóm front trùng vẫn còn.

## 2026-12-04 — review CAP, transaction/isolation và dự phòng

Đã đọc thêm ba bài/24 step/11 check, data Q18–Q24, reliability Q1–Q3 và 24 thẻ liên quan. Chạy DuckDB 2.0.1 thật: snapshot ổn định, write skew của hai transaction khác dòng, xung đột khi cùng sửa một dòng. Kiểm 140 cấu hình giao tập và phản ví dụ quorum bằng SQLite riêng; RTO/RPO chỉ kiểm số học giả định, chưa diễn tập failover thật. [Báo cáo theo từng bước](consistency-isolation-review-findings.md).

Tổng **17/30 learn, 134/233 step** đã review/ghi phát hiện, chưa nghiệm thu. Bốn đề xuất câu mới chưa áp dụng; cộng các lô trước thành 11 đề xuất, hai stem data Q4/Q20 cần duyệt ID. Không thay bài/thẻ/câu hỏi nguồn, không seed/deploy. Blueprint và bốn nhóm front trùng vẫn chờ xử lý.

## 2026-12-04 — review replication, sharding và consistent hashing

Đã đọc thêm ba bài/23 step/9 check, Q9–Q17 domain data và 19 thẻ cùng tag trong sd-data-storage. Kiểm ánh xạ mod/vòng/vnode, replica khác máy và copy dữ liệu bằng fixture xác định; dùng SQL thật trong SQLite riêng để minh họa lag, receipt/apply, thiếu ghi sau promote và epoch guard. Chưa kiểm cluster PostgreSQL/MySQL/Cassandra/Redis thật. [Review từng bước và kết quả](replication-partition-review-findings.md).

Tổng **14/30 learn, 110/233 step** có review kỹ thuật/ghi phát hiện, chưa nghiệm thu. Bốn đề xuất Q10/Q14/Q15/Q17 giữ stem/ID, chưa áp dụng; cộng ba đề xuất lô trước thành bảy, chỉ Q4 đề nghị đổi stem/ID. Blueprint và xử lý trùng vẫn chờ duyệt. Không thay nguồn bài/thẻ/câu hỏi, không seed/deploy lô này.

## 2026-12-04 — review SQL/NoSQL, index và storage engine

Đã đọc thêm ba bài/23 step/8 check và tám câu đầu domain data. Đối chiếu query plan SQLite, rollback/commit/JSON và bằng chứng crash process với WAL. Có ba đề xuất sửa câu, trong đó một đề xuất đổi stem/ID; tất cả chưa áp dụng. [Phát hiện theo từng bước và giới hạn thực nghiệm](data-storage-review-findings.md); [đề thay cụ thể](question-review-decisions.md).

Tổng **11/30 learn, 87/233 step** đã review kỹ thuật và ghi phát hiện; chưa nghiệm thu. Nguồn ba bài và toàn bộ thẻ/câu hỏi không đổi trong lô này. Blueprint và xử lý trùng còn chờ duyệt. Không seed/deploy lô review này.

Bản phát hành `da24ea8` đã đưa riêng sửa hiển thị bảy learn System Design lên production, không bao gồm các sửa kiến thức/câu hỏi đề xuất ở đây.

## 2026-12-04 — review stateless/caching/CDN

Đã đọc thêm ba bài/25 step/10 check. Tái hiện stale refill sau invalidation bằng SQLite/thread; kiểm private/no-store/no-cache và URL hash bằng Chrome với HTTP origin cục bộ. No-cache trong lần chạy này trả 200 từ origin, không tự tạo 304; conditional GET được kiểm riêng. [Báo cáo chi tiết và giới hạn](cache-review-findings.md).

Tổng **8/30 learn, 64/233 step** có review kỹ thuật và phát hiện còn chờ sửa, không phải tám bài đã nghiệm thu. Nguồn/ID không đổi trong lô này; blueprint và quyết định xử lý trùng vẫn chờ duyệt. Không seed/deploy.

## 2026-12-04 — review sizing/scaling/load balancing

Đã đọc thêm ba bài/23 step/7 check, kiểm số học và chạy mô hình HTTP loopback gồm ba backend và một balancer. Có lỗi 503 trước health probe; sau khi loại backend lỗi, các request tiếp theo của mô hình đều 200. Đây là mô hình reviewer, không phải kiểm AWS/NGINX hoặc benchmark production. [Phát hiện và giới hạn đầy đủ](scaling-review-findings.md).

Tổng năm bài/39 step có review kỹ thuật ghi phát hiện, chưa sửa kiến thức hoặc nghiệm thu bậc. Nguồn ba bài và ngân hàng giữ nguyên; blueprint và các quyết định ID vẫn chờ duyệt.

## 2026-12-04 — render toàn bộ và review giới hạn

Đã sửa bố trí tám nhãn trong bảy learn và kiểm nguồn cuối: **699 trạng thái / 30 motion** đều đạt; validate/content:check exit 0. Giữ nguyên 211 thẻ, 106 câu và mọi ID. [Phạm vi và bằng chứng](render-review.md).

Đã review bốn cặp thẻ trùng và hai bài nền tảng; phát hiện/đề xuất ghi riêng, chưa áp dụng thay đổi thẻ hoặc kiến thức. Bốn nhóm trùng vẫn còn. Blueprint/path/mốc bậc chờ duyệt; chưa nghiệm thu toàn track, không seed/deploy.

## Mốc kiểm kê ban đầu

Đã hoàn tất kiểm kê nguồn Bước 0 ngày 2026-12-04. Có 211 thẻ, 106 câu, 0 library và 30 learn. Xem [kiểm kê đầy đủ và khoảng thiếu](inventory-review.md).

Chưa sửa nội dung/ID, chưa review theo bậc hoặc nghiệm thu toàn track. Chờ duyệt kiểm kê trước khi lập blueprint/track point theo goal-objective.md. Không seed/deploy.
