# Review 75 thẻ còn thiếu bằng chứng riêng

Ngày 2026-12-04. Đã đọc toàn bộ front/back/example/tags của 52 thẻ `sd-foundations-scaling` và 23 thẻ đầu `sd-data-storage`. Đây là nhận xét/đề sửa, chưa thay nguồn hoặc ID. Số thứ tự là vị trí trong deck hiện tại, được receipt gắn hash và lưu đầy đủ nội dung gốc. “Giữ” chỉ nghĩa chưa tìm lỗi riêng trong lần đọc này, không phải nghiệm thu toàn track hoặc xác nhận không còn trùng ý.

## sd-foundations-scaling — 52 thẻ

| # | Front | Kết luận và lý do/ví dụ cần bổ sung |
|---|---|---|
| 1 | Latency là gì? | Bổ sung boundary: end-to-end ở client khác server latency/TTFB. Response lớn có thể có TTFB thấp nhưng nhận xong lâu. ms là đơn vị thông dụng, không bắt buộc. |
| 2 | Throughput là gì? | Sửa “độc lập”: là đại lượng khác latency nhưng có quan hệ theo workload/capacity và Little. Khi tăng concurrency, throughput có thể tăng rồi bão hòa trong khi latency tiếp tục tăng. |
| 3 | QPS / RPS | Giữ định nghĩa, phân biệt arrival/admitted/completed và cửa sổ đo. Retry có thể làm request vào tăng dù số tác vụ nghiệp vụ không tăng. |
| 4 | Định luật Little | Sửa thành số trung bình trong cùng hệ/boundary, gồm chờ, không suy số thread tối thiểu. Ví dụ 500/s × 0,04s = 20 in-flight trung bình; async có thể giữ nhiều request bằng ít thread. |
| 5 | Percentile p50, p95, p99 | Bổ sung cách tính quantile/ties; “99% nhanh hơn” không luôn đúng nghiêm ngặt khi bằng nhau. 990 mẫu 1ms + 10 mẫu 1.000ms cho p99 nearest-rank 1ms. |
| 6 | Tail latency | Ví dụ 63% chỉ khi 100 biến chậm 1% độc lập. Nếu chậm cùng một sự cố thì xác suất ít nhất một chậm có thể chỉ 1%; không suy từ các marginal riêng. |
| 7 | Headroom | Giữ ý dự phòng, giới hạn theo mô hình tải/bottleneck. Không hứa mọi utilization 95% đều có cùng mức latency; cần đo saturation/queue và SLO. |
| 8 | RTT | Sửa “một gói đi/quay về” thành round trip quan sát; gói trả không nhất thiết là cùng gói. 0,5/100–150ms chỉ số minh họa, không cam kết mọi DC/liên lục địa. |
| 9 | Các bước khi mở một trang HTTPS | Gắn mô hình TCP + TLS 1.3 mới, không resumption/0-RTT. HTTP/3 dùng QUIC; DNS/kết nối có thể tái dùng, không phải mọi HTTPS trả từng handshake như nhau. |
| 10 | DNS làm gì và cache thế nào? | Bổ sung A/AAAA, CNAME/negative cache và resolver/OS/browser. TTL không bảo đảm mọi client đổi IP ngay tại thời điểm bản ghi nguồn đổi. |
| 11 | TCP 3-way handshake | Giới hạn mô hình TCP thông thường; không khẳng định trước mọi byte ứng dụng trong mọi trường hợp (Fast Open là ngoại lệ). Không suy HTTP/3 cần TCP. |
| 12 | TLS 1.3 so với 1.2 về handshake | Nêu full handshake thông thường; resumption và early data có điều kiện/rủi ro replay. Không gộp RTT TCP vào số RTT TLS. |
| 13 | HTTP keep-alive | Giữ ý reuse với HTTP trên TCP; HTTP/1 persistent khác HTTP/2 multiplexing, HTTP/3 không dùng TCP. Không bảo đảm kết nối không hết idle timeout. |
| 14 | Độ lớn latency RAM so với SSD | Số ns/µs/ms phải ghi là giả định ước lượng; RAM→SSD ví dụ 1.000×, SSD→HDD 100×. Không dùng làm benchmark phần cứng hiện hành. |
| 15 | Số giây trong một ngày (để ước lượng) | Giữ 86.400 và làm tròn 100.000 khi ước lượng thô; ghi sai số: 1 tỷ/ngày thật khoảng 11.574/s, không dùng 10.000 để chốt capacity sát trần. |
| 16 | Peak so với trung bình QPS | Bỏ “thường 2–5” như dữ kiện chung. Chọn hệ số có số đo/giả định rõ; event mở bán có peak lớn hơn nhiều. |
| 17 | Ước lượng dung lượng lưu trữ | Giữ công thức payload, bổ sung compression/replica/index/metadata/backup và decimal vs binary. 10 triệu × 1KB decimal = 10GB/ngày trước overhead. |
| 18 | Vertical scaling (scale up) | Bỏ hứa không đổi code: tuning/cấu hình/license/restart có thể đổi. Một instance độc lập là SPOF, scale up không tự loại redundancy đã có. |
| 19 | Horizontal scaling (scale out) | Sửa “gần như không trần/đòi stateless”: quota, shared DB và coordination tạo trần; stateful DB vẫn scale ngang bằng partition/replication. Stateless app chỉ làm routing đơn giản hơn. |
| 20 | Single point of failure (SPOF) | Định nghĩa đúng; là một trong bốn front trùng đã review riêng. Giữ ID đến khi duyệt archive, không sửa front chỉ để hết trùng. |
| 21 | Vì sao database khó scale ngang hơn tầng app? | Giữ state/consistency/cross-shard; tránh hàm ý mọi query đều cần mạnh nhất quán hoặc app stateless không có bottleneck. |
| 22 | Load balancer | Không đồng nhất một địa chỉ logic với một instance SPOF. TLS termination tùy L4/L7/cấu hình; health probe có cửa sổ lỗi, không phát hiện tức thì. |
| 23 | L4 load balancer | Nêu phân luồng theo transport/flow, không bảo đảm luôn nhanh hơn L7. Ví dụ sản phẩm phụ thuộc listener/config; không gán mọi TLS behavior từ tên tầng. |
| 24 | L7 load balancer | Giữ routing path/header; TLS termination và chi phí là lựa chọn triển khai. Không khẳng định L4 tuyệt đối chỉ có IP/port mà không state TCP/health. |
| 25 | Round robin | Giữ đánh đổi server/request đồng đều. Phân biệt chia connection với request; một HTTP/2 connection có thể mang nhiều stream. |
| 26 | Least connections | Ít connection là proxy tải, không phải ít request/CPU nhất. Với multiplexing, một connection có thể chứa nhiều việc; cần đo và chọn least-requests/load-aware nếu phù hợp. |
| 27 | IP hash / consistent hash trong LB | Sửa “luôn cùng server”: chỉ với cấu hình membership/hash ổn định; server bị loại/thêm làm đổi mapping. IP chung sau NAT có thể lệch tải. |
| 28 | Health check | Giữ active/passive; thresholds/readiness/liveness tùy hệ. Probe quá nặng tự gây lỗi, false positive/negative và delay cần nêu; lab HTTP trước đã kiểm cửa sổ 503. |
| 29 | Connection draining | Nêu timeout/giao thức/in-flight bounds. Draining có thể giảm cắt ngang, không bảo đảm tải file dài hơn deadline sẽ hoàn tất; WebSocket cần chính sách reconnect. |
| 30 | Làm sao tránh LB là SPOF? | Hai process chưa đủ nếu cùng máy/nguồn điện/config. VIP hoặc cloud đa zone cần failover/routing/health phù hợp, không tự loại common-cause failure. |
| 31 | Stateless server | Không giữ session nghiệp vụ bắt buộc ở đúng instance, vẫn có connection/cache/log tạm. Store chung, auth và version tương thích mới cho phép request sang instance khác. |
| 32 | Sticky session | Không luôn tránh sửa app hoặc luôn mất session khi một máy chết: phụ thuộc replication/external store. Affinity không thay độ bền dữ liệu. |
| 33 | Session store dùng chung | Xóa key chặn kiểm tra mới khi mọi nơi đọc trạng thái hiện hành; không hủy request đã authorize, không xóa local cache ngay. Front trùng đã có đề xuất giữ bản này. |
| 34 | JWT | JWT có thể ký/MAC hoặc mã hóa; mô hình đang dạy là signed JWT với claims đọc được. Phải kiểm signature/algorithm/issuer/audience/exp và authorization. Front trùng đã có quyết định đề xuất giữ bản này. |
| 35 | Access token và refresh token | Vài phút là chính sách ví dụ, không bắt buộc. Refresh token có thể opaque hoặc self-contained; thu hồi refresh không làm access token đang còn hạn vô hiệu tức thì. |
| 36 | Cache-aside | Xóa cache sau DB commit vẫn có stale-refill race; cache hỏng có thể làm DB quá tải. Lab hai thread/SQLite trước chứng minh race, không hứa app luôn chạy bình thường. |
| 37 | Write-through | Sửa “cache luôn mới”: consistency phụ thuộc thứ tự, thất bại từng nửa, concurrent writers và ranh giới commit. Ghi hai nơi trong một call không tự tạo transaction chung. |
| 38 | Write-around | Nếu key đã có trong cache thì ghi DB bỏ qua cache có thể để bản cũ; cần invalidation/version/TTL theo contract. Không chỉ quyết định có nạp cache cho key mới. |
| 39 | Write-back (write-behind) | Mất dữ liệu phụ thuộc persistence/replica/ACK/failure model; ghi RAM trước có rủi ro, không khẳng định mọi cache restart đều mất. Nêu backlog/backpressure. |
| 40 | Hit ratio | 95% hit chỉ suy 5% logical misses; DB calls có thể khác do coalescing, retries, revalidation, writes và negative cache. Giữ số như mô hình một miss→một read. |
| 41 | TTL của cache | TTL tính từ lần set/refresh, không tự là cận độ cũ từ commit nguồn nếu stale refill/reset TTL. Hết hạn logic khác thu hồi bộ nhớ vật lý tức thì. |
| 42 | Cache invalidation | Giữ xóa + TTL như biện pháp có giới hạn; thêm example concurrent stale refill và version/fence theo yêu cầu nhất quán. Không coi TTL là proof luôn đúng. |
| 43 | LRU và LFU | Định nghĩa lý tưởng đúng, Redis dùng thuật toán xấp xỉ/cấu hình, không mặc định luôn LRU. Ghi `allkeys-lru` là ví dụ policy được chọn. |
| 44 | Cache stampede | Single-flight/lock cần lease/timeout/failure và không cho stale ở dữ liệu cần thu hồi quyền. Lock hết hạn có thể tạo hai loader; jitter riêng không giải quyết key đơn nóng. |
| 45 | Jitter TTL | Giữ tách thời điểm hết hạn nhiều key; không giải quyết tự thân nhiều request cùng một key miss. Chọn độ lệch không phá freshness budget. |
| 46 | Cache penetration | Negative cache TTL ngắn cần invalidation khi key được tạo và phân tách tenant/quyền. Bloom không false-negative cho tập đã thêm không đồng nghĩa snapshot cũ luôn an toàn. |
| 47 | CDN | Giữ nội dung gần người dùng khi cacheable/hit; miss, route hoặc nội dung riêng có thể vẫn đi origin. Không hứa luôn latency thấp hơn. |
| 48 | Origin shield (tiered cache) | Cache tầng giữa có thể giảm fetch trùng; coalescing phải được hỗ trợ/cấu hình, không suy mọi concurrent miss chỉ có một upstream request. |
| 49 | Cache-Control header | `private` cấm shared cache lưu, không chỉ định độc quyền một loại browser; `max-age` còn bị private/no-store/authorization và điều kiện khác chi phối. `s-maxage` cho shared cache. |
| 50 | Cache busting bằng tên file có hash | URL đổi tạo key mới nếu cache key không bị cấu hình bỏ phần đó; phải cập nhật HTML/manifest và giữ asset cũ đủ lâu. Không xóa bản cũ trong cache. |
| 51 | Purge CDN | Thời gian/phạm vi/chi phí tùy nhà cung cấp; không hứa purge mọi tầng browser ngay. URL có phiên bản tốt cho immutable asset, không thay xóa dữ liệu nhạy cảm. |
| 52 | Khi nào không nên cache ở CDN? | Giữ cảnh báo shared cache dữ liệu riêng. `private` vẫn cho private cache; `no-store` phù hợp khi không muốn lưu response. Không coi cache header thay authorization/TLS. |

## sd-data-storage — 23 thẻ đầu

| # | Front | Kết luận và lý do/ví dụ cần bổ sung |
|---|---|---|
| 1 | Khi nào nên mặc định chọn relational database? | Giữ chọn theo transaction/query/quan hệ. Lookup key hoặc ghi lớn không tự đủ lý do bỏ relational: primary key, partition/replica hoặc tuning có thể đáp ứng; cần đo workload. |
| 2 | Document store phù hợp với dữ liệu nào? | Aggregate là ví dụ tốt, không phải cấm join/transaction ở mọi document engine. Schema linh hoạt vẫn cần validation/evolution và giới hạn document. |
| 3 | Key-value store dùng cho việc gì? | Sửa khẳng định value luôn blob/không query nội dung khi nêu Redis/DynamoDB: sản phẩm có cấu trúc dữ liệu/filter/index. Mô hình KV cơ bản ưu tiên truy cập key, khả năng cụ thể tùy engine. |
| 4 | Wide-column store là gì? | Bỏ hứa ghi “cực nhanh”: cần partition/key/query/replication đúng và benchmark. Tránh gán một mức hỗ trợ JOIN chung cho mọi engine/extension. |
| 5 | Polyglot persistence | Giữ đánh đổi; thêm ownership/source of truth, transaction boundary, reindex/rebuild và chi phí on-call. Không thêm loại DB chỉ vì có ví dụ. |
| 6 | Index B-tree tăng tốc truy vấn thế nào? | Giữ tìm kiếm theo cây; tổng chi phí còn scan số dòng khớp/heap/I/O. ORDER BY chỉ được tránh sort khi khớp thứ tự/collation/điều kiện index. |
| 7 | Full table scan | Giữ điều kiện phần lớn bảng; plan còn phụ thuộc stats/cache/correlation/parallelism. Không suy scan luôn tệ hoặc tốt chỉ từ số hàng. |
| 8 | Leftmost prefix rule | Bổ sung skip scan/optimizer: thiếu cột đầu vẫn có thể dùng index hiệu quả ở một số phân bố/engine. Lab SQLite trước đã có `ANY(country)`; tránh luật “không dùng được”. |
| 9 | Thứ tự cột trong composite index nên chọn thế nào? | Equality trước range là hướng dẫn theo query; thứ tự giữa hai equality không chỉ quyết định bằng selectivity. Range sau vẫn có thể lọc/index skip-scan tùy engine; đo plan. |
| 10 | Covering index | Sửa “không đọc bảng” vô điều kiện: PostgreSQL cần visibility map/MVCC, INCLUDE chỉ tạo khả năng index-only. Đề sửa data Q6 đã có, không tạo đề xuất thứ hai cho cùng ID. |
| 11 | Selectivity của index | Nêu rõ convention: planner thường gọi selectivity là tỷ lệ ước lượng khớp; “tính chọn lọc cao” thường diễn đạt ít dòng. Boolean 1% hiếm vẫn có thể hưởng partial index; cardinality thấp không tự vô ích. |
| 12 | Chi phí của việc thêm index | Giữ chi phí write/storage/cache; không phải mỗi UPDATE buộc cập nhật mọi index, ví dụ PostgreSQL HOT có điều kiện. Index không dùng còn có thể phục vụ constraint, không tự xóa. |
| 13 | Hash index vs B-tree index | Giữ khác equality/range, nhưng prefix LIKE dùng B-tree phụ thuộc pattern/collation/operator class. “Mặc định” là ví dụ engine, không chung mọi store. |
| 14 | Write-ahead log (WAL) | Nêu WAL phải bền trước data page tương ứng theo cấu hình; crash recovery xử lý commit/uncommitted, không replay mọi log thành dữ liệu đã commit. Lab crash process trước không phải power-loss test. |
| 15 | B-tree storage engine | Cần sửa sự thật về PostgreSQL: dữ liệu bảng ở heap, index tách riêng; InnoDB clustered B-tree khác cấu trúc đó. Không gom cả hai thành bảng được lưu B-tree/in-place update đơn giản. |
| 16 | LSM-tree | Giữ memtable/WAL/SST/compaction như kiến trúc thông dụng; WAL có thể tùy durability config. Ghi tuần tự không bảo đảm luôn nhanh khi compaction debt/write stalls tăng. |
| 17 | SSTable | Giữ file sorted/immutable trong mô hình LSM; compaction tạo file mới và thay manifest. “Không bao giờ sửa” thuộc contract file, không phải dữ liệu logic không thay đổi. |
| 18 | Memtable | Giữ cấu trúc nhớ/flush, kích hoạt flush còn theo kích thước/pressure/timer. WAL là cơ chế durability thông dụng, không bảo đảm không mất nếu ACK trước fsync hoặc lỗi ngoài failure model. |
| 19 | Compaction trong LSM | Bỏ tombstone cần đủ điều kiện an toàn (replica/repair/overlap/version), không chỉ hết thời gian. Compaction style quyết định write/read/space amplification, không số cố định. |
| 20 | Tombstone | Phân biệt hết grace period với an toàn purge; replica chưa nhận delete có thể phục hồi dữ liệu cũ sau purge sai. Cần chính sách repair/retention theo engine. |
| 21 | Write amplification | Giữ ratio physical/logical bytes, nêu ranh giới đo (engine/device/WAL/replicas) trước so sánh. Hai benchmark khác boundary không so trực tiếp. |
| 22 | Bloom filter trong LSM | Giữ no false negative với cấu trúc đúng/tập đã thêm, không bảo đảm trước corruption hoặc filter stale. False positive làm đọc thêm chứ không trả dữ liệu sai nếu vẫn kiểm store. |
| 23 | B-tree hay LSM cho workload ghi cực nhiều? | Là ứng viên theo workload, không đồng nhất ACID chỉ có B-tree hoặc LSM không transaction. Cần đo compaction, tail latency, range/point read và durability. |

## Bằng chứng, nguồn và phần còn lại

Các nhận xét boundary/cache/index dùng lại lab hiện có, không chạy lại để tạo bằng chứng dư. PostgreSQL heap/visibility/skip-scan được đối chiếu [page layout](https://www.postgresql.org/docs/current/storage-page-layout.html), [index-only scan](https://www.postgresql.org/docs/current/indexes-index-only-scans.html), [multicolumn index](https://www.postgresql.org/docs/current/indexes-multicolumn.html). KV abstraction được phân biệt với [DynamoDB Query filter](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.FilterExpression.html); chưa chạy DynamoDB thật.

Điều kiện giao thức/token/eviction đối chiếu [TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html), [HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.html), [JWT](https://www.rfc-editor.org/rfc/rfc7519.html) và [Redis key eviction](https://redis.io/docs/latest/develop/reference/eviction/). Đây là review tài liệu/mô hình, không ghi là đã benchmark mọi sản phẩm được nêu.

Receipt `practice/runtime-evidence/remaining-card-review.json` giữ đủ 75 row nguồn, hash/ID và từng nhận xét. Hợp với sáu receipt card-review trước có 211 ID phân biệt; source của cả bốn deck vẫn bằng mốc kiểm kê. Đây là phủ lần đọc đầu, **không phải 211 thẻ đã được sửa/kiểm lại/nghiệm thu**. Bốn cặp front trùng chưa xử lý và những nhận xét đồng chủ đề có thể yêu cầu gộp sau khi duyệt blueprint.
