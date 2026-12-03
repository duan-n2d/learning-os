---
title: 'Bậc 3 — dbt, Airflow và dlt: chứng minh từng ranh giới'
summary: Chạy model, snapshot, DAG task và connector local với assertion cụ thể, không coi stub hoặc parse là pipeline thành công.
category: Thực hành orchestration
level: intermediate
minutes: 18
order: 302
concepts: [data/orchestration, data/data-quality, data/cdc]
tags: [b3, dbt, airflow, dlt, quality-gate]
---
# dbt, Airflow và dlt: chứng minh từng ranh giới

## Từ code chạy một lần tới workflow có bằng chứng

Học [lab CDC/replay](/library/data-eng/b3-cdc-replay-lab) trước. Cùng dữ liệu có
paid hiện tại 19000 được dùng để kiểm ba trách nhiệm khác nhau: dlt nạp, dbt
biến đổi/test và Airflow điều phối. Không coi framework nào tự giải quyết toàn bộ
transaction, metric hay quyền của hệ thống. Logic domain vẫn phải có baseline.

Các runner dùng dữ liệu tự tạo và storage cục bộ. Không có API key, warehouse
trả phí hay seed D1. Cài dependency vào môi trường riêng theo README thực hành;
Airflow được chạy trên Linux trong WSL, không cài native Windows rồi giả định
được hỗ trợ tương đương.

## Chuẩn bị cú pháp trước khi chạy framework

Trong model dbt, `{{ ref('raw_changes') }}` được Jinja/dbt render thành tên quan
hệ và tạo dependency; `{{ this }}` là quan hệ target của model. `{% if ... %}`
chọn nhánh khi compile, chưa phải một dòng SQL gửi nguyên sang DuckDB.
`is_incremental()` đúng khi target đã tồn tại dưới dạng bảng, model được cấu
hình incremental và lượt chạy không yêu cầu full refresh. Xem SQL đã compile
trong target để phân biệt template với query thực.

Trong Python, decorator như `@task` hoặc `@dlt.resource` bọc hàm theo giao thức
framework. Gọi task trong lúc định nghĩa DAG tạo dependency/XComArg, không phải
cho phép chạy I/O nặng ngay khi scheduler parse file. Generator dùng `yield`
cấp từng phần dữ liệu; khác `return` kết thúc hàm với một kết quả. Với lab nhỏ,
đọc bốn function và chỉ ra side effect ở đâu trước khi chạy runner.

## dbt: incremental không phải cứ append

`dbt_b3` chứa hai model, hai seed được runner tạo và một snapshot. Seed đọc lại
các order B1 cùng ba change từ B3, không tạo bộ dữ liệu ngẫu nhiên mới. Khai báo
kiểu seed tường minh: event_time giữ chuỗi UTC của contract. Nếu để inference
đổi nó thành TIMESTAMP, một biểu thức SUBSTR theo chuỗi sẽ không còn đúng kiểu.

`current_orders` dùng unique_key order_id và strategy delete+insert của adapter
đã kiểm. Window chọn source_seq mới nhất trong input; tombstone giữ version của
delete. Khi `is_incremental()` đúng, lọc từ MAX source_seq của target trở đi để
có overlap tại biên. Đây là hợp đồng sequence đơn giản của lab, không xử lý mọi
nguồn có correction timestamp cũ. Không dùng một high-water mark chỉ tiến lên
nếu nguồn không bảo đảm cập nhật đáng tin cậy.

Runner thực thi tám lệnh CLI: seed, run, test, run lại, full-refresh, snapshot,
seed khách đã đổi vùng, snapshot lần hai. Phải có năm key current_orders (bốn live,
một tombstone), paid 19000; incremental và full refresh có cùng toàn bộ giá trị
business. Năm data test kiểm unique/not-null, nhưng chúng không tự chứng minh
metric đúng: các assertion Python còn đối chiếu hai ngày 16000/3000.

## Snapshot dùng đồng hồ nào?

Snapshot check-strategy quan sát C001 chuyển Hà Nội → TP.HCM giữa hai lần chạy.
Kết quả bốn phiên bản, ba dòng hiện tại. dbt_valid_from/dbt_valid_to trong ví dụ
này phản ánh thời điểm quan sát/chạy snapshot, không phải mặc định là business
valid_time của B2. Một thay đổi xảy ra tuần trước nhưng hôm nay mới nhìn thấy
không được tự coi hiệu lực từ hôm nay cho mọi báo cáo. Đặt hai loại thời gian
đúng tên và chọn theo yêu cầu nghiệp vụ.

## Airflow: task đã chạy, không chỉ DAG parse được

DAG có capture → apply → validate → publish. XCom truyền đường dẫn nhỏ hoặc
tổng kết, không truyền DataFrame hoặc connection SQLite. Capture cố ý lỗi lần
thử đầu và được retry một lần; lần hai thành công. Validate là lỗi xác định,
retries=0. Hai DAG test thật xác nhận:

- Nhánh bình thường: cả bốn task success, capture thử hai lần.
- Nhánh ép quality lỗi: validate failed sau một lần; publish upstream_failed và
  không thực thi, không được coi là một bản phát hành thành công.

`dag.test()` chạy task SDK và metadata DB cục bộ. Nó không kiểm scheduler theo
lịch, executor phân tán, OAuth, worker crash hoặc backfill trên cluster. Dữ liệu
SQLite của từng run là artifact tạm; không truyền đường local như thể worker ở
máy khác chắc chắn nhìn thấy. Production cần storage mà các task được cấp quyền
truy cập và contract bàn giao phù hợp.

## dlt: destination có semantics riêng

HTTP loopback trả hai trang dữ liệu. dlt nạp DuckDB với primary key và
dedup_sort source_seq; chạy lại giữ năm key và paid 19000. Khi API thêm cột
surprise, schema contract freeze phải thất bại; đích đã commit không đổi. Lỗi
load còn có thể để pending package, nên đọc trạng thái package trước khi gửi dữ
liệu mới hoặc bỏ package trong môi trường thật.

Đổi sang filesystem/Iceberg không tự bảo đảm cùng ngữ nghĩa. Engine đã kiểm yêu
cầu source key duy nhất cho upsert; lab chủ động chọn version mới nhất từng
order trước khi gửi batch Iceberg. Hai lần ghi giữ năm record business đúng,
paid 19000. Bản trong Iceberg được đọc bằng PyIceberg để đối chiếu các trường,
không chỉ tin một dòng “load completed”. Không suy các kết quả này sang mọi
destination hoặc connector managed.

## HTTP và webhook cũng có test nguồn

`test_b3_api.py` trích helper trong [bài API](/library/data-eng/api-and-event-ingestion)
để chạy HTTP thật: Retry-After dạng giây/date, giới hạn thử/wait/byte, 400 không
retry, JSON lỗi. Webhook ký timestamp+body, lấy ID từ body đã ký, từ chối stale,
chữ ký sai và cùng ID khác payload; queue lỗi không được trả ack thành công.
Event sourcing fold cũng từ chối loại event chưa hỗ trợ. Giao thức HMAC là giao
thức lab, không phải chữ ký chung của nhà cung cấp.

Nguồn: [Airflow DAG debugging](https://airflow.apache.org/docs/apache-airflow/stable/executor/debug.html),
[dbt incremental models](https://docs.getdbt.com/docs/build/incremental-models),
[dlt filesystem](https://dlthub.com/docs/dlt-ecosystem/destinations/filesystem).
