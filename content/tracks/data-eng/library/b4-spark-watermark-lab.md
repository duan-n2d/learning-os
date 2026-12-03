---
title: "B4 lab: Spark plan, state và dữ liệu đến muộn"
summary: "Đọc plan của Spark thật, nối dữ liệu B3 và theo dõi window đóng bằng watermark với fixture có kết quả đối chiếu."
category: "Thực hành dữ liệu"
order: 104
concepts: [data/streaming]
tags: [spark, streaming, watermark, b4, lab]
---
# B4 lab: Spark plan, state và dữ liệu đến muộn

## Mục tiêu và kiến thức chuẩn bị

Bạn đã có current order của B3: 4 đơn live, paid 19000 cents, cùng một tombstone
ở mirror. Bài này dùng lại **nguồn đã cập nhật** của B3 để kiểm phép tính Spark;
không sửa mart line B2 đang stale. Bạn cần đọc được filter, join, GROUP BY và
hiểu schema là hình dạng, còn contract là cả ý nghĩa của dữ liệu.

SparkSession là điểm vào Spark SQL. DataFrame mô tả phép biến đổi có schema;
`where`/`join` tạo kế hoạch, còn `collect` hoặc `count` mới yêu cầu thực thi.
Trong lab, collect chỉ lấy hai vùng tổng hợp và ba window nhỏ; không collect
một bảng production lên driver. Phần tính toán dùng hàm Spark chạy trong JVM,
không có Python UDF. Driver điều phối; executor thực thi task. Chạy local[2]
cho hai luồng xử lý local, không mô phỏng mạng của cluster nhiều máy.

## Chạy và đọc bằng chứng

Mã tham chiếu nằm ở `content/tracks/data-eng/practice/b4_spark.py`. Tạo venv,
cài `requirements-b4-spark.txt`, dùng Java 21 tương thích và đặt JAVA_HOME.
Trên Windows, dùng WSL cho lab đọc file/checkpoint: probe JVM chạy được chưa
chứng minh Hadoop FileSystem chạy được. Lần kiểm Windows native gặp lỗi
NativeIO; kết quả đạt được bằng WSL Linux, Python 3.12, Spark 4.3.0, Java
21.0.13.1. Không cần cluster cloud hoặc tải winutils từ nguồn không rõ.

```sh
python content/tracks/data-eng/practice/b4_spark.py --out /tmp/b4-spark-results.json
```

JSON kết quả chứa phiên bản, plan thực thi, tổng theo vùng, window đã đóng,
số dòng bị watermark loại và hash script. Các assertion phải đạt trước khi
dùng JSON làm bằng chứng. Nếu lỗi import, kiểm đúng venv/PYSPARK_PYTHON; nếu
lỗi Java, kiểm JAVA_HOME và phiên bản trước khi thay logic tính tiền.

## Batch: nhìn plan trước khi bàn hiệu năng

Fixture gán sales market EU cho C001, APAC cho các khách còn lại. Đây là vùng
kinh doanh tổng hợp cho bài lab, không phải tỉnh/thành trong dimension B2.
Lọc `status='paid'`, join bảng ánh xạ ba khách, rồi cộng cents theo region:

| Region | Order paid | Tổng cents |
|---|---|---:|
| EU | O001, O002 | 16000 |
| APAC | O004 | 3000 |

O005 refunded không vào doanh thu paid; O003 đã xóa khỏi nguồn. Tổng hai vùng
phải là 19000. Nếu ra 17000, bạn có thể đang đọc baseline B1/B2 thay vì nguồn
sau CDC; nếu đếm refunded, bộ lọc nghiệp vụ sai dù Spark không báo lỗi kiểu.

Lab chủ động broadcast dimension rất nhỏ. Plan có `BroadcastHashJoin` chứng
minh engine đã chọn đường join đó, không chứng minh nhanh hơn cho mọi bảng.
Broadcast chuyển bản build side tới nơi thực thi, nên bảng quá lớn có thể
gây áp lực RAM. Không hint broadcast bảng lớn chỉ vì fixture ba dòng chạy được.

Phép `repartition(2, 'customer_id')` tạo `Exchange`: dữ liệu được phân phối lại
theo khóa để các dòng cần xử lý cùng nhau tới đúng partition. Ở cluster, shuffle
có thể tốn mạng, serialization, spill và skew; local fixture không đo các chi
phí đó. Lab tắt AQE để plan dễ dự đoán; production cần đo với cấu hình thật.
Chưa có benchmark tốc độ hay kết luận nên đổi ngôn ngữ từ Python sang Rust.

## Streaming: timestamp của event khác đồng hồ xử lý

Phần streaming là fixture riêng về **event delta**, không phải CDC upsert order.
Không cộng các update order nhiều lần rồi gọi đó là doanh thu current state.
File đầu có ba event UTC: a lúc 00:00:10/100, b lúc 00:01:10/200, c lúc
00:10:10/300. Window tumbling dài một phút dùng khoảng nửa mở [start,end).
Watermark đặt trễ hai phút; state giữ các tổng chưa đủ điều kiện hoàn tất.

Khi tiến độ event time đã tới 00:10:10, watermark có thể tiến tới 00:08:10 qua
micro-batch tiếp theo. Append mode chỉ phát window đã qua ranh giới watermark;
không được gọi window vừa nhận event là đã chốt. `processAllAvailable()` xử lý
cả các batch cần thiết để state/watermark tiến, nên không suy một file bằng
đúng một batch hoặc watermark đổi tức thì ngay tại dòng dữ liệu đó.

File thứ hai có event late lúc 00:00:20/999 và d lúc 00:20:10/400. Sau xử lý,
kết quả đã phát đúng như sau:

| Window start UTC | Tổng đã chốt |
|---|---:|
| 00:00:00 | 100 |
| 00:01:00 | 200 |
| 00:10:00 | 300 |

Event 999 đến khi window cũ đã qua watermark nên không sửa 100 thành 1099;
metric `numRowsDroppedByWatermark` của fixture là 1. Window 00:20 vẫn mở, không
có trong bảng append. Dừng stream hoặc chờ đồng hồ thật không tự tạo event-time
progress đủ để đóng mọi window còn lại. Giữ raw để replay/batch reconciliation
nếu nghiệp vụ không cho phép bỏ những event đến quá muộn.

Watermark là chính sách trade-off state/latency/completeness, không phải chứng
minh không còn event cũ trên thế giới. Với nhiều input, policy chọn watermark
và stream đứng yên có thể làm output khác. Đừng ngoại suy fixture một input
thành quy tắc mọi record trễ hơn threshold luôn bị loại trong mọi operator/mode.

## Ranh giới an toàn khi thử lại

File được viết hoàn chỉnh bên ngoài thư mục input rồi đổi tên vào cùng filesystem,
để reader không thấy file còn đang ghi. Checkpoint riêng nằm trong thư mục tạm;
runner stop query rồi stop Spark. Memory sink dùng cho quan sát local, không
chứng minh exactly-once sau restart. Chưa kiểm Kafka broker, Flink, Iceberg sink,
khả năng chịu mất máy hoặc hiệu năng production.

Tự làm: dự đoán kết quả nếu đổi 999 thành event trong window còn mở; chạy với
thư mục/checkpoint mới rồi đối chiếu progress. Sau đó giải thích vì sao xóa
checkpoint production không phải cách chữa late data. Nộp JSON và một đoạn
giải thích gồm input scope, status, units, watermark và những gì chưa kiểm.

Đọc tiếp: [Streaming và khôi phục](/library/data-eng/streaming-architectures-and-recovery),
[Query engines và performance](/library/data-eng/query-engines-and-performance).
Nguồn: [Spark SQL tuning](https://spark.apache.org/docs/4.3.0/sql-performance-tuning.html),
[Structured Streaming APIs](https://spark.apache.org/docs/4.3.0/streaming/apis-on-dataframes-and-datasets.html).
