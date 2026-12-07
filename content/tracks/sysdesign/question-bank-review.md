# Review lần đọc đầu toàn bộ 106 câu System Design

Ngày 2026-12-04. Đã đọc stem/options/answer/explanation/difficulty của sáu bank hiện tại. Không thay nguồn hoặc seed. Đây là phủ lần đọc và phát hiện còn chờ sửa, không phải 106 câu đã nghiệm thu hoặc chứng minh không còn mọi trùng ý.

## Phủ review và nhận xét

| Domain | Câu đã đọc | Nhận xét cụ thể |
|---|---:|---|
| foundations | 1–14 | Q1 cần giới hạn TCP/full TLS, Q3 không suy số thread từ Little, Q5 thiếu độc lập. Q10/Q11 cần cùng boundary/điều kiện đo; Q13 batch 500ms chưa chứng minh SLO 2s, Q14 không suy capacity DB từ QPS. Q2 chọn reuse phù hợp trong options; Q4 chọn tail metric đúng; Q6 là xu hướng hàng đợi chứ không benchmark; Q7/Q8 tính đúng đơn vị/replica; Q9 batch/parallel cần giới hạn concurrency; Q12 hai đại lượng khác nhau nhưng không độc lập vật lý. |
| scaling | 1–18 | Q1/Q2 scale-up/SPOF phù hợp các lựa chọn, không tự là tối ưu mọi workload; Q3 đúng chẩn đoán local session. Q4 routing path cần L7 theo mô hình; Q5 connection chỉ proxy tải; Q6 probe nặng gây tải; Q7 draining có deadline; Q8 cần dự phòng LB và domain lỗi. Q9 không hủy request đã authorize; Q10 refresh revocation không vô hiệu access token tức thì. Q11 stale refill; Q12 10 triệu là mô hình mỗi miss một DB read. Q13 jitter nhiều key + single-flight từng key; Q14 xử lý cache key hiện hữu; Q15 policy được chọn, không default Redis. Q16 video cần công khai/khóa cache và quyền đúng; Q17 đổi asset URL phải cập nhật HTML và giữ asset cũ; Q18 shield cần coalescing để gộp concurrent miss. |
| data | 1–24 | Q1 KV RAM phù hợp options, dưới 1ms cần đo boundary; Q2/Q21 transaction/atomicity đúng trong cùng ranh giới. Q3 hai equality orders có thể dùng; Q4 skip scan; Q5 full scan phần lớn bảng hợp lý; Q6 visibility map; Q7 LSM là ứng viên cần benchmark; Q8 Bloom trong tập đúng không false-negative. Q9 single-leader không nhân write; Q10 pin leader có giới hạn; Q11 async failover có thể mất ghi; Q12 range hot shard; Q13 hot key cần split/cache có contract tổng hợp; Q14 co-location chỉ khi placement thật khớp; Q15 rehash không tự di chuyển data; Q16 vnode không chữa hot key; Q17 giới hạn cân bằng. Q18/Q19 CAP theo operation/partition; Q20 giao quorum chưa đủ linearizability; Q22 chuẩn SQL và mức isolation engine phải phân biệt; Q23 write skew đúng schedule; Q24 saga bù có thể lỗi, không rollback ACID tự động. |
| communication | 1–14 | Q1 receipt idempotency cần scope/atomicity; Q2 REST cũng có projection, chọn GraphQL trong options; Q3 keyset cần stable order/tie-break; Q4 gRPC hợp các lựa chọn nhưng không cam kết luôn nhanh nhất; Q5 idempotence về intended effect khác status code. Q6 queue tách thời gian nhưng backlog/queue failure còn tác động; Q7 marker/side-effect atomicity; Q8 DLQ policy không tự chữa lỗi; Q9 subscription riêng đúng fan-out, delivery tùy broker. Q10 key/partition và worker order; Q11 outbox vẫn có phát trùng; Q12 stream là ứng viên cho freshness giây, chưa chứng minh latency; Q13 watermark tùy operator/engine; Q14 kappa replay vẫn cần log/input/logic đủ. |
| reliability | 1–14 | Q1 phép nhân đúng với độc lập đã nêu; Q2 split-brain/fencing; Q3 RPO không phải downtime. Q4 token capacity/refill có burst bound, không cứng 10 ở mọi cửa sổ giây; Q5 fixed-window/sliding exact vs approximation; Q6 429/Retry-After hợp lý. Q7 timeout tài nguyên/deadline, Q8 số retry boundary chưa rõ; Q9 jitter giảm đồng bộ không thay retry budget; Q10 half-open probes tùy config; Q11 retry cần budget/idempotence; Q12 trace context/span đầy đủ mới thấy chain; Q13 cần đơn vị SLI; Q14 gần trùng foundations Q4, đề thay kiểm percentile gộp. |
| architecture | 1–22 | Q1 object authorization đúng; Q2 gần trùng scaling Q3, đề thay stale-disconnect cleanup. Q3 OIDC claims cần verification; Q4 PKCE có giả định verifier không bị lộ, không thay CSRF/TLS/XSS. Q5 hot set không tự suy từ read ratio, Q6 302/cache sai; Q7 collision constraint hợp lý. Q8/Q9 fan-out/hybrid có retry/ACL/dedup; Q10 WebSocket phù hợp options nhưng không duy nhất; Q11 seq có contract; Q12 dedup không là exactly-once; Q13 nhiều session. Q14 CDC conditions; Q15 chi phí batch cần đo; Q16 retention/xóa; Q17 MERGE có điều kiện; Q18 log retention/offset/replay không tự dedup. Q19 canary hợp đề, blue/green cũng có thể dùng weighted routing tùy triển khai; Q20 routing rollback không tự rollback data; Q21 expand/contract cần coexistence/backfill, Q22 feature flag đúng thuật ngữ nhưng không thay authorization. |

Các đề sửa đầy đủ nằm ở các report theo chủ đề và [15 đề xuất bổ sung](bank-completion-question-proposals.md). Data Q6 đã có trong [quyết định câu hỏi lô data](question-review-decisions.md), không tăng đếm lần hai. Receipt tổng ghi mỗi original ID một đề xuất chưa áp dụng; tổng 51 ID, trong đó 10 đề nghị đổi stem.

## Hai cặp gần trùng ý và đề thay cụ thể

| Giữ | Đề thay | Vì sao gần trùng | Năng lực mới |
|---|---|---|---|
| foundations Q4: chọn p99 khi mean che đuôi | reliability Q14: vì sao xem p99 thay mean | Cùng kết luận và cùng lý do, không thêm bước suy luận đáng kể | Tính p99 nearest-rank từ 990 mẫu 1ms/10 mẫu 1.000ms; phát hiện không được lấy trung bình p99 nhóm |
| scaling Q3: local session sau LB gây logout | architecture Q2: đưa local session sang store chung | Cùng tình huống và cùng chuỗi chẩn đoán→shared store, chỉ hỏi hai phía của một bài | Conditional cleanup theo session/generation để callback disconnect cũ không xóa presence mới |

Thay vì xóa câu và làm thiếu bank, đề thay giữ số lượng/difficulty/domain, vẫn cần duyệt stem và old→new. Bảng chính xác old→new ở receipt `practice/runtime-evidence/bank-completion-question-proposals.json` và mục mới trong question-review-decisions.md.

Không coi mọi lần lặp concept là câu trùng: data Q2 chọn transaction và Q21 nhận diện atomicity hỏi hai quyết định khác nhau; foundations Q1 tính chi phí handshake khác Q10 nhận diện thành phần; routing gateway khác stale-session cleanup. Tuy nhiên chưa có kiểm trùng ý độc lập sau sửa, nên vẫn giữ `fully_duplicate_free=false`, không tuyên bố hai cặp trên là toàn bộ mọi cặp có thể có.

## Nguồn và bằng chứng

- [TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html) và [HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.html): giới hạn mô hình TCP/full handshake.
- [JWT](https://www.rfc-editor.org/rfc/rfc7519.html): phân biệt token ký/MAC và mã hóa.
- [Redis eviction](https://redis.io/docs/latest/develop/reference/eviction/): policy được cấu hình, LRU xấp xỉ.
- Các lab boundary/Little, stale refill, index/visibility đề xuất, timeout, OTel, feed/chat đã được ghi ở các report chủ đề; không biến đọc tài liệu PostgreSQL thành chạy PostgreSQL runtime.

Receipt `practice/runtime-evidence/question-bank-first-pass-review.json` lưu đủ 106 row/ID/hash nguồn, topic report và các ID có đề xuất. `practice/runtime-evidence/bank-card-review-coverage.json` đối chiếu đủ 211 thẻ, 106 câu, 30 bài và giữ nguyên nội dung thẻ/câu hỏi so với mốc kiểm kê. Chưa áp dụng sửa kiến thức, blueprint/path/mốc bậc và bốn front trùng vẫn còn.
