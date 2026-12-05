# Vận hành khi D1 gần hoặc vượt quota

Giới hạn daily rows read/written là **cấp tài khoản**, không phải dung lượng file. Cả index và trigger có thể làm tăng số hàng ghi. Chia thêm database cùng tài khoản không tạo thêm quota miễn phí. Khi vượt daily read hoặc write cap, D1 có thể từ chối cả truy vấn đọc: chế độ chỉ đọc không bảo đảm app vẫn truy vấn được D1. [Cloudflare pricing/FAQ](https://developers.cloudflare.com/d1/platform/pricing/) và [giới hạn](https://developers.cloudflare.com/d1/platform/limits/).

## Biện pháp đã triển khai trong code

- Push app thông thường chạy migration rồi deploy, **không seed toàn bộ giáo trình**. Seed chỉ chạy qua lệnh riêng hoặc `workflow_dispatch` với `seed_content=true`; người vận hành phải rà nội dung và quota trước. `deploy:full` vẫn là thao tác ghi lớn có chủ đích, không dùng để phát hành app hằng ngày.
- Quota lỗi D1 được nhận diện riêng: HTTP 503, mã `D1_QUOTA_EXCEEDED`, `Retry-After: 60`, thông báo giữ bản nháp; không tự phát lại POST/PUT/DELETE vì thao tác có thể đã ghi một phần trước lỗi. Không báo lưu thành công nếu server chưa xác nhận.
- Circuit trong từng Worker isolate tạm chặn truy vấn API trong 60 giây sau lỗi quota, không ghi trạng thái circuit vào D1. Đây là giảm tải best-effort, không phải bộ đếm quota toàn tài khoản hay ngắt mạch phân tán. Sau cooldown, yêu cầu tiếp theo thử lại bình thường; không đợi cứng tới ngày sau nếu operator đã khôi phục dịch vụ.
- Queue gặp quota chờ tối đa một giờ, gần reset thì chờ tới reset; không ghi thêm trạng thái lỗi vào D1 khi D1 đang từ chối. Job lease còn hạn được tôn trọng. Cron vẫn phục hồi các job bền trong D1 sau khi dịch vụ trở lại. Số lần delivery, retention và retry của Queue vẫn hữu hạn: job chưa xong cần được rà sau outage; không hứa xử lý vô hạn.
- `D1_WRITE_MODE=read-only` chặn API có phương thức ghi và tác vụ nền trước khi truy cập D1. GET vẫn có thể lỗi nếu quota đã hết. `D1_BACKGROUND_PAUSED=true` chỉ tạm dừng nhập URL/semantic nền. Hai biến này do operator cấu hình, không do người dùng gửi qua API. Bỏ biến hoặc đổi `normal`/`false` để mở lại. `/api/storage/status` có xác thực, không truy vấn D1, chỉ báo cấu hình và circuit của isolate hiện tại; không giả làm analytics quota.
- Health/auth và ảnh qua proxy không cần D1. Các trang/assets đã tải có thể còn xem được; app chưa có chế độ offline đầy đủ hoặc hàng đợi lưu ngoại tuyến.

## Runbook

### Cảnh báo số liệu toàn tài khoản

`GET /api/storage/usage` có xác thực, đọc Cloudflare Analytics trực tiếp, không ghi counter vào D1. App hiển thị mức cảnh báo từ 80%, nghiêm trọng từ 95% và vượt cap từ 100%; Settings có số liệu chi tiết. Kết quả được cache 10 phút trong từng isolate và có thể trễ so với usage thật. Số liệu lỗi hoặc chưa cấu hình được ghi là chưa biết; không hiển thị thành 0%. Mẫu cũ cùng ngày được đánh dấu rõ, không tái dùng mẫu ngày UTC trước.

Operator tạo token riêng giới hạn đúng tài khoản, quyền **Account → Analytics → Read**, rồi chạy `npx wrangler secret put CF_D1_ANALYTICS_TOKEN` từ thư mục dự án. Nhập token trực tiếp vào Wrangler; không gửi qua chat hoặc commit `.env`. `CF_ACCOUNT_ID` đã có trong cấu hình. Bản triển khai `cbae78a5-043f-482d-aabf-b0350dc05d5b` đã có endpoint/UI; lần kiểm tra secret gần nhất chưa thấy token, nên chưa nghiệm thu số liệu tự đọc trên server. Người dùng đã nhận cấu hình token riêng. Tính năng này là cảnh báo trong app, chưa gửi email/push hoặc tự nâng gói.

### Giảm ghi trước khi chạm quota

Seed hiện dùng UPSERT có điều kiện: chỉ cập nhật khi trường dữ liệu thực sự đổi, dùng so sánh an toàn với NULL. Concept còn trong manifest được giữ lại thay vì xóa rồi tạo lại, giúp giữ liên kết cá nhân đã duyệt. Các câu hỏi legacy có ID lặp chỉ phát lệnh ghi cuối cùng theo đúng hành vi cũ; có cảnh báo, không đổi ID hay coi nguồn nội dung đã hết trùng. Việc review nguồn vẫn cần hoàn tất riêng.

Replay trên bản giáo trình đã commit đo được **6.941 → 698 → 0 thay đổi SQLite** khi seed lại nguyên trạng. Bước cuối so sánh cả quan hệ seed, chỉ cập nhật quan hệ đổi role/position và xóa quan hệ seed đã rời manifest; giữ quan hệ do người dùng tạo. Payload cuối, ID và SRS được giữ nguyên; dữ liệu sửa thật vẫn cập nhật. Đây là số mutation SQLite, chưa phải chi phí rows_written/index thật của Cloudflare. Không seed production để benchmark.

Tiến độ bài học/checkpoint và phản hồi tuần không cập nhật timestamp nếu giá trị không đổi. Cấu hình semantic đã xử lý thành công không xếp hàng reindex toàn kho khi gửi lại; transition bị gián đoạn vẫn có thể thử lại. Counter embedding có điều kiện nguyên tử để không tiếp tục tăng khi hết ngân sách. Các lần ôn FSRS và đáp án mới vẫn được ghi bình thường, không gộp mất sự kiện học tập.

Có thể tạo SQL để kiểm thử mà không kết nối database: `node scripts/seed.mjs --emit-sql <temporary.sql>`, sau đó `python tests/seed-write-budget.py <temporary.sql>`. CI chạy replay trên SQLite riêng, kiểm dữ liệu thay đổi vẫn cập nhật, ID/SRS giữ nguyên và liên kết cá nhân tới concept còn dùng không bị xóa. Đây không phải lệnh seed production.

1. Khi có mail 80–98%: kiểm dashboard theo **database và khung giờ**, tìm seed/deploy, truy vấn ghi nhiều, index/trigger và job retry; không quy trách nhiệm cho một chức năng khi chưa có metrics. Tạm ngưng seed/re-index toàn bộ, bật pause nền hoặc chỉ đọc nếu cần giữ quota cho thao tác quan trọng. Không xóa index hoặc dữ liệu người học chỉ để giảm quota.
2. Khi chạm cap: giữ bản nháp ở tab hoặc sao chép ra file cá nhân; không bấm lưu liên tục. Theo dõi dashboard/Workers logs; thông báo lỗi quota chỉ log route và method, không log nội dung nguồn/token. Reset daily là 00:00 UTC, tương ứng 07:00 Việt Nam; giờ reset hiển thị là mốc dự kiến, không phải cam kết phục hồi.
3. Sau reset hoặc khôi phục: kiểm một truy vấn nhỏ, xem usage và migration ledger; bỏ pause nếu đã bật. Rà job queued/fetching/indexing/failed và lease trước khi retry chọn lọc. Kiểm tra dữ liệu trước khi phát lại thao tác ghi đã lỗi. Không tự chạy seed, re-embed toàn bộ hoặc phát lại mọi request.
4. Migration/deploy: backup trước, áp dụng migration còn thiếu một lần, kiểm ledger; app deploy không seed. Khi có migration content-review, cấu hình khóa riêng trước khi đưa code đó lên. Không đưa giáo trình đang review vào bản phát hành nền tảng.

Database hiện có bảng ảo FTS5 nên export D1 mặc định có thể báo không hỗ trợ. Cách đã kiểm chứng: liệt kê schema, export từng bảng gốc bằng `wrangler d1 export --remote --table <name> ...`, loại bảng ảo và các shadow table của nó; lưu cả schema FTS. Thử khôi phục SQL ở môi trường riêng, tạo lại virtual table rồi chạy lệnh FTS `rebuild` từ dữ liệu gốc; kiểm tra khóa ngoại và migration trên bản sao. Không coi bản export thiếu FTS là bản khôi phục hoàn chỉnh trước khi kiểm tra bước dựng lại. SQL backup chứa dữ liệu cá nhân và settings, chỉ lưu riêng ngoài Git, không đính kèm issue/log công khai.

## Các bước mở rộng khi lượng dùng tăng

| Giải pháp | Phù hợp | Đánh đổi / trạng thái |
|---|---|---|
| Seed theo diff/hash, UPSERT chỉ khi dữ liệu đổi | Giáo trình lớn, cập nhật nhỏ | Diff dữ liệu và quan hệ đã có; replay nguyên trạng đạt 0 mutation SQLite. Còn cần đo rows_written thật cả FTS/index |
| Đưa nội dung bất biến ra static assets/R2; D1 giữ metadata và tiến độ | Bài học/nguồn dài | R2 không thay SQL, cần đồng bộ revision/quyền truy cập; chưa chuyển dữ liệu |
| Cache dữ liệu đọc ổn định, invalidation sau ghi | Danh sách/bài đọc | Cache hiện có ở client; cache server phải phân biệt nội dung riêng và công khai, không dùng cache công cộng cho dữ liệu cá nhân |
| Bộ giới hạn tập trung ở gateway/Durable Object | Nhiều người dùng, chống flood | Không dùng D1 để ghi counter cho mọi request bị từ chối; có chi phí/giới hạn riêng, chưa tích hợp |
| Workers Paid | Usage đều đặn vượt free sau tối ưu | Người dùng tự quyết chi phí; không tự nâng gói. Theo dõi rows đọc/ghi và ngân sách thực tế |
| Postgres hoặc backend local riêng | Cần nhiều tenant, truy vấn/khối lượng vượt D1 | Dự án hiện gắn D1/SQLite/FTS; không phải đổi connection string là xong, cần thiết kế migration và vận hành |

Không dùng nhiều tài khoản/database như cách né quota. Ưu tiên ngừng ghi dư, đo đạc rồi chọn mức hạ tầng phù hợp. Báo cáo triển khai phải phân biệt code trên main và phiên bản thực sự đang live.
