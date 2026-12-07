# Review retry, observability và CI/CD

Ngày 2026-12-04. Đọc đủ `timeouts-retries` (7 step/4 check), `observability`
(7/3), `cicd-deployments` (8/3): **22 step, 10 check**. Đối chiếu reliability
Q7–Q14, architecture Q19–Q22 và thẻ liên quan. Chưa sửa bài/thẻ/câu hỏi hoặc ID;
blueprint và quyết định thẻ trùng vẫn chờ duyệt.

## Timeout/retry: từng bước

| Step | Review và phần cần làm rõ |
|---|---|
| 1. Chờ vô hạn | Giữ rủi ro cạn tài nguyên; client async vẫn có connection/memory/in-flight cần giới hạn, không chỉ thread bị giữ |
| 2. Chọn timeout | Thêm end-to-end deadline, thời gian còn lại và số attempt. Connect/read timeout của một SDK không mặc nhiên bao phủ DNS/TLS/toàn operation hoặc hủy công việc ở server |
| 3. Retry tạm thời | Giữ idempotency, thêm budget/deadline, Retry-After và contract từng lỗi. Timeout không chứng minh tác dụng chưa xảy ra; không retry vô hạn vì thấy 503/429 |
| 4. Storm | Giữ phép nhân theo số lớp có retry độc lập. Phải nêu attempts gồm lần đầu hay chỉ retries và phân biệt số service với số cạnh/lớp gọi có retry |
| 5. Backoff/jitter | Giữ hướng giảm đồng bộ retry. Có nhiều kiểu jitter; không hứa luôn giảm tải bao nhiêu trong mọi workload. Retry budget 10% là ví dụ policy cần định nghĩa mẫu số/cửa sổ |
| 6. Breaker | Closed/open/half-open đúng hướng. Open có thể trả lỗi nhanh, không bắt buộc có cache/fallback. Cần quyết định lỗi nào tính, ngưỡng/min sample và giới hạn probe |
| 7. Gộp | Không coi thiếu một trong timeout/retry/breaker luôn gây sự cố hoặc mọi call đều cần cùng policy. Fallback còn phải giữ correctness/quyền/độ tươi, không chỉ trả thứ gì đó để UI tiếp tục |

[AWS timeout/retry guidance](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)
phân biệt timeout với tác dụng đã xảy ra và thảo luận khuếch đại retry theo tầng.
Đây là nguồn cho điều kiện thiết kế, không phải benchmark của fixture hoặc bằng
chứng mọi service cần chính sách giống Amazon.

### HTTP và SQL thật

`practice/check_timeout_retry_effects.py` dùng HTTP loopback và SQLite riêng:

1. Server nhận request rồi đợi Event. Client thực sự gặp timeout khi chờ response.
   Sau khi client đã thôi chờ, cho server chạy tiếp: SQL commit effect=1.
   **Timeout phía client không hủy server work trong fixture này.** Chưa triển
   khai deadline/cancellation propagation hoặc kiểm mọi client library.
2. Ba wrapper retry lồng nhau, mỗi wrapper tối đa 3 attempts gồm lần đầu, cùng
   gọi operation lỗi 503. Số request `/layer/3`=1, `/layer/2`=3, `/layer/1`=9,
   `/leaf`=27. Kết quả dựa trên **ba ranh giới retry**, không tự suy từ tên ba service.
3. Breaker reviewer có ngưỡng hai lỗi và đồng hồ logic: failed, failed, blocked,
   success. Lần open không gọi backend; sau thời gian logic có half-open probe
   rồi closed. Có ba backend call cho bốn lần thử wrapper. Không có fallback
   cache và chưa kiểm breaker library production, concurrency probe hoặc jitter.

Lượt đầu có exception khi ghi response vào socket client đã ngắt trên Windows;
effect/timeout đã được quan sát đúng. Đã xử lý rõ lỗi disconnect ở riêng route
đang kiểm và chạy lại đạt; artifact đầu giữ ở timeout-retry-effect-check-initial.json.
Không bỏ qua lỗi mạng của các route khác để làm test đạt. Server/thread/SQLite
đều đã đóng, không ghi D1.

## Observability: từng bước

| Step | Review và phần cần làm rõ |
|---|---|
| 1. Câu hỏi mới | Giữ mục tiêu khả năng suy luận từ tín hiệu; không biến có ba loại dữ liệu thành chứng nhận hệ đã observable |
| 2. Logs | Không khuyến khích ghi mọi tham số/chi tiết đầy đủ. Cần redaction, quyền/retention, sampling và cardinality; request_id/trace_id phải được liên kết có chủ ý |
| 3. Metrics | Giữ RED/histogram, thêm unit, denominator, cửa sổ và label cardinality. Metrics không luôn rẻ; exemplar có thể nối tới request/trace. Không lấy trung bình các p99 để ra p99 tổng |
| 4. Trace | Context phải inject/extract, tạo span và export thực sự. Sampling/instrumentation thiếu có thể mất đoạn; parent duration không phải tổng mọi child khi chạy song song |
| 5. Dùng cùng nhau | Giữ quy trình điều tra điển hình, nhưng trace chậm chưa tự chứng minh root cause; dữ liệu có thể bị sampling hoặc clock skew |
| 6. SLO/budget | Cần định nghĩa SLI theo thời gian hay request. Request-success SLO không tự quy thành 43,2 phút downtime; đơn vị budget phải khớp denominator |
| 7. Alert/policy | Giữ symptom và burn rate, thêm cửa sổ/volume và mức action. Hết budget là policy cần thống nhất, không phải luật bắt mọi hotfix bảo mật ngừng deploy. Capacity alert vẫn có vai trò dự báo |

[Google SRE SLOs](https://sre.google/workbook/implementing-slos/) đặt SLI/SLO
theo chất lượng mà người dùng cần; [alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)
thảo luận burn rate và cửa sổ cảnh báo. Cần giữ loại sự kiện, mẫu số và cách lấy
mẫu nhất quán trước khi quyết định còn bao nhiêu budget.

### OTel thật và số học được tách riêng

`practice/check_trace_observability.py` dùng **OpenTelemetry SDK 1.45.2** có sẵn
trong runtime ngoài repo. SDK inject/extract [W3C Trace Context](https://www.w3.org/TR/trace-context/)
qua hai HTTP request thật, exporter in-memory ghi năm span:

- Request hợp lệ nối `client.operation → server/valid → sqlite/valid` đúng trace
  và parent span ID. Child thực hiện SELECT 1 trong SQLite riêng.
- Traceparent có trace ID toàn zero bị bỏ, server/invalid bắt đầu trace mới.
- Dùng [Python propagation API](https://opentelemetry.io/docs/languages/python/propagation/),
  không tự viết parser rồi coi đó là SDK thật. Chưa kiểm collector, export qua
  mạng ngoài, mọi case W3C hoặc độ đầy đủ khi sampling.
- Server/provider đã dừng; không có dữ liệu cá nhân hoặc token production được xuất.

Phần số học dùng **mẫu tổng hợp**, không phải latency/SLI production:

| Mẫu | Kết quả |
|---|---|
| 10.000 request 1 ms, 100 request 1.000 ms; quy ước nearest-rank | p99 từng nhóm 1 và 1.000; trung bình hai p99=500,5 nhưng p99 gộp=1 ms |
| SLO thời gian 99,9%, 30 ngày | Budget=43,2 phút; giả sử một phút không đạt thì vẫn trong mục tiêu này |
| Cùng cửa sổ có 100.000 request, 5.000 lỗi dồn vào một phút | Request SLI=95%, budget lỗi ở SLO 99,9% chỉ 100 request: không đạt |

Ví dụ cho thấy không tự đổi request budget thành downtime và không lấy trung
bình percentile để aggregate. Chưa kiểm một TSDB/histogram exporter hoặc số đo tải.

## CI/CD: từng bước

| Step | Review và phần cần làm rõ |
|---|---|
| 1. CI/CD | Phân biệt continuous delivery với continuous deployment; pipeline tự động không mặc nhiên bỏ bước quyết định release |
| 2. Artifact | Giữ mục tiêu build-once/promote, thêm content digest và provenance. Tag theo commit có thể bị ghi lại; cùng source không tự chứng minh bytes build giống nhau |
| 3. Rolling | Số instance khỏe/phục vụ không được bảo đảm chỉ bằng tên chiến lược. Cần readiness, surge/unavailable, capacity, graceful shutdown và tương thích của hai version |
| 4. Blue/green | Chuyển traffic có thể nhanh nhưng connection/DNS/worker còn tồn tại. Giữ môi trường cũ không tự hoàn tác DB/external side effect; không hứa đúng 2x mọi tài nguyên |
| 5. Canary | Giữ tăng dần/phân tích, nhưng 1% traffic không giới hạn mọi ảnh hưởng dữ liệu vào 1% người. Cần cohort, volume, metric guardrail và thời gian quan sát |
| 6. Flag | Giữ deploy/release riêng, thêm default/failure behavior, cleanup và khả năng test hai nhánh. Tắt flag không tự đảo tác dụng đã ghi hoặc thay authorization |
| 7. Migration | Giữ expand/contract nhưng thêm old-writer semantics, backfill race, dữ liệu/snapshot và thời điểm hết rollback window. Dual-write chỉ ở code mới chưa bảo vệ mọi ghi của code cũ |
| 8. Chọn | Bỏ “canary an toàn nhất” cho mọi thay đổi. Chọn dựa vào rủi ro/schema/capacity, có đường dừng và phục hồi khả thi; không mặc định mọi metric đều phù hợp rollback tự động |

[Kubernetes rolling deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
có các điều khiển surge/unavailable và hành vi rollout cụ thể. Lô này không chạy
Kubernetes. [SRE canarying](https://sre.google/workbook/canarying-releases/) thảo
luận đánh giá bản mới; không thay điều kiện data/schema compatibility.

### Migration SQL đã chạy

`practice/check_schema_rollback.py` dùng SQLite in-memory, hai cột cùng nghĩa
full_name/display_name và hàm đại diện hai phiên bản ứng dụng:

1. Expand thêm display_name, backfill từ full_name: cả reader cũ/mới hợp lệ.
2. Writer cũ đổi full_name sau backfill: reader cũ thấy giá trị mới, reader mới
   vẫn thấy before. Schema-compatible chưa đồng nghĩa semantics đúng khi coexist.
3. Trong riêng ví dụ alias cùng nghĩa, trigger đồng bộ UPDATE full_name giúp hai
   reader thấy giống nhau. Không coi trigger đó là recipe cho mọi migration.
4. Contract xóa full_name: reader mới vẫn chạy, reader cũ lỗi no such column.
   Giữ binary cũ không đủ rollback sau khi đã bỏ dữ liệu/schema nó cần.

Không kiểm rollback cloud/LB hoặc restore production. Cần thiết kế phục hồi và
diễn tập riêng trước khi gọi blue/green gần như tức thì cho một workload thật.

## Đề xuất code riêng — chưa áp dụng

Đọc [workflow hiện tại](../../../.github/workflows/deploy.yml): job check chạy
`npm run build`; job deploy cũng chạy `npm ci && npm run build`. Chưa có bước
upload/download artifact giữa hai job. Đó là kiểm source/build hai lần, **chưa
phải bằng chứng promote cùng artifact** theo bài học. Chưa đo hai output có khác
bytes hay không, nên không kết luận release trước bị sai binary.

Đề xuất khi được làm code: build/check một artifact, lưu digest và thông tin
commit/dependency; job deploy tải đúng artifact, kiểm digest rồi triển khai.
Với Worker còn phải xác định rõ artifact của worker/server, static assets và
config binding; không chỉ upload dist rồi coi mọi phần được kiểm đã promote.
Không sửa workflow, không trigger CI/seed/deploy trong đợt review này.

## Check và câu hỏi

- Bốn check timeout/retry giữ jitter/400/breaker hướng chính, nhưng check nhân
  retry phải nói rõ ba lớp và tổng attempts gồm lần đầu; open không bắt buộc fallback.
- Ba check observability giữ tracing/symptom; check đổi SLO thành phút cần thêm
  điều kiện SLI thời gian, không áp cho SLI tỷ lệ request đã mô tả ở đầu bài.
- Ba check CI/CD giữ các chiến lược theo mô hình đơn giản; why rollback cần
  điều kiện dữ liệu, môi trường cũ và chuyển traffic.
- Reliability Q7/Q9/Q10/Q12/Q14 giữ đáp án, bổ sung giới hạn tương ứng khi sửa
  bài. Q8/Q13 cần đề stem rõ hơn; Q11 có đề why về budget/deadline.
- Architecture Q19/Q22 giữ canary/flag; Q20/Q21 có đề why về giới hạn rollback và
  coexistence. [Năm đề xuất cụ thể](operations-question-proposals.md) chưa áp dụng.

Ledger đạt **26/30 learn, 200/233 step** đã review/ghi phát hiện, chưa nghiệm thu.
Tổng **28 đề xuất câu**, bốn stem cần duyệt ID: data Q4/Q20 và reliability Q8/Q13.
Mọi ID nguồn vẫn giữ; bốn nhóm front trùng chưa xử lý. Không seed/deploy lô này.

`npm run validate` và `npm run content:check` đều exit 0; return code thực/hash
log ở `practice/runtime-evidence/operations-review-validation.json`. Hash nguồn,
workflow và ledger đã đối chiếu lại. Các kiểm tra này không chứng minh mọi
phát hiện đã được sửa, hoặc toàn track không còn trùng ý.

## Cập nhật nguồn sau review

Đã cập nhật ba learn `timeouts-retries`, `observability`, `cicd-deployments` theo các
giới hạn nêu ở bảng review. Nguồn hiện phân biệt deadline với timeout từng chặng và
server cancellation; retry chỉ theo contract/budget; breaker fallback là tùy chọn có
điều kiện. Observability phân biệt request SLI với time-based error budget, nêu giới
hạn sampling/cardinality và bảo vệ log. CI/CD phân biệt delivery/deployment, nêu digest
artifact, overlap/capacity, canary shared state, flag side effect và old-writer race khi
expand/contract. Không thay ID hoặc workflow code.

YAML parse và render đã đạt cho ba bài; lô render gồm 18 bài/136 step/544 trạng thái,
0 lỗi trang/tràn ngang. Composite audit đạt 26 bài/200 step/800 trạng thái cùng sáu
path checkpoint; 211 thẻ/106 câu không đổi ID. Validate, content:check, typecheck,
68 Worker tests và production build đạt; không seed/deploy. Không chạy Kubernetes,
cloud rollout hay OTel collector production trong lần này.
