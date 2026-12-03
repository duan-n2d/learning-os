---
title: 'Bậc 2 — Từ năm đơn tới fact dòng hàng và lịch sử khách hàng'
summary: Tái dùng dữ liệu B1 để kiểm grain, phí đơn, surrogate key và khoảng hiệu lực SCD2 trên SQLite thật.
category: Thực hành mô hình hóa
level: intermediate
minutes: 18
order: 201
concepts: [data/star-schema, data/scd-type-2]
tags: [b2, modeling, grain, scd2]
---
# Từ năm đơn tới fact dòng hàng và lịch sử khách hàng

## Nối tiếp đầu ra B1

Bậc 1 nạp năm order hợp lệ, tổng paid 17000 đơn vị nhỏ nhất. Giữ nguyên chúng.
Fixture `b2-model.json` bổ sung chi tiết dòng hàng và lịch sử vùng khách hàng;
không thay một dataset khác rồi gọi là dự án tiếp nối. Cần hiểu SQL group/join,
NULL, khóa chính và transaction trước khi làm bài này.

O001 có hai dòng, 6000 và 4000; mỗi order còn lại có một dòng. Vì vậy có **6 dòng
hàng** với tổng mọi status **21500**, trong đó paid vẫn là **17000**. Mô hình phải
nêu rõ tại sao năm order thành sáu dòng fact mà không đổi doanh thu.

```sql
-- lab: b2-line-total
SELECT COUNT(*), SUM(amount_cents) FROM fct_order_lines;
```

Đáp án `(6, 21500)`. Khóa ghép `(order_id, line_id)` định danh dòng hàng;
`order_id` một mình không còn duy nhất. `product_id` cho phép liên kết ngữ cảnh
sản phẩm; không tự gộp hai dòng chỉ vì cùng sản phẩm hoặc cùng amount.

## Tách measure khác grain

Phí giao hàng thuộc đơn: O001 = 500, O002 = 300, O003 = 200; hai đơn không paid
có phí 0 trong fixture. Tách `fct_order_fees` một dòng mỗi order. Không chép phí
500 vào cả hai dòng O001 rồi cộng như measure dòng hàng.

```sql
-- lab: b2-shipping-correct
SELECT SUM(shipping_cents) FROM fct_order_fees WHERE status = 'paid';
```

Đáp án **1000**. Sau đây là lỗi có chủ đích:

```sql
-- lab: b2-shipping-wrong
SELECT SUM(f.shipping_cents)
FROM fct_order_fees f JOIN fct_order_lines l ON l.order_id = f.order_id
WHERE f.status = 'paid';
```

Đáp án sai **1500**: phí O001 được nhân hai. Nếu nghiệp vụ muốn phân bổ xuống
dòng, cần công thức và xử lý làm tròn sao cho tổng phí phân bổ bằng phí đơn.
Không dùng SUM DISTINCT shipping_cents: hai đơn có thể cùng phí nhưng đều cần tính.

## Business key và surrogate key phiên bản

C001 có hai bản dimension, không phải hai khách: customer_key 101 là Hà Nội tới
trước `2026-01-01T08:00:00Z`, customer_key 102 là TP.HCM từ đúng thời điểm đó.
Business key C001 giữ quan hệ với nguồn; surrogate key phân biệt phiên bản.
C002 có key 201 ở Hà Nội và C003 có key 301 ở Đà Nẵng.

Mọi thời gian trong fixture đều UTC, chính xác tới giây. Khoảng hiệu lực nửa mở
`valid_from <= event_time < valid_to` làm thời điểm biên chỉ thuộc một phiên bản.
Với `valid_to = NULL`, quy định đây là khoảng không có cận trên và kiểm bằng OR
tường minh, không so trực tiếp `< NULL`.

O001/O002 cùng thời điểm đúng biên nên đều nhận key 102. Một event ở
`07:59:59Z` nhận key 101. Đây là hai assertion riêng trong test, không suy ra chỉ
từ cờ current. Không dùng `BETWEEN` với cả hai đầu đóng cho các khoảng liền kề.

## Join fact lịch sử theo đúng ý định

Khi nạp fact, tra dimension bằng business key cùng event time, khẳng định đúng
một bản khớp, rồi lưu customer_key. Lúc báo cáo, join theo key phiên bản:

```sql
-- lab: b2-paid-region
SELECT d.region, SUM(f.amount_cents)
FROM fct_order_lines f
JOIN dim_customer_history d ON d.customer_key = f.customer_key
WHERE f.status = 'paid'
GROUP BY d.region ORDER BY d.region;
```

Đáp án: Hà Nội **2000**, TP.HCM **15000**. Không thêm `is_current = true` để
“tối ưu” query lịch sử: nó có thể loại fact đã trỏ bản cũ. Nếu cần diễn giải mọi
đơn cũ theo vùng hiện tại, đó là metric khác, dùng business key tra current
dimension và đặt tên đủ rõ. SCD2 không tự quyết định metric nên dùng lịch sử hay
thuộc tính hiện tại.

## Kiểm lịch sử trước khi publish

Lab yêu cầu mỗi khách có đúng một khoảng mở, không chồng lấn/hở giữa các phiên
bản và customer_key duy nhất. Đây là contract đơn giản hóa; một hệ thống có giai
đoạn entity không hoạt động có thể cho phép gap nhưng phải định nghĩa rõ hành vi
fact trong gap. Test chủ động đổi cận trên thành sớm hơn hoặc trễ hơn một giây:
cả hai phải bị phát hiện. Fact không tìm được dimension phải dừng mart theo
chính sách lab, không âm thầm bị INNER JOIN làm biến mất.

Việc đóng/chèn SCD2 phải atomic ở engine được dùng. Một MERGE với source row đã
MATCHED không tự đồng thời chạy nhánh NOT MATCHED để chèn bản mới; Delta có staged
pattern cụ thể. Trong lab SQLite, thay mart trong transaction được kiểm bằng
lỗi sau dòng fact đầu tiên: mart cũ vẫn phải nguyên vẹn.

## Chạy và tự nghiệm thu

Chạy `python content/tracks/data-eng/practice/b2_model.py` rồi `test_b2_model.py`.
Phải có 5 order, 6 fact line, 4 phiên bản dimension, paid 17000 và phí paid 1000.
Build hai lần không thêm dòng; sai tổng dòng hàng lệch một đơn vị phải bị từ chối.
SQL trong bài được trích trực tiếp để chạy test, gồm cả query cố ý sai.

Bài này chưa chứng minh merge/concurrency của Delta hay warehouse. Chưa cần áp
dụng Data Vault hoặc Anchor Modeling cho năm đơn; chọn chúng khi yêu cầu tích
hợp và lịch sử thực sự biện minh cho cấu trúc thêm.

Nguồn: [Kimball — grain](https://www.kimballgroup.com/2008/11/fact-tables/),
[Delta — SCD2 staged merge](https://docs.delta.io/delta-update/).
