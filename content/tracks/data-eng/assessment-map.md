# Assessment map — Data Engineering

Các form dưới đây dùng câu nguyên bản, không phải đề chứng chỉ. App hiện chưa tự khóa bậc hoặc lọc đúng form; mở các câu theo ID để tự kiểm. Không dùng random toàn domain làm thay thế vì domain còn có câu bậc sau.

## Bậc 1

| Form | Số câu | Dễ / vừa / khó | Thời gian | Đạt |
|---|---:|---|---|---|
| B1-FOUNDATIONS | 10 | 7/3/0 | 12 phút | 7/10 |
| B1-SQL | 10 | 7/3/0 | 15 phút | 7/10 |
| B1-GATE | 20 | 14/6/0 | 25 phút | 14/20 |

### B1-FOUNDATIONS

1. `s_41581b66c4038bf6` · `processing` · mức 1 · Bậc 1: HTTP 200 nhưng body là HTML. Bước nào vẫn cần thực hiện trước khi nhận dữ liệu?
2. `s_0c69d15fab541f59` · `processing` · mức 1 · Bậc 1: nguồn gửi order_id là "001". Cách giữ định danh đúng contract là gì?
3. `s_eb16ac50d055ff40` · `processing` · mức 1 · Bậc 1: {} khác {"amount": null} ở điểm nào?
4. `s_b8b99ecc702cd2ad` · `processing` · mức 1 · Bậc 1: một batch có dòng sai schema. Thông tin nào phù hợp cho báo cáo cách ly giả lập?
5. `s_c16d851750489002` · `processing` · mức 1 · Bậc 1: Python đọc một JSON array thì cấu trúc tương ứng thường là gì?
6. `s_d433ea0512fd89c8` · `processing` · mức 1 · Bậc 1: lệnh nào giúp xem nội dung đã stage trước khi commit?
7. `s_582bb41517e19b49` · `processing` · mức 1 · Bậc 1: gitignore vừa thêm một file secret đã được theo dõi. Điều nào đúng?
8. `s_c59179ccf8b28148` · `processing` · mức 2 · Bậc 1: lỗi hạ tầng được chèn sau hai INSERT nhưng trước COMMIT. Test rollback phải khẳng định điều gì?
9. `s_35059c2279dbf05e` · `processing` · mức 2 · Bậc 1: nguồn trả cùng O001 nhưng amount thay từ "100.00" thành "200.00". Contract snapshot bất biến yêu cầu gì?
10. `s_f5dc6007ff74478a` · `processing` · mức 2 · Bậc 1: nhận HTTP 400 do tham số sai. Lab client nên làm gì?

### B1-SQL

1. `s_7c93f58593a191cb` · `sql` · mức 1 · Bậc 1: grain của orders trong fixture là gì?
2. `s_bfc6723b74763615` · `sql` · mức 1 · Bậc 1: metric paid_cents của fixture nhận những status nào?
3. `s_dff7867f09de9eda` · `sql` · mức 1 · Bậc 1: paid amount_cents là 10000, 5000 và 2000. Tổng kỳ vọng là bao nhiêu?
4. `s_4a3a906b2d43d940` · `sql` · mức 1 · Bậc 1: mệnh đề nào lọc từng dòng trước khi nhóm theo semantics SQL?
5. `s_06dc13b8ed666af3` · `sql` · mức 1 · Bậc 1: GROUP BY customer_id đổi đầu ra sang grain nào khi chỉ chọn customer_id và SUM(amount_cents)?
6. `s_d07243ca61c1b2ba` · `sql` · mức 1 · Bậc 1: lọc một nhóm có tổng tiền lớn hơn 10000 thì dùng mệnh đề nào trực tiếp?
7. `s_a7a1ea87026a1496` · `sql` · mức 1 · Bậc 1: phép kiểm NULL nào đúng?
8. `s_3946e39b5ac098f7` · `sql` · mức 2 · Bậc 1: paid_cents của C001 là 15000, C002 là 2000. Sau join hai touchpoint của C001 và một của C002, SUM sai là bao nhiêu?
9. `s_22f85e9740289da7` · `sql` · mức 2 · Bậc 1: chỉ cần giữ đơn của khách có touchpoint. Cách nào tránh fanout?
10. `s_fb36beaa26bd0c51` · `sql` · mức 2 · Bậc 1: blacklist chứa C002 và NULL. NOT IN làm số đơn paid còn lại thành 0. Cách sửa theo contract customer_id không NULL là gì?

### B1-GATE

1. `s_a150cba53d5aa13a` · `processing` · mức 1 · Bậc 1: timeout 2 giây cho mỗi request có đảm bảo 100 trang hoàn tất trong 2 giây không?
2. `s_c0017356d99ac18d` · `processing` · mức 1 · Bậc 1: client liên tục nhận lại cùng next_cursor. Nó nên làm gì?
3. `s_4bd511907b16650b` · `processing` · mức 1 · Bậc 1: cùng order_id và cùng payload chuẩn hóa được gửi lại sau mất response. Đích lab phải làm gì?
4. `s_0acfa3b9e959d9c1` · `processing` · mức 1 · Bậc 1: số tiền nguồn là "1.001" nhưng contract chỉ cho tối đa hai chữ số thập phân. Hành vi đúng là gì?
5. `s_fd1a20f5acc03ec9` · `processing` · mức 1 · Bậc 1: chọn bằng chứng bàn giao tái tạo được.
6. `s_6eb0caaacfd59df0` · `processing` · mức 1 · Bậc 1: content hash dùng để làm gì trong lab snapshot bất biến?
7. `s_fcadff15c0e14846` · `processing` · mức 2 · Bậc 1: response không có Content-Length. Cách bảo vệ bộ nhớ trong lab là gì?
8. `s_3dbe8c8cfd0970d0` · `processing` · mức 2 · Bậc 1: 12 dòng vào, 5 insert, 1 duplicate, 6 rejected. Đối soát nào đúng?
9. `s_ef6501cd337e8c5c` · `sql` · mức 1 · Bậc 1: WHERE giữ dòng nếu biểu thức có giá trị unknown không?
10. `s_a60ee7e83eb4463f` · `sql` · mức 1 · Bậc 1: trong SQLite, COUNT(*) trên tập rỗng trả gì?
11. `s_a6ace9fc9100e1ea` · `sql` · mức 1 · Bậc 1: trong SQLite, SUM(amount_cents) trên tập rỗng trả gì?
12. `s_e22878e3b5fbf6fb` · `sql` · mức 1 · Bậc 1: COUNT(amount_cents) khác COUNT(*) thế nào nếu cột có NULL?
13. `s_3bd5a1a3b500d332` · `sql` · mức 1 · Bậc 1: ORDER BY bên ngoài OVER có sửa tie-break bên trong window không?
14. `s_a950f58841e51657` · `sql` · mức 1 · Bậc 1: thêm window SUM vào SELECT mà không GROUP BY thường giữ grain nào?
15. `s_5dfbf05a7190173f` · `sql` · mức 1 · Bậc 1: bảng touchpoints có hai dòng khớp C001. Một order của C001 tạo bao nhiêu cặp qua INNER JOIN theo customer_id?
16. `s_96640339096f6dfe` · `sql` · mức 1 · Bậc 1: EXISTS trong query lọc orders theo touchpoint trả lời câu hỏi nào?
17. `s_c2550cb1e994498b` · `sql` · mức 2 · Bậc 1: hai đơn cùng event_time cần running total lần lượt 10000 rồi 15000 theo order_id. Window nào đúng?
18. `s_cb921ba58a97cf20` · `sql` · mức 2 · Bậc 1: SUM OVER chỉ ORDER BY event_time trong SQLite, hai đơn của C001 cùng timestamp. Vì sao cả hai có running_total 15000?
19. `s_f8bacb0b50f60b1c` · `sql` · mức 2 · Bậc 1: hai order khác nhau đều amount_cents = 5000. Vì sao SUM DISTINCT amount không phải cách sửa fanout tổng quát?
20. `s_4f62f435585ed1b2` · `sql` · mức 2 · Bậc 1: báo cáo yêu cầu một dòng mỗi khách nhưng SELECT thêm order_id không aggregate. Vấn đề gì cần sửa?

Nếu chưa đạt: foundations → workspace-git/python-records/http-files-api/contract-transaction; SQL → sql-select-aggregate/sql-join-grain/null-subquery/window-functions. Mốc bậc còn yêu cầu mọi tiêu chí thực hành trong b1-project.

50 câu thêm ở bậc 1: processing 14/6/0 và sql 21/9/0 = 35/15/0. Tổng domain vẫn chứa các câu cũ ở bậc cao hơn.

## Bậc 2

Hai chapter form 10 câu/15 phút, ≥7/10; B2-GATE 20 câu/30 phút, ≥14/20 cùng mọi tiêu chí thực hành. Chapter/gate dùng các câu khác nhau trong từng domain. Mỗi form chapter 2/6/2; gate 4/12/4 (dễ/vừa/khó).

### B2-MODELING

1. `s_c903ac4e0bf97e65` · `modeling` · mức 1 · Trong star schema bán lẻ, những cột nào thường thuộc về bảng dimension (không phải fact)? (chọn tất cả)
2. `s_d3235a645108027b` · `modeling` · mức 1 · Phát biểu nào đúng khi so sánh star schema với snowflake schema?
3. `s_bb23bec93274110a` · `modeling` · mức 2 · Khách hàng có thể chuyển nhà. Bộ phận phân tích cần báo cáo doanh số theo tỉnh/thành NƠI KHÁCH Ở TẠI THỜI ĐIỂM MUA, kể cả cho các đơn trong quá khứ. dim_customer nên xử lý thay đổi địa chỉ theo kiểu nào?
4. `s_5a76668b0d9af5fb` · `modeling` · mức 2 · Theo quy trình thiết kế dimensional của Kimball, sau khi chọn quy trình nghiệp vụ (business process), bước TIẾP THEO là gì?
5. `s_2a5ed3353c4d3df2` · `modeling` · mức 2 · Bảng fact_account_balance lưu số dư cuối ngày của mỗi tài khoản. Phép tính nào cho kết quả SAI về nghiệp vụ?
6. `s_45d2279eaef664be` · `modeling` · mức 2 · Vì sao dim_customer kiểu SCD Type 2 cần surrogate key thay vì dùng thẳng customer_id từ hệ thống nguồn làm khoá chính?
7. `s_cc297243a992432a` · `modeling` · mức 2 · Team backend đổi tên cột user_id thành account_id trong bảng events mà không báo trước, làm hỏng 15 pipeline phía sau. Biện pháp PHÒNG NGỪA phù hợp nhất là gì?
8. `s_396f3982ae2d3f72` · `modeling` · mức 2 · Công ty có fact_sales và fact_returns. Muốn tính tỷ lệ trả hàng theo từng sản phẩm và tháng bằng cách 'drill across' hai fact. Điều kiện quan trọng nhất là gì?
9. `s_bdf6082de204cdf0` · `modeling` · mức 3 · Fact bán hàng đến trước khi thông tin sản phẩm mới có trong dim_product (late-arriving dimension). Cách xử lý phổ biến nhất giữ được toàn vẹn là gì?
10. `s_0d39bb3ca32b1ca4` · `modeling` · mức 3 · Đội muốn gộp mọi thứ vào One Big Table (denormalize hoàn toàn) cho BI. Nhược điểm chính cần cân nhắc là gì?

### B2-GATE

1. `s_ea8d913066210b22` · `modeling` · mức 1 · Đặc điểm nào là của hệ thống OLAP (phân tích) chứ không phải OLTP? (chọn tất cả)
2. `s_1fc5f9d6f52999de` · `modeling` · mức 1 · fact_order_line có cột order_number (mã đơn), không có thuộc tính nào khác của đơn hàng để tạo bảng dimension riêng. Thành phần này được gọi là gì?
3. `s_6a599fc1e8e2c13d` · `modeling` · mức 2 · Trường học muốn ghi nhận sinh viên nào tham dự buổi học nào, vào ngày nào — không có số liệu đo lường nào khác. Đây là loại bảng gì?
4. `s_6e49f2a69f16729c` · `modeling` · mức 2 · Fact bán hàng cần gắn với phiên bản vùng của khách TẠI thời điểm mua. dim_customer là SCD Type 2 có valid_from, valid_to. Cách join đúng là gì?
5. `s_62fe6a790ee91d0e` · `modeling` · mức 2 · Một tài khoản ngân hàng có thể có nhiều chủ sở hữu và một khách có nhiều tài khoản. Cách mô hình dimensional chuẩn để biểu diễn quan hệ nhiều-nhiều này là gì?
6. `s_8b6cbe08fa7ccec4` · `modeling` · mức 2 · fact_order có order_date, ship_date, delivery_date đều trỏ tới cùng một bảng dim_date. Cách thiết kế chuẩn là gì?
7. `s_b21ad7402f29ad79` · `modeling` · mức 2 · Trong Data Vault, bảng nào lưu các thuộc tính mô tả và lịch sử thay đổi của một thực thể?
8. `s_b440c67a90860ff9` · `modeling` · mức 2 · Bạn cần phân tích thời gian xử lý từng mốc của một đơn hàng (đặt, thanh toán, đóng gói, giao) và mỗi đơn là MỘT dòng được cập nhật khi qua từng mốc. Loại fact table nào phù hợp?
9. `s_bce44c6879618f50` · `modeling` · mức 3 · Bậc 2: báo cáo theo vùng hiện tại khác báo cáo theo vùng lúc mua. Cách thiết kế đúng là gì?
10. `s_c131a48a6977f1b1` · `modeling` · mức 3 · Bậc 2: một source row đã MATCHED UPDATE trong MERGE thông thường. Muốn SCD2 vừa đóng cũ vừa chèn mới cần gì?
11. `s_9e6557bd5e1a40b2` · `storage-formats` · mức 1 · Với Kafka, vì sao Avro (có Schema Registry) thường hợp hơn Parquet để serialize từng message?
12. `s_3d8ba8bce6cbbaf2` · `storage-formats` · mức 1 · Bậc 2: Parquet ghi năm dòng với row_group_size=2 trong fixture tạo bao nhiêu row group?
13. `s_d12f376bd92b7673` · `storage-formats` · mức 2 · Trong Delta Lake, điều gì quyết định những file Parquet nào thuộc về version hiện tại của bảng?
14. `s_91a3c5bb236419f0` · `storage-formats` · mức 2 · Iceberg đổi partition spec từ days(event_ts) sang hours(event_ts). Có bắt buộc rewrite toàn bộ file cũ trước khi tiếp tục đọc bảng không?
15. `s_d28032e3cc921d1a` · `storage-formats` · mức 2 · Bạn chạy VACUUM với retention 0 giờ trên bảng Delta để tiết kiệm chỗ. Hệ quả có thể xảy ra là gì?
16. `s_0e13dae7fd1d9e69` · `storage-formats` · mức 2 · Iceberg có nhiều snapshot cũ và file không còn được tham chiếu làm tốn dung lượng. Thao tác bảo trì nào xử lý?
17. `s_e724c2f9bf35dfbf` · `storage-formats` · mức 2 · CSV so với Parquet cho dữ liệu trao đổi nội bộ lớn: lý do nào đúng cho việc chọn Parquet?
18. `s_2a670bdca7cf2cd5` · `storage-formats` · mức 2 · Bảng Parquet được ghi với các row group, mỗi cột có min/max. Truy vấn WHERE customer_id = 42 sẽ nhanh nhất khi nào?
19. `s_da3f1edef2169e2f` · `storage-formats` · mức 3 · Bảng sự kiện partition theo user_id có 80 triệu user. Vấn đề chính là gì?
20. `s_f6b2b1580ad6748b` · `storage-formats` · mức 3 · Hai job Spark cùng MERGE vào một bảng Delta, chúng cập nhật các file khác nhau. Điều gì xảy ra theo cơ chế concurrency của Delta?

### B2-STORAGE

1. `s_332046ddcb7dfb77` · `storage-formats` · mức 1 · Bảng sự kiện có 200 cột, các truy vấn dashboard thường chỉ đọc 3–5 cột và lọc theo khoảng ngày. Định dạng lưu trữ nào phù hợp nhất?
2. `s_1a84dd02dc4e45c4` · `storage-formats` · mức 1 · Những định dạng nào là định dạng lưu trữ theo cột (columnar)? (chọn tất cả)
3. `s_bc040191946d7da4` · `storage-formats` · mức 2 · Bạn cần serialize message ghi vào Kafka: ghi từng bản ghi, schema thay đổi thường xuyên (thêm field), consumer cũ vẫn phải đọc được. Lựa chọn phù hợp nhất?
4. `s_12596b2197849b05` · `storage-formats` · mức 2 · Một job streaming ghi micro-batch mỗi 30 giây, sau 1 tháng bảng có hàng trăm nghìn file ~50KB và truy vấn chậm dần. Cách xử lý đúng nhất?
5. `s_919078090b72c35a` · `storage-formats` · mức 2 · Bảng clickstream 5 TB/ngày, có 50 triệu user. Truy vấn thường lọc theo ngày, đôi khi lọc theo user_id. Chiến lược partition nào hợp lý nhất?
6. `s_bf03fa1098355391` · `storage-formats` · mức 2 · Truy vấn WHERE amount > 1000 trên file Parquet chạy nhanh vì nhiều row group bị bỏ qua mà không cần đọc. Cơ chế nào cho phép điều này?
7. `s_136b4ea3aecc9b96` · `storage-formats` · mức 2 · Open table format như Delta Lake và Apache Iceberg cung cấp những tính năng nào? (chọn tất cả)
8. `s_4940294b4bd906dc` · `storage-formats` · mức 2 · Spark đọc một file events.csv.gz dung lượng 20 GB và chỉ chạy 1 task cho bước đọc, rất chậm. Nguyên nhân chính?
9. `s_76a8b6009e01b130` · `storage-formats` · mức 3 · Bảng Iceberg được partition bằng transform days(event_ts). Người dùng chỉ viết WHERE event_ts >= '2024-05-01'. Điều gì xảy ra?
10. `s_c0ccf00b7a88ccfd` · `storage-formats` · mức 3 · Bảng cần nhận UPDATE/DELETE rất thường xuyên từ CDC, ưu tiên độ trễ ghi thấp; đọc có thể chấp nhận hơi chậm hơn. Chiến lược nào phù hợp?


## Bậc 3

Chapter:10 câu/15 phút, ≥7/10,2/6/2. Gate:20 câu/30 phút, ≥14/20,4/12/4. Câu chapter/gate tách nhau trong từng domain; mọi tiêu chí thực hành vẫn bắt buộc.

### B3-INGESTION

1. `s_b0e673b50e58e9a7` · `streaming-cdc` · mức1 · Service cần cập nhật DB và phát event 'OrderCreated' lên Kafka một cách nhất quán, tránh dual-write. Giải pháp phù hợp?
2. `s_1578f4fde36f2639` · `streaming-cdc` · mức1 · Bậc 3: cơ chế capture được b3_cdc.py thực thi là gì?
3. `s_835972e85a2982de` · `streaming-cdc` · mức2 · Một event Debezium có op = 'd'. Dữ liệu nào thường có trong event này?
4. `s_4be7b65a292021c9` · `streaming-cdc` · mức2 · Topic CDC được bật log compaction. Điều gì cho phép Kafka xoá hẳn một khoá khi dòng bị xoá ở nguồn?
5. `s_3e04bb20196c81be` · `streaming-cdc` · mức2 · Pipeline query-based CDC chạy mỗi 5 phút với WHERE updated_at > last_run. Hạn chế nào đúng?
6. `s_8defa9243044b5e2` · `streaming-cdc` · mức2 · Producer thêm cột nullable vào bảng nguồn, Schema Registry ở chế độ BACKWARD. Điều gì đúng?
7. `s_588f3485d6b07ec8` · `streaming-cdc` · mức2 · Topic trạng thái cần giữ bản mới nhất của mỗi key để dựng lại bảng và không cần giữ lịch sử đầy đủ. Cấu hình phù hợp?
8. `s_db88b60286b9a29f` · `streaming-cdc` · mức2 · Debezium vừa được thêm bảng mới cần nạp dữ liệu lịch sử mà không dừng streaming các bảng khác. Cách phù hợp?
9. `s_17b58b0519765abc` · `streaming-cdc` · mức3 · Connector Debezium Postgres dừng 3 ngày, đĩa máy nguồn đầy dần. Nguyên nhân khả dĩ nhất?
10. `s_bd7dfaaca3bad70f` · `streaming-cdc` · mức3 · Các thay đổi của cùng một khách phải được xử lý đúng thứ tự trong topic Kafka nhiều partition. Cách chọn key nào đúng?

### B3-GATE

1. `s_3dc372a30323279d` · `streaming-cdc` · mức1 · Bậc 3: checkpoint prefix đang 0 và chỉ nhận position 3. Trong stream liên tục của lab, prefix đúng là bao nhiêu?
2. `s_da0e4528a41aa21c` · `streaming-cdc` · mức1 · Bậc 3: sau delete O003, tombstone tối thiểu giữ vai trò gì?
3. `s_ee4c3c3306af7cb3` · `streaming-cdc` · mức2 · Bậc 3: paid B1=17000; O004 paid thêm3000, O001 tăng1000, O003 bị xóa2000. Paid hiện tại là bao nhiêu?
4. `s_cd4dd4867620d9e8` · `streaming-cdc` · mức2 · Bậc 3: event delete version3 tới trước create version1 của cùng key. Cách xử lý đúng là gì?
5. `s_e828730674b72de7` · `streaming-cdc` · mức2 · Bậc 3: update mới version2 đã có; delete cũ version1 đến sau. Delete có được áp dụng không?
6. `s_4af733f97bcabce6` · `streaming-cdc` · mức2 · Bậc 3: nguồn rollback một DELETE trong lab trigger. Change log phải thế nào?
7. `s_3fbfc1650a489d5f` · `streaming-cdc` · mức2 · Bậc 3: hai event cùng LSN nhưng source_order1/2. ROW_NUMBER chỉ ORDER BY LSN thiếu gì?
8. `s_9ff9789b681d671c` · `streaming-cdc` · mức2 · Bậc 3: cursor API luôn lặp cùng giá trị, có nên ghi checkpoint hoàn tất không?
9. `s_0938c857e3eb26eb` · `streaming-cdc` · mức3 · Đích lakehouse nhận event CDC có thể đến trùng và sai thứ tự. Cách MERGE an toàn nhất?
10. `s_e9d4353ae58b0674` · `streaming-cdc` · mức3 · Flink ghi vào Kafka với exactly-once. Consumer phía sau cần cấu hình gì để không thấy dữ liệu chưa commit?
11. `s_22fca7ae28128cda` · `orchestration-quality` · mức1 · SLA yêu cầu dashboard có dữ liệu ngày hôm trước trước 6:00 sáng, nhưng thường đến 10:00 mới có dù dữ liệu đúng và đầy đủ. Đây là vấn đề của chiều chất lượng nào?
12. `s_e851cae59d867de8` · `orchestration-quality` · mức1 · Những generic test nào có sẵn trong dbt Core (không cần cài package)? (chọn tất cả)
13. `s_58158aff82f28985` · `orchestration-quality` · mức2 · Sáng nay số dòng của bảng orders chỉ bằng 40% mức bình thường nhưng mọi test not_null, unique đều pass. Test nào thiếu?
14. `s_cf83c556f8991660` · `orchestration-quality` · mức2 · Điểm khác biệt chính giữa asset của Dagster và task của Airflow?
15. `s_9e6fa258ab13c67c` · `orchestration-quality` · mức2 · Đội nhận 200 cảnh báo/ngày, phần lớn là retry thành công, nên bỏ qua cảnh báo thật. Cải thiện tốt nhất?
16. `s_a48522f2414f37fa` · `orchestration-quality` · mức2 · Bậc 3: Airflow capture lỗi mạng tạm thời lần1, retries=1. Nhánh lab hợp lệ thành công sau bao nhiêu lần thử?
17. `s_14f2b8428916c8af` · `orchestration-quality` · mức2 · Bậc 3: validate lỗi dữ liệu xác định và retries=0. Publish downstream trong DAG test có state nào?
18. `s_6845078881dddb7c` · `orchestration-quality` · mức2 · Bậc 3: hai check sum paid đều17000 nhưng một order_id bị thay sai. Check nào cần bổ sung?
19. `s_0426b4c74bf92166` · `orchestration-quality` · mức3 · Bạn muốn người dùng chỉ thấy dữ liệu đã qua kiểm tra chất lượng. Mẫu nào phù hợp?
20. `s_ca3926cff4682b93` · `orchestration-quality` · mức3 · Producer muốn đổi tên cột amount thành total_amount trong bảng có data contract. Cách an toàn nhất?

### B3-ORCHESTRATION

1. `s_19620e85a4ca28c7` · `orchestration-quality` · mức1 · Trong Airflow, task A tạo một DataFrame 2 GB cần cho task B. Cách truyền dữ liệu đúng?
2. `s_1a1db4c9ad025a17` · `orchestration-quality` · mức1 · Task Airflow được cấu hình retries=3. Điều kiện quan trọng nhất để retry không làm hỏng dữ liệu là gì?
3. `s_0bb4346f10d4af63` · `orchestration-quality` · mức2 · Hàng chục sensor chờ file từ đối tác (có thể vài giờ) chiếm hết worker slot khiến task khác bị kẹt. Cách khắc phục phù hợp?
4. `s_dfee3d14596988e2` · `orchestration-quality` · mức2 · Trong dbt, macro is_incremental() trả về true khi nào?
5. `s_1513938df7f507de` · `orchestration-quality` · mức2 · Bảng nguồn products bị ghi đè giá mỗi khi thay đổi, nhưng phân tích cần lịch sử giá. Tính năng dbt nào phù hợp nhất?
6. `s_fcaba1516473af66` · `orchestration-quality` · mức2 · Một DAG @daily có start_date cách đây 6 tháng, catchup=True, vừa được bật lần đầu. Điều gì xảy ra?
7. `s_259017c9468a211d` · `orchestration-quality` · mức2 · Sensor trong Airflow poke mỗi 60 giây trong 6 giờ và chiếm worker slot suốt thời gian chờ. Cải thiện hợp lý là gì?
8. `s_de12ef91bb2a624b` · `orchestration-quality` · mức2 · Test not_null trên cột phụ ngày càng có vài bản ghi lỗi nhưng không ảnh hưởng báo cáo quan trọng. Cách cấu hình hợp lý?
9. `s_1cc7a5ab6161e9ec` · `orchestration-quality` · mức3 · DAG chạy hằng ngày (@daily) với timetable theo data interval (hành vi mặc định của Airflow 2). DAG run có data_interval_start = 2024-05-01 00:00 sẽ được kích hoạt khi nào và nên xử lý dữ liệu nào?
10. `s_668b1fb659998435` · `orchestration-quality` · mức3 · Bạn muốn dữ liệu mới chỉ hiển thị cho người dùng sau khi đã qua kiểm tra chất lượng; nếu kiểm tra thất bại, bảng production giữ nguyên. Mẫu thiết kế nào mô tả đúng?


## Bậc 4 — processing và governance

Mục tiêu mỗi pool30 là3/12/15; B4-PROC và B4-GOV mỗi form10=1/4/5, gate20=2/8/10. Processing chỉ lấy20 câu cũ trước B1 và10 câu mới B4; không trộn20 câu foundational B1. Governance dùng30 câu. Đây là form chọn thủ công, không phải domain processing toàn bộ có tỷ lệ này. Hai checkpoint và gate không lặp ID với nhau; mỗi pool còn10 câu tự ôn.

### B4-PROC

1. `s_cc8c3bec4f97e6b1` · `processing` · mức1 · Báo cáo 'số đơn hàng theo giờ' phải phản ánh thời điểm khách đặt hàng, kể cả khi ứng dụng mobile gửi dữ liệu trễ vài giờ do mất mạng. Nên nhóm theo thời gian nào?
2. `s_079ec267fcf51bd8` · `processing` · mức2 · Consumer đọc Kafka với at-least-once delivery (có thể nhận trùng khi retry). Ghi vào bảng orders. Cách hiệu quả nhất để kết quả cuối cùng 'exactly-once'?
3. `s_f16afe6744f38610` · `processing` · mức2 · Job streaming tính tổng theo cửa sổ 5 phút trên event time, watermark = max event time − 10 phút. Một sự kiện đến trễ 25 phút so với event time của nó. Điều gì nhiều khả năng xảy ra?
4. `s_c16904972fe6f782` · `processing` · mức2 · Job batch hằng ngày INSERT (append) dữ liệu của ngày D vào bảng đích. Hôm nay job lỗi giữa chừng và được chạy lại, gây trùng dữ liệu. Cách sửa căn cơ nhất?
5. `s_5078ed69f03bd208` · `processing` · mức2 · Bạn đồng bộ bảng customers từ MySQL bằng query 'SELECT * WHERE updated_at > last_run'. Loại thay đổi nào sẽ bị BỎ SÓT?
6. `s_1f90da1c721bc0e2` · `processing` · mức3 · Đơn hàng (fact) của khách C123 đến trước khi bản ghi khách hàng C123 xuất hiện trong dim_customer (early-arriving fact). Cách xử lý phổ biến giữ được tính toàn vẹn?
7. `s_7ce7f10db8fe1129` · `processing` · mức3 · Job Flink bị lỗi giữa chừng và tự khởi động lại từ checkpoint gần nhất. Điều gì giúp state đếm không bị sai lệch?
8. `s_8cbd33bbc0d40390` · `processing` · mức3 · Pipeline streaming đếm đơn hàng theo cửa sổ tumbling 1 giờ nhưng chưa biết nguồn có thể trễ bao lâu. Đánh đổi khi tăng độ trễ cho phép của watermark là gì?
9. `s_96121e86674c79a0` · `processing` · mức3 · Dashboard realtime hiển thị consumer lag tăng đều suốt buổi sáng. Nguyên nhân nào sau đây có thể dẫn tới lag tăng? (chọn nhiều)
10. `s_df9373e1184b05c8` · `processing` · mức3 · Cần tính lại 6 tháng lịch sử sau khi sửa logic, nhưng topic Kafka chỉ giữ 7 ngày. Hướng nào khả thi?

### B4-GOV

1. `s_92a94bf3181093dc` · `governance-security` · mức1 · Analyst cần thấy cột email nhưng chỉ dạng che (a***@x.com), còn nhóm CRM thấy đầy đủ. Giải pháp phù hợp?
2. `s_8070623619278425` · `governance-security` · mức2 · Mỗi quản lý vùng chỉ được thấy đơn hàng của vùng mình trên cùng một bảng. Cơ chế nào phù hợp?
3. `s_2c9699b3f1652565` · `governance-security` · mức2 · Bạn băm SĐT bằng SHA-256 không salt rồi coi như đã ẩn danh. Rủi ro chính?
4. `s_bee12efd826c8ba7` · `governance-security` · mức2 · Job ETL cần ghi vào schema staging của nó. Cách cấp quyền theo least privilege?
5. `s_3cc2d8f01d4b3a2a` · `governance-security` · mức2 · Đội muốn mọi cột gắn tag pii tự động bị che với người ngoài nhóm Privacy mà không cấu hình từng bảng. Cách làm?
6. `s_cbb21dda0350269e` · `governance-security` · mức3 · Vì sao envelope encryption được dùng rộng rãi với KMS?
7. `s_a39434c38a83868c` · `governance-security` · mức3 · Người dùng yêu cầu xoá dữ liệu cá nhân nhưng dữ liệu nằm trong nhiều bản sao và backup. Kỹ thuật nào giúp làm dữ liệu không còn đọc được?
8. `s_a9d63378a9e7954c` · `governance-security` · mức3 · Pseudonymization khác anonymization ở điểm nào?
9. `s_5a7c69037a4ec678` · `governance-security` · mức3 · Những trường nào có thể là quasi-identifier (định danh gián tiếp)? (chọn nhiều)
10. `s_6d3bb629d08c9dd1` · `governance-security` · mức3 · Bậc 4: Owner không có mapping thấy bốn dòng trước FORCE RLS. Sau FORCE, owner/superuser/BYPASSRLS thấy bao nhiêu trong lab?

### B4-GATE

1. `s_208ac24f0deefc7a` · `processing` · mức1 · Pipeline ingest JSON từ đối tác, khoảng 0,1% bản ghi bị lỗi định dạng làm cả job thất bại mỗi ngày. Cách thiết kế tốt hơn?
2. `s_e673d19a1c081c2f` · `processing` · mức2 · Cần gom các click của một người dùng thành 'phiên', phiên kết thúc khi người dùng không hoạt động quá 30 phút. Loại window phù hợp?
3. `s_3183b605c6b0d316` · `processing` · mức2 · Đặc điểm cốt lõi của kiến trúc Kappa so với Lambda là gì?
4. `s_ad75e59ac6098487` · `processing` · mức2 · Những cách nào giúp một job batch theo ngày trở nên idempotent? (chọn tất cả)
5. `s_65f499996c47f062` · `processing` · mức2 · Một topic Kafka có 6 partition và một consumer group có 10 consumer. Có bao nhiêu consumer thực sự nhận dữ liệu?
6. `s_ae02885477b2c411` · `processing` · mức3 · Bậc 4: Spark append window một phút, watermark hai phút. Event 00:20:10 đã xử lý nhưng không có event mới hơn. Vì sao window 00:20 chưa được phát?
7. `s_17d3b9ba9c0de0e0` · `processing` · mức3 · Bậc 4: Lab Spark đọc B3 current orders ra EU 16000/APAC 3000. Thay input bằng mart line B2 cũ vẫn cho plan hợp lệ. Bằng chứng nào bắt sai dữ liệu?
8. `s_6557a5da3546856b` · `processing` · mức3 · Bậc 4: Một người dùng phát hàng triệu event. Đếm event rồi thêm Laplace noise với sensitivity=1 có chứng minh user-level DP không?
9. `s_77f13c76fa522b68` · `processing` · mức3 · Bậc 4: Plan broadcast fixture ba dòng nhanh, nhưng dimension production vượt RAM executor. Quyết định hợp lý?
10. `s_a50038eb4f9e267c` · `processing` · mức3 · Bậc 4: Một late order bị bỏ khỏi window đã chốt. Nghiệp vụ cần số cuối cùng đủ mọi đơn và vẫn giữ raw. Cách khôi phục?
11. `s_478b689df09229ad` · `governance-security` · mức1 · Một access key AWS bị commit lên repo công khai 10 phút rồi xoá commit. Hành động đúng?
12. `s_d3efc385a7e9a66c` · `governance-security` · mức2 · Trong data mesh, "federated computational governance" nghĩa là gì?
13. `s_cc4f44e6b8b8f18e` · `governance-security` · mức2 · Bậc 4: Maria được grant bốn cột business nhưng không grant email. PostgreSQL SELECT * xảy ra gì?
14. `s_a25f10e39729d3a1` · `governance-security` · mức2 · Bậc 4: Role chưa có mapping vùng nhưng được SELECT các cột business; policy IN dùng mapping theo current_user. Kết quả đúng?
15. `s_8aa9035c7618bf29` · `governance-security` · mức2 · Bậc 4: SQL SUM(source)-SUM(target) là NULL trên bảng rỗng. Check chỉ tìm difference <> 0 sẽ thế nào?
16. `s_7df1a4af6d6ba9a8` · `governance-security` · mức3 · Bậc 4: Admin kết nối rồi SET ROLE maria; SET ROLE owner sau đó thành công. Có chứng minh Maria tự nâng quyền được không?
17. `s_bbbe8a21c8b0f11c` · `governance-security` · mức3 · Bậc 4: Sau DELETE C001, current Iceberg còn hai dòng nhưng snapshot trước vẫn bốn và file cũ đọc được. Kết luận?
18. `s_5b1bda3d5e74fcdd` · `governance-security` · mức3 · Bậc 4: Muốn dọn orphan ngay lập tức để xóa PII trong khi writer đang ghi file chưa commit. Rủi ro chính?
19. `s_789e5a4206a51ffa` · `governance-security` · mức3 · Bậc 4: Bucket policy chỉ Deny khi encryption header khác aws:kms. Có chứng minh dùng đúng CMK dự án không?
20. `s_96a247aac1b5bd72` · `governance-security` · mức3 · Bậc 4: KMS audit chỉ có một unwrap DEK nhưng ứng dụng đọc nhiều lần từ cache DEK. Điều gì đúng?

## Bậc 5 — form serving/eval

30 câu mới,3/12/15(10%/40%/50%),mỗi domainSQL/processing/governance-security có10câu1/4/5. B5-SERVE10câu1/4/5, B5-GATE20câu2/8/10, không trùngID. Mốc project ngay trước checkpoint cuối chapter; checkpoint chốt checklist và kết quả mốc. Không dùng whole-domain random như form bậc.

### B5-SERVE

1. `s_3ee9c84ec36cca53` · `governance-security` · mức1 · Bậc 5: Actor của request serving phải lấy từ đâu?
2. `s_a480f16b3b91f14b` · `processing` · mức2 · Bậc 5: Baseline B5 nhận object metric/date và không gọi LLM. 24/24 case đạt chứng minh điều gì?
3. `s_de33ce88932d420f` · `governance-security` · mức2 · Bậc 5: Citation trỏ đúng tài liệu nhưng không hỗ trợ claim trong câu trả lời. Có đạt citation correctness không?
4. `s_55c9fe1d025ee4d4` · `governance-security` · mức2 · Bậc 5: Cùng metric/kỳ nhưng Maria EU và Tuấn APAC. Cache key thiếu scope có nguy cơ gì?
5. `s_39fe52d7b56bc550` · `sql` · mức2 · Bậc 5: Không có order paid trong kỳ. AVG(amount_cents) của registry B5 cho gì?
6. `s_d06d56988429bfdf` · `governance-security` · mức3 · Bậc 5: AI trích invoice đúng schema nhưng quote không khớp số tiền và giao dịch tác động cao. Hành vi?
7. `s_91845297b1368a8b` · `governance-security` · mức3 · Bậc 5: Cache key đã có policy_version nhưng worker vẫn dùng bản quyền trước khi bị thu hồi. Có an toàn chắc chắn không?
8. `s_807a3daea8416359` · `processing` · mức3 · Bậc 5: Chi phí giả định20request, mỗi1000input@1USD/triệu và200output@4USD/triệu là bao nhiêu, chưa retry?
9. `s_5b3664e60f0225c3` · `governance-security` · mức3 · Bậc 5: Corpus RAG đã xóa source ở kho tài liệu nhưng index/cache còn chunk cũ. Điều kiện release đúng?
10. `s_5d437bc33f829d4d` · `processing` · mức3 · Bậc 5: Có24latency đã sắp tăng. p95 nearest-rank lấy phần tử thứ mấy theo đánh số1?

### B5-GATE

1. `s_667ce4f78072f94b` · `sql` · mức1 · Bậc 5: Metric paid_orders đo gì trong lab?
2. `s_4e171102d612438f` · `processing` · mức1 · Bậc 5: Trace span có duration_ms dùng để làm gì?
3. `s_6d888fa83c7d998a` · `governance-security` · mức2 · Bậc 5: Maria bị thu hồi hết regions. Request cache cũ nên xử lý thế nào?
4. `s_47af2af8a421e9dd` · `sql` · mức2 · Bậc 5: Model đề xuất metric profit chưa có registry. Server nên làm gì?
5. `s_823f26c2bb1799a9` · `processing` · mức2 · Bậc 5: Một generator Python chứa bước list(all_rows). Có còn bảo đảm bộ nhớ hằng số không?
6. `s_d2c7747c2475ad03` · `sql` · mức2 · Bậc 5: Một khách có hai đơn paid trong cùng kỳ. paid_orders và active_customers lần lượt tăng bao nhiêu?
7. `s_82a6c659dfd2ac68` · `governance-security` · mức2 · Bậc 5: Một regex canary fake email/key vượt test. Tuyên bố nào đúng phạm vi?
8. `s_8b7f59812e7c1914` · `sql` · mức2 · Bậc 5: Request end=2026-01-03 với interval nửa mở sẽ gồm event nào?
9. `s_ae01f1ae8458e187` · `processing` · mức2 · Bậc 5: Trace hiện lưu ID/span/duration/outcome. Muốn debug raw question có PII thì làm gì?
10. `s_f784d27474950b47` · `processing` · mức2 · Bậc 5: Tài liệu HR có keyword paid_revenue rất khớp câu hỏi của Maria. Khi nào lọc quyền?
11. `s_2bced3e22d5462e9` · `sql` · mức3 · Bậc 5: EU paid16000/2order, APAC3000/1order. AOV toàn bộ là công thức nào?
12. `s_6eb1ade627ea7f14` · `governance-security` · mức3 · Bậc 5: Metric service trả đúng nhưng một BI connector dùng service account rộng và không có user context. Cần kiểm gì?
13. `s_d1f69b661ca7ecc6` · `governance-security` · mức3 · Bậc 5: Model đề nghị rerun job production khi tìm được runbook. Tool policy chỉ cho đọc/soạn chẩn đoán. Cần làm gì?
14. `s_22528334e49fd001` · `processing` · mức3 · Bậc 5: Một LLM judge cho điểm cao nhưng khách bị lộ tài liệu ngoài quyền. Có được bù bằng điểm chất lượng không?
15. `s_66f8d56e86cf492f` · `sql` · mức3 · Bậc 5: Một SELECT COUNT trên Cartesian product khổng lồ có LIMIT100 ở cuối. Tại sao vẫn cần work limit?
16. `s_df1c9de453ca9d0e` · `sql` · mức3 · Bậc 5: Một SQL đúng trên dataset nhỏ vô tình cho cùng kết quả với query sai join. Bổ sung eval nào tốt?
17. `s_78665ba3e75b31db` · `processing` · mức3 · Bậc 5: Provider call0/token billed0 trong lab, nhưng Python dùng CPU máy cá nhân. Báo cáo nào đúng?
18. `s_ebd380b3ea012c06` · `sql` · mức3 · Bậc 5: SQL sinh hợp lệ trả paid20500 thay vì19000 do gồm refunded. Eval chỉ kiểm execution success sẽ bỏ qua gì?
19. `s_496397fd399daacd` · `sql` · mức3 · Bậc 5: Service compiler chỉ chèn expression từ registry, ngày dùng bind parameters. Điều nào vẫn cần kiểm?
20. `s_eeb09f0743f83e3f` · `processing` · mức3 · Bậc 5: Đổi embedding/corpus rồi chỉ chạy lại accuracy SQL là đủ cho release không?
