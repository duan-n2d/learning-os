---
title: 'Bậc 2 — Đọc file thật, commit bảng thật và giữ snapshot cũ'
summary: Kiểm Parquet, Avro, ORC, Delta và Iceberg cục bộ mà không nhầm file format với table format.
category: Thực hành lưu trữ
level: intermediate
minutes: 18
order: 202
concepts: [data/parquet, data/delta-lake, data/iceberg]
tags: [b2, parquet, avro, orc, delta, iceberg]
---
# Đọc file thật, commit bảng thật và giữ snapshot cũ

## Một dữ liệu, nhiều cách lưu

Từ B1 lấy năm order đã kiểm, gồm amount_cents dạng int và timestamp UTC dạng
chuỗi. Học xong [mô hình fact và SCD2](/library/data-eng/b2-modeling-and-scd2-lab),
bạn biết cùng record có thể được tổ chức cho các workload khác nhau. Ở đây so
format trên dữ liệu nhỏ để hiểu semantics, không tổ chức một cuộc thi hiệu năng
giả tạo với năm dòng.

Chạy `b2_storage.py` theo README thực hành. Chương trình dùng thư mục tạm riêng,
chỉ ghi dữ liệu tự tạo ở đó, rồi dọn thư mục khi xong. Không trỏ các lệnh write,
overwrite hoặc bảo trì tới bảng thật. Bài cần các dependency engine riêng, không
thêm package vào backend hay frontend của app.

## File format: kiểm giá trị đọc lại trước

Parquet lưu theo cột; Avro theo record với schema; ORC cũng là format cột. Lab
ghi cùng năm record ra từng format rồi đọc lại và đối chiếu tập ID cùng số tiền,
không chỉ đếm dòng. CSV/JSON vẫn hữu ích ở biên nhập liệu và debug, nhưng hình
dạng text không tự lưu mọi ràng buộc về kiểu và NULL.

Parquet được ghi row group size 2 nên năm dòng tạo **3 row group** trong fixture
này. Đọc metadata cho biết ranh giới row group và các thống kê được writer ghi.
DuckDB đọc file đó, lọc paid và trả **17000**. EXPLAIN giúp xem projection/filter
của engine; không vì có predicate mà khẳng định mọi row group đã bị bỏ qua.
Phải có thống kê phù hợp và dữ liệu phân bố đủ phân biệt; với file tiny, đo bytes
và latency còn có chi phí cố định lớn.

Avro schema trong bài khai báo tên record và kiểu các field tường minh. Đọc đúng
file này không chứng minh mọi schema evolution đều tương thích; thêm trường,
đổi kiểu, default và writer/reader schema phải được kiểm theo quy tắc cụ thể.
ORC được đọc lại qua Arrow, không suy ra mọi công cụ BI đều hỗ trợ ORC tương đương.

## File không tự thành transaction bảng

Một thư mục nhiều file Parquet không tự quyết định commit nào là trạng thái bảng
hiện tại. Reader glob file có thể đọc cả file cũ và mới hoặc thấy lượt ghi dở.
Table format quản lý trạng thái qua log/metadata và giao thức commit; engine cùng
catalog phải thực hiện đúng giao thức đó. Nó không tự biến toàn bộ workflow giữa
nhiều dịch vụ thành một transaction chung.

## Delta bằng delta-rs, không mô phỏng bằng SQLite

Lab dùng `write_deltalake` tạo bảng version 0 từ năm order. Append một order mới
O099 amount 700 làm version hiện tại có **6 dòng** và paid **17700**. Đọc riêng
version 0 vẫn có **5 dòng**, paid **17000**. Nếu không tách hai version khi kiểm,
bạn có thể nhầm cập nhật bảng đã ghi đè lịch sử.

Một append có amount_cents là chuỗi không chuyển được thành số, `"not-money"`,
phải thất bại mà không tạo version mới. Probe riêng cho thấy chuỗi số `"700"` có
thể được engine ép sang int và nhận thành công. Vì vậy bảng có schema không tự
bảo đảm đã kiểm đúng kiểu nguồn; validator B1 vẫn cần thiết. Evolution có chủ
đích cũng phải được kiểm trên engine đang dùng. Lab không chạy
VACUUM phá hủy, không hạ retention về zero và không kiểm concurrent writers.

## Iceberg cần catalog và snapshot ID

PyIceberg dùng catalog SQLite cục bộ và warehouse trong thư mục tạm. Tạo namespace,
tạo bảng từ Arrow schema, append năm order và lưu snapshot ID. Append O099 tạo
snapshot kế tiếp. Đọc snapshot cũ phải giữ **5 dòng**, current **6 dòng**.

Sau đó thêm một cột chuỗi optional vào schema; record cũ đọc cột mới là NULL.
Đây là một ca evolution cụ thể, không phải chứng minh mọi rename/drop/type change
đều an toàn cho mọi consumer. Snapshot ID Iceberg không được giả là số version
0/1 giống Delta. File đơn lẻ cũng không thay cho catalog để tìm trạng thái bảng.

## Retention và giới hạn đã kiểm

Không có một mặc định bảy ngày chung cho Delta và Iceberg. Phân biệt metadata/log,
snapshot còn tham chiếu file và file đã bị xóa vật lý. Chính sách, phiên bản và
lệnh bảo trì quyết định một trạng thái cũ còn đọc được không. Time travel không
thay thế backup đã diễn tập khôi phục.

Nghiệm thu bậc 2 gồm giá trị roundtrip của ba file format, row group thực,
cast lỗi và ép kiểu Delta, snapshot cũ/current của hai table format và cột optional
Iceberg. Không có số “tăng tốc X lần”, kiểm writer đa tiến trình, cloud object
storage hay khẳng định Spark đã chạy trong bài này. Các engine và phiên bản đã
chạy được ghi trong JSON evidence để lần nâng dependency sau có thể kiểm lại.

Nguồn: [Parquet file format](https://parquet.apache.org/docs/file-format/),
[Delta-rs writing](https://delta-io.github.io/delta-rs/latest/usage/writing/),
[PyIceberg local catalog](https://py.iceberg.apache.org/).
