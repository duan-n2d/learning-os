# Review API, xác thực/phân quyền và rate limiting

Ngày 2026-12-04. Đọc đủ `apis` (7 step/3 check), `authentication-authorization`
(9/3), `rate-limiting` (7/3): **23 step, 9 check**. Đối chiếu communication Q1–Q5,
architecture Q1–Q4, reliability Q4–Q6 và thẻ liên quan. Chưa sửa bài/thẻ/câu hỏi,
chưa đổi ID; blueprint và quyết định thẻ trùng vẫn chờ duyệt.

## API: review từng bước

| Step | Review và phần cần sửa/bổ sung |
|---|---|
| 1. Hợp đồng | Giữ việc chọn theo nhu cầu. Không giới hạn mọi hệ thống chỉ có ba kiểu hoặc coi mỗi kiểu chỉ dùng được cho một nhóm client |
| 2. REST | Giữ tài nguyên/HTTP, thêm cache policy, authentication và method semantics. Idempotent là tác dụng dự kiến, không phải mọi response giống hệt; POST có thể được thiết kế idempotent ở tầng ứng dụng |
| 3. gRPC | Giữ schema/codegen/streaming phổ biến. Không hứa nhanh hơn mọi REST workload; Protobuf là lựa chọn mặc định thường dùng, không phải mọi serialization đều bắt buộc như nhau |
| 4. GraphQL | Giữ khả năng chọn trường, nhưng không hứa đúng mọi request chỉ có một endpoint hay không còn under-fetching. REST có thể hỗ trợ sparse fields; cần cost limit, authorization từng resource/field và xử lý N+1 |
| 5. Idempotency | Cần key theo ý định, scope theo principal/operation, fingerprint tham số, transaction/unique constraint, in-flight và retention. Trả kết quả cũ không có nghĩa được chia kết quả giữa hai người dùng dùng trùng key |
| 6. Pagination | “Trả hàng triệu dòng là không thể” quá tuyệt đối; export/stream có thể hợp lệ. Keyset cần thứ tự ổn định/duy nhất và index phù hợp; không tự tạo snapshot khi dữ liệu thay đổi |
| 7. Tóm tắt | Bỏ “mọi danh sách cần cursor” và “mọi ghi cần idempotent” như yêu cầu đồng nhất. Chọn contract, retry và phân trang theo workload; offset có thể đủ cho tập nhỏ hoặc cần số trang |

[RFC 9110 idempotency](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2)
định nghĩa tác dụng dự kiến của các request giống nhau, không yêu cầu response
giống hệt. [GraphQL HTTP](https://graphql.org/learn/serving-over-http/) và
[gRPC core concepts](https://grpc.io/docs/what-is-grpc/core-concepts/) là đối chiếu
cho cách giao tiếp, không phải benchmark ưu thế hiệu năng. Lô này không chạy
server GraphQL/gRPC thật.

## Xác thực/phân quyền: review từng bước

| Step | Review và phần cần sửa/bổ sung |
|---|---|
| 1. AuthN/AuthZ | Giữ phân biệt danh tính và quyền trên tài nguyên. Role hợp lệ không tự cho phép truy cập tenant/owner khác |
| 2. Session cookie | Giữ session ID ngẫu nhiên và flags. HttpOnly chặn đọc cookie qua JS nhưng không chặn script cùng origin gửi authenticated request; SameSite không thay mọi biện pháp CSRF |
| 3. Store chung | Giữ khả năng tra session từ nhiều instance. Không hứa mỗi request đúng một network call hoặc xóa key luôn thu hồi tức thì nếu còn cache/replica/in-flight |
| 4. IdP/OAuth | Phân biệt OAuth authorization với OIDC authentication. Luồng redirect giúp tránh app giữ mật khẩu trong mô hình đó; cần định nghĩa rõ client, authorization server và resource server |
| 5. Code flow | Sửa “client secret hoặc PKCE”: authentication của confidential client và PKCE giải quyết hai việc khác nhau, có thể cùng cần. “Token không qua browser” chỉ đúng với kiến trúc server-side/BFF đã chọn, không đúng cho mọi SPA code flow |
| 6. OIDC | ID token cần validation đúng; sub gắn issuer là định danh ổn định, email là claim có thể có theo scope/chính sách. Không dùng ID token thay access token tại Resource API |
| 7. API kiểm token | Access token không luôn là JWT; token opaque có thể cần introspection. JWT cần issuer/trusted keys/algorithm/audience/expiry theo profile, không chỉ chữ ký. Scope không thay object/tenant authorization |
| 8. RBAC | Giữ server-side check mỗi request, thêm điều kiện tài nguyên và deny-by-default phù hợp. Không tin role do client tự gửi; role/attribute cache phải có chính sách cập nhật |
| 9. Tóm tắt | Session và OIDC có thể dùng cùng nhau, không phải hai lựa chọn loại trừ. HTTPS cần nhưng chưa đủ để chứng minh toàn bộ flow an toàn |

[OAuth Security BCP RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html)
nêu PKCE cho các loại client, không chỉ public client. [OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html)
phân biệt ID token/validation và định danh issuer+subject.
[RFC 7662 introspection](https://www.rfc-editor.org/rfc/rfc7662.html) mô tả kiểm
trạng thái/token metadata, nên không mặc định mọi token đều tự kiểm chữ ký JWT.
Chưa kiểm OAuth/OIDC/JWT runtime trong đợt này.

Sơ đồ đang có edge `IdP → Resource API` gắn access token nhưng body nói client
gọi API; `App → IdP` lại gộp redirect và code trả về. Khi được sửa kiến thức cần
tách hướng redirect/code, token exchange và client gọi API. Geometry đã đạt
không chứng minh sơ đồ hiện tại đủ chính xác về vai trò protocol.

## Chrome/HTTP/SQLite đã kiểm thật

`practice/check_http_api_contracts.py` dùng Chrome 157.0.8103.80, server HTTP
loopback cổng riêng và SQLite in-memory. Endpoint cấp session **là harness chọn
principal tổng hợp**, không kiểm mật khẩu hoặc giả làm một IdP thật.

| Trường hợp | Quan sát |
|---|---|
| Chưa có session đọc tài nguyên | 401 |
| Alice đọc tài nguyên của mình/của Bob | 200 / 403 |
| Alice tự gửi X-Role=editor để xóa | 403, server không tin header role |
| Xóa session Alice rồi đọc lại | 401; Bob vẫn đọc tài nguyên của Bob 200 |
| HttpOnly cookie | Browser giữ cookie, document.cookie không đọc được sid; fetch cùng origin vẫn dùng session thành công |
| Editor xóa cùng tài nguyên hai lần | 204 rồi 404; trạng thái cuối đều là tài nguyên không còn |
| POST cùng actor/key/amount hai lần | Cùng receipt 201, không thêm payment thứ hai |
| Cùng key nhưng amount khác | 409 |
| Bob dùng key trùng Alice | Receipt riêng, không lộ receipt Alice |
| Hai POST cùng actor/key đồng thời | Cùng receipt, một tác dụng DB trong fixture; tổng ba payment cho ba ý định khác nhau |
| Page đầu [10,20], sau đó INSERT id=15 | Offset page sau [20,30] lặp 20; keyset after=20 cho [30,40] |

Keyset không trả row=15 vừa thêm phía sau cursor trong lịch này, nên không coi
kết quả đó là snapshot đầy đủ/nhất quán của bảng đang đổi. Chưa benchmark OFFSET
trên hàng chục triệu dòng hoặc thử sort key bị UPDATE.

Cookie của fixture có HttpOnly/SameSite=Strict nhưng **không thử Secure/TLS hoặc
CSRF xuyên site**. Kết quả chỉ chứng minh các check/hành vi đã quan sát; không
chứng nhận một hệ auth production. Không kiểm provider thanh toán, mất điện,
crash recovery hoặc hết hạn idempotency receipt. Browser/server/SQLite đã đóng;
không ghi D1 hoặc gọi dịch vụ ngoài máy.

## Rate limit: review từng bước

| Step | Review và phần cần sửa/bổ sung |
|---|---|
| 1. Bảo vệ tài nguyên | Giữ nguyên tắc giới hạn theo tài nguyên/khách; không chỉ ở edge nếu bottleneck nằm sâu hoặc có traffic nội bộ |
| 2. Khóa/429 | Khóa phải gắn principal tin cậy, không tin X-Forwarded-For từ mọi client. 429 phù hợp quota; cân nhắc contract Retry-After. Không đồng nhất lỗi dependency với client vượt quota |
| 3. Fixed window | Giữ burst hai phía ranh giới. Nêu policy đếm attempt hay request được chấp nhận, TTL và thời gian dùng để chia cửa sổ |
| 4. Sliding | Bản log và bản counter xấp xỉ có sai số khác nhau; không hứa cả hai loại bỏ hoàn toàn mọi burst ranh giới |
| 5. Token bucket | Giữ capacity/refill, thêm chi phí request và đồng hồ tin cậy. Capacity N cho burst tức thời; trong khoảng T vẫn có thể nhận tới N+rT, không phải mọi cửa sổ đều đúng r |
| 6. Redis nguyên tử | INCR nguyên tử cho một lần tăng; fixed counter có thể quyết định từ giá trị trả về, nhưng phối hợp TTL/check/token cần protocol đúng. INCR riêng rồi EXPIRE riêng có khoảng lỗi; Lua không tự rollback mọi lệnh trước một lỗi runtime |
| 7. Fail-open | Bỏ mặc định mọi public API thường nên fail-open. Chọn theo route, chi phí/abuse và mức lỗi chấp nhận, có thể dùng quota local dự phòng. Store chung không tự là global quota mạnh qua failover/đa vùng |

[RFC 6585](https://www.rfc-editor.org/rfc/rfc6585.html#section-4) mô tả 429 và
Retry-After. [Redis INCR](https://redis.io/docs/latest/commands/incr/) nêu khoảng
lỗi khi không thực hiện EXPIRE sau INCR. Không dùng tính nguyên tử của một lệnh
để suy mọi chuỗi read-check-update đều nguyên tử.

## Redis thật và request HTTP đồng thời

`practice/check_redis_rate_limits.py` chạy **Redis 7.0.15** từ gói Ubuntu đã extract
vào cache riêng, không cài service. Instance chỉ mở Unix socket riêng, TCP tắt,
không persistence và không kết nối Redis/database có sẵn.

- INCR rồi dừng trước EXPIRE: key có PTTL=-1, không tự có thời hạn.
- Lua INCR+PEXPIRE: count đầu=1, PTTL dương.
- Hai client cùng GET thấy quota còn 1 rồi SET riêng: mô hình cho qua 2. Lua
  guard trên Redis cho kết quả `[1,0]` với quota 1.
- Thời gian logic 59,9s/60,1s: fixed window quota 2 cho `[1,1,1,1]`, sliding log
  cho `[1,1,0,0]`. Đây là clock truyền vào fixture, không chờ/đo ranh giới thật.
- Token bucket capacity=3, refill=2/s: tại mốc `[0,0,0,0,500,500]` ms cho
  `[1,1,1,0,1,0]`. Chưa kiểm clock skew/failover/đa vùng.
- Server HTTP loopback gọi Lua trên Redis: **20 request đồng thời, 3 trả 200,
  17 trả 429 có Retry-After**. Counter=20 vì policy fixture đếm mọi attempt.

Đây không phải benchmark tải hoặc triển khai limiter production. Redis process,
HTTP server và thư mục fixture đã dừng/dọn; cache binary phục vụ tái chạy vẫn ở
ngoài repository. Không ghi database dự án.

Chuẩn bị có hai lần lỗi được giữ nguyên: chỉ mục APT cũ trả 404 và binary thiếu
libatomic. Đã refresh **chỉ index/cache riêng của user**, bổ sung dependency và
kiểm version trước khi chạy fixture thành công. Log lần lượt là redis-setup.log,
redis-setup-refreshed.log và redis-setup-complete.log; không tính lần chuẩn bị lỗi
là một lần chạy limiter đạt.

## Check, câu hỏi và trạng thái

- Ba check API giữ lựa chọn phù hợp, nhưng why phải có điều kiện atomicity,
  namespace/payload cho idempotency và index/order cho keyset; không lấy gRPC làm
  bảo đảm nhanh nhất khi chưa đo.
- Ba check auth giữ IdP/session/AuthZ; thêm điều kiện identity/token và store.
- Ba check rate limit giữ 429/fixed-boundary/token bucket; giải thích envelope
  thay vì hứa giới hạn của mọi sliding counter hoặc mọi cửa sổ thời gian.
- Communication Q1–Q5: giữ đáp án; Q1/Q2/Q3/Q5 có đề sửa explanation để bỏ các
  suy luận quá rộng. Q4 giữ hướng gRPC theo yêu cầu đề.
- Architecture Q1/Q2 giữ AuthZ/store; Q3/Q4 có đề sửa claim email và điều kiện PKCE.
- Reliability Q4/Q6 giữ đáp án token bucket/429; Q5 cần phân biệt sliding log với
  counter xấp xỉ. [Bảy đề sửa cụ thể](api-auth-rate-question-proposals.md) đều giữ ID.

Tổng **23/30 learn, 178/233 step** đã review/ghi phát hiện, chưa nghiệm thu.
Có **23 đề xuất câu**, vẫn chỉ hai stem Q4/Q20 ở các lô trước cần quyết định ID.
Mọi đề xuất chưa áp dụng; thẻ và bài nguồn giữ nguyên. Không seed/deploy lô này.

`npm run validate` và `npm run content:check` đều exit 0. Return code thực và
hash log ở `practice/runtime-evidence/api-auth-rate-review-validation.json`;
hash nguồn được kiểm lại khi cập nhật ledger. Bốn nhóm front trùng chưa xử lý,
và validate đạt không thay thế kiểm tính đúng/trùng ý của nội dung.

## Cập nhật nguồn sau review

Đã áp dụng các hiệu chỉnh kỹ thuật cho cả ba learn mà không đổi lesson/card/question
ID. Phần API nêu điều kiện thực tế của HTTP cache, gRPC, GraphQL và cursor; protocol
idempotency hiện ràng buộc key với actor/route/payload, xử lý cạnh tranh, payload mismatch
và retention. Auth cập nhật cookie/XSS/CSRF, giới hạn thu hồi session, phân biệt OAuth
và OIDC, thể hiện riêng redirect/callback/code exchange/token response/API request trong
sơ đồ, cùng PKCE, opaque token và kiểm tra quyền object/tenant. Rate limit cập nhật trust
boundary cho client key/IP, fixed/sliding approximation, envelope `N + rT`, tính nguyên tử
của chuỗi lệnh và fail-open/closed theo route/risk.

YAML parse đạt. Cả ba bài nằm trong lần render 15 bài mới nhất: 114 step/456 trạng thái,
0 page errors/overflow và next-button hoạt động; composite audit đạt 23 bài/178 step/712
trạng thái. Validate/content:check/typecheck đạt; 68 Worker tests đạt. 211 card IDs, 106
question IDs và lesson IDs không đổi. Không seed/deploy. Các kiểm thử cục bộ không xác nhận
OAuth provider, TLS/CSRF production, GraphQL hay gRPC runtime.
