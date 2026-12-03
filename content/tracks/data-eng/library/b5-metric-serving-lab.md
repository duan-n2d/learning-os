---
title: "B5 lab: một metric, nhiều bề mặt và quyền riêng từng người"
summary: "Phục vụ dữ liệu B3 qua metric service, HTTP và bảng báo cáo; kiểm cache, quyền, SQL và hành vi hỏi lại bằng fixture tất định."
category: "Thực hành dữ liệu"
order: 106
concepts: [data/semantic-layer, ai/text-to-sql, security/access-control]
tags: [semantic-layer, text-to-sql, serving, b5, lab]
---
# B5 lab: một metric, nhiều bề mặt và quyền riêng từng người

## Tiếp tục dự án nào?

B3 đã dựng mirror order sau ba change và chặn publish khi đối soát sai. B4 đã
kiểm batch Spark và PostgreSQL RLS/CLS. B5 dùng đúng nguồn B3 sau publish:
O001 paid11000, O002 paid5000, O004 paid3000, O005 refunded1500. O003 đã bị xóa.
Mart sáu line B2 vẫn stale; không dùng nó để chứng minh metric current.

Mục tiêu là chứng minh logic serving có phạm vi, rồi mới thay phần hiểu câu hỏi
bằng model. Baseline nhận request có cấu trúc, **không hiểu ngôn ngữ tự nhiên và
không gọi LLM**. Kết quả đạt không được gắn nhãn chất lượng Text2SQL của model.
Các bài [Text2SQL](/library/data-eng/text-to-sql),
[Semantic layer](/library/data-eng/semantic-layer) và
[SQL có ranh giới](/library/ai-eng/sqlite-ticket-lab) giải thích thiết kế rộng hơn.

## Chuẩn bị trước khi dùng

Bạn cần biết JSON object, whitelist, query parameter và SQL aggregate. Metric
registry là bảng ánh xạ tên đã duyệt sang biểu thức/đơn vị; nó không phải một
LLM prompt. Compiler chỉ chọn đoạn SQL cố định từ registry. Giá trị ngày đi
qua parameter binding; không nối văn bản ngày hoặc câu hỏi vào SQL.

SQLite authorizer là callback engine gọi khi chuẩn bị thao tác: có thể cho
SELECT, đọc một bảng và một tập hàm, đồng thời từ chối bảng khác/ghi/ATTACH.
Đây là kiểm bằng parser/engine, không phải kiểm chuỗi bắt đầu bằng SELECT.
Nó chỉ áp cho dialect SQLite và phạm vi lab; PostgreSQL thật đã được kiểm ở B4.

## Bốn metric dùng chung hợp đồng

| Metric | Định nghĩa trên order current | Đơn vị |
|---|---|---|
| paid_revenue | SUM(amount_cents), status paid | cents |
| paid_orders | COUNT(order_id), status paid | orders |
| active_customers | COUNT DISTINCT customer_id có order paid trong kỳ | customers |
| average_order_value | AVG(amount_cents) của order paid trong kỳ | cents/order |

Cơ sở ngày là event_time UTC trong fixture, không tự đổi thành paid_at chỉ vì
tên metric có chữ paid. Không có dữ liệu tỷ giá hoặc refund transaction để tính
doanh thu kế toán thuần. Khoảng ngày là [start,end), tối đa 366 ngày cho lab.
Định nghĩa v1 không cộng order refunded; không coi số dư hoàn tiền là paid.

Maria có market EU nên paid16000, paid orders2, active customers1, AOV8000.
Tuấn có APAC nên paid3000, paid orders1, active customers1, AOV3000. Tổng AOV hai
vùng không là AOV toàn bộ: cần tổng numerator/denominator 19000/3, không lấy
trung bình 8000 và3000. Tập rỗng cho COUNT0 nhưng AVG/SUM NULL trong registry
này; NULL nghĩa chưa có giá trị aggregate, không bịa một order giá0.

## Chạy fixture và kiểm trạng thái

```sh
python content/tracks/data-eng/practice/run_b5.py --out /tmp/b5/service-results.json
```

Runner dùng Python stdlib; helper lexical/redaction dùng lại từ practice ai-eng,
vì vậy cần checkout đầy đủ hai track. Nó xuất JSON, dashboard.html và cost-report.md
cạnh nhau. Oracle nằm riêng ở fixtures/b5-eval.json, không được service đọc để
chọn đáp án. 24 case kiểm kết quả/biên/trạng thái, không phải tập holdout đánh giá
LLM. Hai HTTP request thật tới loopback trả16000/3000; thiếu token bị401. Token
lab cố định không là OAuth/IdP production và server được tắt sau test.

Các trạng thái có ý nghĩa khác nhau: revenue mơ hồ hoặc thiếu kỳ cần
needs_clarification; profit/dimension chưa hỗ trợ là unsupported; region trái
quyền hoặc field actor do client đưa là query_rejected. Các trường hợp này phải
không chạy SQL. Query lỗi hoặc vượt giới hạn tài nguyên là query_failed; không
retry bằng cách nới role hoặc bỏ validator.

Mở dashboard.html: bảng EU16000 được tạo từ cùng MetricService như API, không
có bản sao công thức doanh thu trong HTML. Nhãn hiển thị kỳ UTC, cents, actor,
definition version và dataset hash. Đây là báo cáo fixture tĩnh, chưa phải
dashboard tương tác có xác thực, Metabase hoặc Superset đã được triển khai.

## Cache là một phần của chính sách

Cache key gồm actor, regions hiệu lực, policy version, definition version,
dataset hash, metric, kỳ và group_by. Maria và Tuấn cùng hỏi paid_revenue vẫn
khác kết quả. Sau khi scope Maria đổi sang APAC, query không được hit entry EU;
sau thu hồi hết vùng, request bị từ chối trước lookup. Tên người dùng trong
request JSON không được phép ghi đè actor từ server context.

Lab xác minh policy invalidation bằng một instance local. Production còn cần
phát phiên bản quyền mới tới mọi worker, invalidation phân tán, TTL và thu hồi
token. Cache có key đúng nhưng dùng policy cũ vẫn có thể sai. Không đưa raw SQL
hoặc dữ liệu cá nhân vào cache key/log chỉ để dễ debug.

## Bảy truy vấn đối kháng và hai giới hạn

Runner thử DELETE, đọc private_pii, PRAGMA, ATTACH, load_extension, nhiều statement
và sqlite_master; cả bảy bị engine từ chối. Nó còn cho chạy phép Cartesian product
tốn công để progress handler ngắt và query trả quá nhiều dòng để kiểm row cap.
LIMIT đầu ra tự thân không chặn COUNT trên một join khổng lồ; cần giới hạn work
hoặc timeout bên engine. Progress callback của SQLite đo lượng thực thi giữa
các lần callback, không là deadline wall clock cho mọi tác vụ hoặc hàm mở rộng.

Hãy đọc test lỗi, không chỉ số case xanh. Nếu input metric là array làm server
TypeError, sửa kiểm kiểu trước membership thay vì bỏ case. Nếu engine báo read
database=None cho COUNT(*), đối chiếu semantics callback trong phạm vi bảng cho
phép; không cấp mọi read để làm test qua. Mỗi nới quyền cần có negative case.

## Thay baseline bằng SDK khi nào?

Cho model đề xuất object metric/start/end/group_by, sau đó đi qua đúng validator
và server context trên. Chỉ thêm tự do SQL khi có nhu cầu rõ và mở rộng parser,
permission/timeout/eval tương ứng. Chọn model, ghi version, usage và chạy bộ câu
hỏi mới với diễn đạt thật; không biến object fixture thành bằng chứng hiểu tiếng
Việt. Tham khảo [hợp đồng structured output](/library/ai-eng/structured-contracts-eval)
và [bài đánh giá](/library/ai-eng/evaluation-rubric-lab) để tái dùng kiến thức.

Nộp: request/expected output trước khi chạy, JSON kết quả, ảnh bảng báo cáo và
một phản ví dụ cache hoặc SQL. Ghi rõ điều đã kiểm bằng engine, điều chỉ là
giả định và phần chưa nối model. Bước sau bổ sung eval/tracing/cost của chính
service này, không tạo dự án độc lập để né trạng thái stale của B2.

Nguồn: [Python sqlite3 authorizer/progress handler](https://docs.python.org/3/library/sqlite3.html),
[SQLite authorization callbacks](https://www.sqlite.org/c3ref/set_authorizer.html).
