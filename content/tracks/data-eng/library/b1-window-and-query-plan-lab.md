---
title: 'Bậc 1 — Window có tie-break và đọc query plan có giới hạn'
summary: Tái hiện khác biệt ROWS/RANGE rồi kiểm query plan mà không biến quy tắc tối ưu thành khẳng định tuyệt đối.
category: Thực hành nền tảng
level: beginner
minutes: 15
order: 104
tags: [b1, sql, window, query-plan]
---
# Window có tie-break và đọc query plan có giới hạn

## Điều kiện vào

Bạn đã đối soát tổng doanh thu 17000 trong [bài grain và NULL](/library/data-eng/b1-sql-grain-and-null).
Tiếp theo cần xem diễn biến từng đơn mà không gộp mất chi tiết. `GROUP BY`
khách hàng trả một dòng mỗi khách; window giữ dòng đơn và thêm một giá trị tính
trên nhóm liên quan. Đầu ra vẫn phải có grain rõ ràng.

## Hai đơn cùng thời điểm

O001 và O002 của C001 cùng timestamp nhưng amount lần lượt là 10000 và 5000.
Trong SQLite, aggregate window có ORDER BY dùng frame mặc định bao gồm các dòng
đồng hạng. Vì vậy truy vấn sau cho cả hai dòng tổng lũy kế **15000**:

```sql
-- lab: range-peers
SELECT order_id, SUM(amount_cents) OVER (
  PARTITION BY customer_id ORDER BY event_time
) AS running_cents
FROM orders WHERE status = 'paid'
ORDER BY customer_id, event_time, order_id;
```

`ORDER BY` ngoài cùng chỉ sắp xếp đầu ra; nó không bổ sung tie-break cho window.
Nếu yêu cầu là một thứ tự tất định theo thời điểm rồi ID, ghi rõ cả thứ tự lẫn
frame ở trong window:

```sql
-- lab: rows-tiebreak
SELECT order_id, SUM(amount_cents) OVER (
  PARTITION BY customer_id ORDER BY event_time, order_id
  ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
) AS running_cents
FROM orders WHERE status = 'paid'
ORDER BY customer_id, event_time, order_id;
```

Kết quả `(O001, 10000)`, `(O002, 15000)`, `(O003, 2000)`. ID tạo một thứ tự kỹ
thuật ổn định khi trùng giờ, không chứng minh O001 thực sự xảy ra trước O002.
Nếu nghiệp vụ cần thứ tự nguồn thật, phải có sequence do nguồn cung cấp. `ROWS`
không tự làm thứ tự có tính tất định khi các biểu thức ORDER BY vẫn đồng hạng.

## ROW_NUMBER và LAG giải quyết việc gì?

`ROW_NUMBER()` đánh số từng dòng trong partition. Để chọn một dòng mới nhất,
cần order theo thời gian giảm dần và một tie-break đã được thống nhất. `RANK`
giữ đồng hạng và bỏ số sau nhóm đồng hạng; `DENSE_RANK` không bỏ số. Hai hàm đó
không thay thế ROW_NUMBER nếu yêu cầu chính xác một dòng.

`LAG(amount_cents)` lấy giá trị ở dòng trước theo thứ tự window. Dòng đầu không
có dòng trước nên mặc định trả NULL. Chuyển NULL thành 0 chỉ đúng khi bạn muốn
so với baseline bằng zero. Khi so biến động số dư, không được tự coi số dư trước
lần quan sát đầu là zero. Trước khi viết phép trừ, mô tả ý nghĩa của dòng đầu.

## Đọc plan trước khi kết luận nhanh hơn

Trong lab, `EXPLAIN QUERY PLAN` cho biết SQLite dự kiến tìm dữ liệu như thế nào;
đó không phải đo thời gian thực thi từng operator. Một index có thể giúp tìm
một order_id cụ thể. Nhưng bảng chỉ có vài dòng nên thời gian đo chủ yếu bị nhiễu
bởi chi phí cố định; bài không đặt yêu cầu “index phải nhanh hơn X lần”.

Khi đọc [bài tối ưu truy vấn](/library/data-eng/query-optimization), tránh diễn giải
“index chỉ hữu ích khi loại phần lớn dòng” như một quy luật chung. Covering index
còn có thể cung cấp các cột cần đọc mà không quay về bảng; index cũng có thể hỗ
trợ thứ tự. `COUNT(*)` có thể được engine tối ưu hoặc quét cấu trúc hẹp hơn, không
nhất thiết đọc payload mọi dòng trong bảng. Hành vi phụ thuộc engine, thống kê,
schema và truy vấn. Đọc plan trên dữ liệu đại diện rồi xác minh kết quả không đổi.

## Bài tập có đầu ra kiểm được

Chạy `python content/tracks/data-eng/practice/test_b1.py`. Hai query window trong
bài được trích trực tiếp từ Markdown để thực thi trên SQLite thật, tránh trường
hợp test chạy một bản SQL khác với bản người học đọc. Sửa fixture bằng cách đổi
thứ tự các dòng JSON: kết quả window có tie-break vẫn phải giữ nguyên.

Tự viết một query lấy đơn mới nhất mỗi khách. Với C001 phải trả O002 theo quy tắc
tie-break đã chọn. Ghi rõ vì sao quy tắc đó hợp lệ cho bài thực hành nhưng có thể
không đủ cho một hệ thống thanh toán cần sequence nghiệp vụ.

Không dùng bài SQLite này để kết luận plan Spark, partition pruning Parquet hay
shuffle đã được kiểm chứng: đó là các bài chạy engine tương ứng ở bậc sau.

Nguồn: [SQLite window functions](https://www.sqlite.org/windowfunctions.html),
[SQLite covering indexes](https://www.sqlite.org/queryplanner.html#covering_indexes).
