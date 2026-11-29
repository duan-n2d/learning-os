---
title: Kỳ thi Databricks DE Associate và cách ôn tập
summary: Cấu trúc đề, bảy domain chính thức, kế hoạch ôn 4 tuần và những bẫy thường gặp khi làm câu hỏi tình huống.
category: Chiến lược
level: beginner
minutes: 8
order: 1
tags: [exam, kế hoạch ôn, domain]
---

# Kỳ thi Databricks Data Engineer Associate

## Kỳ thi kiểm tra điều gì

Chứng chỉ Data Engineer Associate kiểm tra khả năng làm các việc cơ bản của một data engineer trên Databricks Data Intelligence Platform: nạp dữ liệu, biến đổi bằng Spark SQL hoặc PySpark, quản lý bảng Delta, chạy pipeline theo lịch và quản trị dữ liệu bằng Unity Catalog. Đề là trắc nghiệm gồm 45 câu tính điểm (có thể kèm thêm câu không tính điểm) trong 90 phút, lệ phí 200 USD, thi có giám sát và không được dùng tài liệu; chứng chỉ có hiệu lực 2 năm. Hãy đối chiếu số câu, thời gian và trọng số domain với [exam guide chính thức](https://www.databricks.com/learn/certification/data-engineer-associate) trước khi thi, vì Databricks cập nhật đề cương theo từng năm.

Exam guide chính thức hiện chia thành bảy domain: Databricks Intelligence Platform (6%), Data Ingestion and Loading (21%), Data Transformation and Modeling (22%), Working with Lakeflow Jobs (16%), Implementing CI/CD (10%), Troubleshooting, Monitoring, and Optimization (10%), Governance and Security (15%). Blueprint trong app dùng đúng bảy domain này, với trọng số lấy từ exam guide chính thức:

| Domain | Trọng số | Nội dung chính |
|---|---|---|
| Databricks Intelligence Platform | 6% | Lakehouse, compute, serverless, Photon, kiến trúc |
| Data Ingestion and Loading | 21% | Auto Loader, COPY INTO, read_files, streaming source, schema |
| Data Transformation and Modeling | 22% | Spark SQL, PySpark, Delta, MERGE, medallion, CDC |
| Working with Lakeflow Jobs | 16% | Jobs, task, schedule, repair run, Lakeflow pipelines |
| Implementing CI/CD | 10% | Asset Bundles, Git folders, Databricks CLI, kiểm thử |
| Troubleshooting, Monitoring, and Optimization | 10% | Spark UI, OPTIMIZE/VACUUM, hiệu năng, chẩn đoán lỗi job |
| Governance and Security | 15% | Unity Catalog, quyền, lineage, Delta Sharing |

Theo exam guide chính thức, hai domain chiếm nhiều điểm nhất là ingestion và transformation, nên đừng dành quá nhiều thời gian cho phần platform thuần lý thuyết.

## Kế hoạch ôn 4 tuần

**Tuần 1 - nền tảng và Delta.** Đọc bài [Delta Lake essentials](/library/databricks-de/delta-lake-essentials), tự tạo bảng, chạy `DESCRIBE HISTORY`, time travel, `OPTIMIZE`, `VACUUM`. Ôn deck "Delta Lake chuyên sâu".

**Tuần 2 - ingestion và pipeline.** Làm Auto Loader với một thư mục JSON tự tạo, thử đổi schema giữa chừng để thấy `_rescued_data`. Đọc [Auto Loader và COPY INTO](/library/databricks-de/auto-loader-and-copy-into) và [Lakeflow Declarative Pipelines](/library/databricks-de/lakeflow-declarative-pipelines).

**Tuần 3 - processing và governance.** Luyện join, window function, higher-order function ([Spark SQL cheat sheet](/library/databricks-de/spark-sql-cheat-sheet)). Thực hành `GRANT`, volume, row filter ([Unity Catalog essentials](/library/databricks-de/unity-catalog-essentials)).

**Tuần 4 - production và thi thử.** Tạo job nhiều task, thử repair run, deploy một bundle nhỏ. Làm bài thi thử trong app ít nhất hai lần và xem lại mọi câu sai.

## Cách đọc câu hỏi tình huống

Đề thường mô tả một tình huống ngắn rồi hỏi "cách tốt nhất" hoặc "bước tiếp theo". Một số thói quen giúp tăng điểm:

1. **Tìm từ khoá ràng buộc**: "incremental", "without managing infrastructure", "minimum privileges", "exactly once". Mỗi từ khoá thu hẹp đáp án.
2. **Ưu tiên giải pháp native**. Nếu có tính năng sẵn của Databricks (predictive optimization, Auto Loader, repair run) thì đó thường đúng hơn một script tự viết.
3. **Loại đáp án nguy hiểm**: xoá checkpoint, `VACUUM RETAIN 0 HOURS`, cấp `ALL PRIVILEGES` cho mọi người hiếm khi là đáp án đúng.
4. **Phân biệt cặp khái niệm hay nhầm**: managed và external table, streaming table và materialized view, `EXPECT` và `ON VIOLATION FAIL UPDATE`, repair run và retry.

## Những chủ đề hay bị bỏ sót

- Cú pháp chính xác của `MERGE INTO`, `COPY INTO`, `CREATE STREAMING TABLE`.
- Quyền tối thiểu để query một bảng: `USE CATALOG`, `USE SCHEMA` và `SELECT`.
- Mặc định quan trọng: retention của `VACUUM` là 7 ngày, `max concurrent runs` của job là 1.
- Khác biệt giữa `trigger(availableNow=True)` và chạy streaming liên tục.

```sql
-- Ví dụ tự kiểm tra: viết lại từ trí nhớ
MERGE INTO main.silver.customers t
USING updates s ON t.id = s.id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```

## Quản lý thời gian

Với 90 phút cho 45 câu, bạn có chừng hai phút mỗi câu. Đi qua toàn bộ đề một lượt, đánh dấu những câu chưa chắc rồi quay lại. Không bỏ trống câu nào vì thường không bị trừ điểm khi sai. Dùng app để luyện đúng nhịp này: bật chế độ thi thử có đếm giờ, sau đó dùng tính năng ôn lại thẻ để củng cố phần sai.

## Lỗi ôn tập thường gặp

- Chỉ đọc tài liệu mà không chạy code. Đề tình huống đòi hỏi bạn "thấy" lỗi hoặc kết quả, và điều đó chỉ đến từ thực hành.
- Học thuộc đáp án của đề cũ. Đề mới đổi bối cảnh nên cần hiểu nguyên lý.
- Bỏ qua phần governance vì nghĩ nó dễ; trong thực tế câu hỏi về quyền thường có nhiều bẫy về inheritance và USE CATALOG.

Hãy dùng workspace miễn phí hoặc trial để thực hành, và ghi vào sổ tay mọi lệnh bạn phải tra lại: đó chính là danh sách ôn tập cá nhân hiệu quả nhất.
