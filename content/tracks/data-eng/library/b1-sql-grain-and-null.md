---
title: 'Bậc 1 — SQL đúng grain: lọc, tổng hợp, join và NULL'
summary: Đối soát doanh thu 17000 đơn vị nhỏ nhất và chủ động tái hiện lỗi fanout cùng bẫy NOT IN.
category: Thực hành nền tảng
level: beginner
minutes: 15
order: 103
tags: [b1, sql, grain, null]
---
# SQL đúng grain: lọc, tổng hợp, join và NULL

## Đọc đề trước khi viết SELECT

Yêu cầu là doanh thu các đơn có `status = 'paid'`, theo ngày UTC. Amount lưu dưới
dạng số nguyên đơn vị nhỏ nhất. Một dòng `orders` là một đơn, không phải một lần
thanh toán, một dòng hàng hay một sự kiện đổi status. Lab không cộng nhiều tiền
tệ và không coi số đơn hoàn tiền là một measure tiền âm tự động.

Sau nạp, O001 = 10000 và O002 = 5000 thuộc C001; O003 = 2000 thuộc C002. O004
pending và O005 refunded không thuộc metric. Bạn phải tính tay tổng là **17000**
trước khi chạy SQL. `SELECT`, `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY` lần lượt
giải quyết cột đầu ra, lọc dòng, nhóm, lọc nhóm và thứ tự trình bày; thứ tự viết
cú pháp không có nghĩa engine bắt buộc thực thi vật lý đúng thứ tự đó.

```sql
-- lab: paid-total
SELECT SUM(amount_cents) AS paid_cents
FROM orders
WHERE status = 'paid';
```

Kết quả một dòng là `17000`. Nếu tập đã lọc rỗng, `COUNT(*)` là 0 còn `SUM` trả
NULL trong SQLite. Chỉ `COALESCE(..., 0)` nếu contract báo cáo xác định “không có
đơn” nghĩa là doanh thu bằng zero. Không dùng zero để che giá trị amount bị thiếu.

## GROUP BY làm đổi grain

```sql
-- lab: customer-total
SELECT customer_id, COUNT(*) AS paid_orders, SUM(amount_cents) AS paid_cents
FROM orders WHERE status = 'paid'
GROUP BY customer_id ORDER BY customer_id;
```

Kết quả là `(C001, 2, 15000)` và `(C002, 1, 2000)`. Grain đầu ra là một khách,
vì vậy không thêm `order_id` vào SELECT mà không định nghĩa nó thuộc đơn nào.
Một số engine chấp nhận cột không được group nhưng kết quả không phải logic
nghiệp vụ bạn có thể dựa vào. Ghi grain của đầu ra bên cạnh grain nguồn.

## Join là nhân số cặp khớp

Bảng `touchpoints` có hai dòng cho C001 và một dòng cho C002. Join với đơn chỉ
bằng `customer_id` tạo hai cặp cho mỗi đơn của C001. Truy vấn sau cố ý sai cho
yêu cầu doanh thu, dù cú pháp hoàn toàn hợp lệ:

```sql
-- lab: fanout-wrong
SELECT SUM(o.amount_cents)
FROM orders o JOIN touchpoints t ON t.customer_id = o.customer_id
WHERE o.status = 'paid';
```

Kết quả **32000**, vì 15000 bị nhân đôi rồi cộng 2000. `DISTINCT amount_cents`
không sửa đúng lỗi này: hai đơn khác nhau có thể trùng amount. Nếu chỉ muốn hỏi
“khách có touchpoint hay không”, dùng semi-join qua `EXISTS`:

```sql
-- lab: fanout-fixed
SELECT SUM(o.amount_cents)
FROM orders o
WHERE o.status = 'paid'
  AND EXISTS (SELECT 1 FROM touchpoints t WHERE t.customer_id = o.customer_id);
```

Kết quả trở lại **17000**. Nếu cần metric từ cả hai bảng con, tổng hợp mỗi bảng
về grain join dự kiến trước; nếu cần gán doanh thu cho nhiều touchpoint, phải
thiết kế quy tắc attribution và kiểm tra tổng trọng số, không tùy tiện chọn một dòng.

## NULL không phải chuỗi rỗng hay zero

Danh sách `blocked_customers` có C002 và NULL do một lỗi nguồn. `NOT IN` với tập
chứa NULL làm điều kiện thành unknown cho các giá trị không khớp, nên không giữ
lại những dòng bạn kỳ vọng:

```sql
-- lab: null-not-in
SELECT COUNT(*) FROM orders
WHERE status = 'paid'
  AND customer_id NOT IN (SELECT customer_id FROM blocked_customers);
```

Kết quả **0**. Với mục tiêu loại khách bị chặn, và customer_id nguồn của lab đã
được bảo đảm không NULL, biểu đạt ý định bằng anti-join:

```sql
-- lab: null-not-exists
SELECT COUNT(*) FROM orders o
WHERE o.status = 'paid'
  AND NOT EXISTS (SELECT 1 FROM blocked_customers b WHERE b.customer_id = o.customer_id);
```

Kết quả **2** đơn của C001. Không áp dụng máy móc cho khóa nullable: trước tiên
quyết định dòng chưa biết khách phải bị giữ, loại hay cách ly. Dùng `IS NULL`
để kiểm tra NULL; `= NULL` không biểu đạt cùng điều kiện.

## Tự chấm và giới hạn

Chạy bộ lab rồi giải thích được cả sáu kết quả, bao gồm hai truy vấn cố ý sai.
Thêm một đơn khác có amount 5000 và xác nhận cách “sửa” bằng SUM DISTINCT làm
mất tiền. Bài học chưa yêu cầu tối ưu distributed join hay broadcast: kết quả
đúng và grain rõ là điều kiện vào của phần hiệu năng.

Nguồn: [SQLite — biểu thức và IN/NOT IN](https://www.sqlite.org/lang_expr.html).
