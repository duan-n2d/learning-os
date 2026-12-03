---
title: 'Bậc 1 — Nạp file, HTTP và commit an toàn'
summary: Theo dấu một batch từ bytes tới dữ liệu đã commit, rồi kiểm tra retry, rollback và giới hạn HTTP.
category: Thực hành nền tảng
level: beginner
minutes: 15
order: 102
tags: [b1, ingestion, http, transaction]
---
# Nạp file, HTTP và commit an toàn

## Từ bytes tới bảng có ý nghĩa

Học xong [contract đơn hàng](/library/data-eng/b1-workspace-and-contracts), bạn đã
biết một dòng hợp lệ trông như thế nào. Bây giờ tách bốn ranh giới: đọc bytes,
phân tích JSON, kiểm định nghiệp vụ và ghi bền vững. HTTP 200 chỉ chứng minh server
trả response thành công theo giao thức; nội dung vẫn có thể là HTML hoặc JSON sai
schema. JSON hợp lệ cũng có thể chứa ngày không tồn tại hay status chưa được duyệt.

Fixture được lưu dưới dạng JSON array. Với nguồn rất lớn, không dùng `json.load`
cho toàn bộ file nếu bộ nhớ không đủ; chọn JSONL hoặc parser streaming và một
ranh giới batch có thể kiểm tra lại. Lab nhỏ dùng array để bạn tập trung vào hành
vi commit, không giả vờ rằng cách đọc này giải quyết được file nhiều GB.

## Vì sao nạp lại dễ tạo trùng?

Giả sử client gửi O001 và đích đã commit, nhưng response bị mất. Client không biết
đích đã ghi nên gửi lại. Nếu đích chỉ append, cùng một đơn xuất hiện hai lần.
Trong lab, `order_id` là khóa chính; cùng khóa và cùng nội dung chuẩn hóa được
tính là duplicate. Cùng khóa nhưng nội dung khác được báo `conflicting_id`, giữ
bản cũ để người vận hành quyết định. Đây là contract “snapshot bất biến” của bậc 1,
chưa phải CDC update hay lịch sử SCD.

Không dùng hash toàn dòng làm khóa thay thế cho định danh nghiệp vụ: một trường
thay đổi sẽ sinh hash mới và có thể biến update thành một đơn mới. Hash hữu ích
để so nội dung của cùng định danh, với cách canonicalize đã xác định.

## Transaction và tiến độ phải đi cùng nhau

Batch trong lab dùng SQLite thật. Dữ liệu và checkpoint được ghi trong cùng một
transaction. Nếu có lỗi thực thi ở giữa, rollback hủy phần ghi dở; chỉ trả báo cáo
thành công sau commit. Các dòng sai contract được cách ly theo chính sách đã
nêu, không bị nhầm với lỗi hạ tầng cần retry cả batch.

```text
đọc → parse → kiểm định → BEGIN → ghi đơn → ghi checkpoint → COMMIT → báo thành công
                                      lỗi ở đây ↘ ROLLBACK
```

Checkpoint nói rằng một phạm vi nguồn đã được xử lý theo chính sách, kể cả các
dòng được cách ly có mã lỗi. Nếu tiến độ nằm ở storage khác với dữ liệu, một
transaction SQLite không bao phủ cả hai hệ thống. Khi đó cần thiết kế replay,
idempotency hoặc giao thức phù hợp; không gọi đó là exactly-once chỉ vì có `BEGIN`.

Lab chọn điều khiển transaction SQL tường minh qua `isolation_level=None` để
chạy trên Python 3.11+. Đây là lựa chọn chủ đích của bài, không trộn với chế độ
`autocommit=False` của Python mới. `BEGIN`, `COMMIT` và `ROLLBACK` được kiểm bằng
test lỗi giữa batch, thay vì dựa vào phỏng đoán về context manager.

## HTTP nhỏ nhưng phải có giới hạn

Bài kiểm tra mở server thật trên loopback với cổng do hệ điều hành cấp. Server
trả trang đầu gồm 2 dòng và cursor, trang sau gồm 1 dòng. Client phải dừng khi
`next_cursor` là null, phát hiện cursor lặp và từ chối response sai shape.
Các nhánh lỗi gồm 429 rồi thành công, 400, JSON lỗi, response quá lớn và vòng
cursor. Không gọi dịch vụ ngoài hoặc dùng token thật.

Timeout được đặt cho thao tác mạng. Retry có số lần tối đa; 429 trong bài có
`Retry-After: 0` nên không cần chờ lâu. Mạng thật cần backoff có giới hạn và chỉ
retry tác vụ có ngữ nghĩa an toàn. Với POST gây tác động, không mặc định gửi lại
là an toàn; cần idempotency key và contract của server. Chặn response quá lớn
trước khi parse giúp tránh một response làm cạn bộ nhớ.

## Tự thử một sự cố cụ thể

Chạy `python content/tracks/data-eng/practice/test_b1.py`. Test cố ý gây lỗi sau
hai lệnh insert: bảng phải vẫn có 0 đơn và không có checkpoint mới. Sau đó chạy
lại thành công: 5 đơn. Chạy lại cùng batch: vẫn 5 đơn. Thử riêng một O001 có
amount khác: không được âm thầm sửa doanh thu đã công bố.

Các con số này chỉ chứng minh hành vi của chương trình mẫu trên fixture công
khai, không chứng minh mọi connector production đều có semantics tương tự.

## Khi nào dùng giải pháp khác?

SQLite và một tiến trình phù hợp cho lab hoặc job nhỏ cục bộ. Khi nhiều writer,
khối lượng lớn hoặc yêu cầu khôi phục phức tạp xuất hiện, đo tải và chọn engine,
queue hoặc orchestrator phù hợp. Dù chọn công cụ nào, vẫn phải trả lời được:
“đã commit gì, có thể đọc lại nguồn không, và retry làm thay đổi kết quả thế nào?”.

Nguồn: [Python sqlite3 — transaction control](https://docs.python.org/3/library/sqlite3.html),
[HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110).
