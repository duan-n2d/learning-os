---
title: Performance tuning cho Fabric và semantic model
summary: V-Order, OPTIMIZE, VACUUM, bảo trì Delta cho Direct Lake, tối ưu DAX, query plan, Performance Analyzer, DAX Studio, query insights.
category: Semantic models
level: advanced
minutes: 10
order: 6
tags: [performance, v-order, optimize, direct lake, dax studio]
---

# Performance tuning

Hiệu năng trong Fabric gồm ba tầng: **dữ liệu Delta**, **semantic model/DAX** và **truy vấn/pipeline**. Đề thi hỏi nhiều về Direct Lake và tối ưu bảng Delta, DAX và model.

## Tầng 1: bảng Delta

| Kỹ thuật | Tác dụng | Lưu ý |
| --- | --- | --- |
| `OPTIMIZE` | Gộp file nhỏ thành file lớn (compaction) | Chạy định kỳ; có thể kèm `VORDER` |
| V-Order | Sắp xếp/nén tối ưu cho đọc ở engine Fabric (VertiPaq, SQL, Spark); vẫn là Parquet chuẩn | Ghi tốn hơn một chút; khuyến nghị cho bảng phục vụ Direct Lake |
| `VACUUM` | Xóa file cũ không còn được tham chiếu, quá retention | Mặc định 7 ngày (168 giờ); sau đó mất time travel cũ |
| Optimize write | Spark gộp dữ liệu trước khi ghi để tạo file lớn | Giảm small files |
| Partitioning | Chia theo cột cardinality thấp (ngày/tháng) cho bảng lớn | Quá nhiều partition tạo nhiều file nhỏ |

```python
spark.sql("OPTIMIZE gold.fact_sales VORDER")
spark.sql("VACUUM gold.fact_sales RETAIN 168 HOURS")
spark.conf.set("spark.microsoft.delta.optimizeWrite.enabled", "true")
```

Có thể chạy OPTIMIZE và VACUUM từ giao diện **Table maintenance** của lakehouse, từ notebook hoặc pipeline. Nhiều file nhỏ làm chậm đọc và dễ vượt guardrail của Direct Lake. Xem [PySpark essentials](/library/dp600/pyspark-essentials).

## Tầng 2: Direct Lake

Fallback (Direct Lake on SQL endpoint) làm truy vấn chậm vì chạy DirectQuery. Nguyên nhân:

- Nguồn là SQL view hoặc có SQL granular security (RLS/CLS).
- Vượt guardrails của SKU (số file Parquet, row group, số dòng, kích thước model).
- Bảng chưa processed.

Cách xử lý: materialize view thành bảng Delta, tối ưu Delta (OPTIMIZE, V-Order), cân nhắc **Direct Lake on OneLake** (không fallback, nhưng vượt guardrail thì refresh lỗi), hoặc nâng SKU khi cần. Dùng `DirectLakeOnly` để phát hiện sớm vấn đề trong môi trường test. Bộ nhớ vượt giới hạn SKU gây paging và chậm hơn. Chi tiết ở [Storage modes và Direct Lake](/library/dp600/semantic-storage-modes-direct-lake).

Cột được nạp vào bộ nhớ lần đầu truy vấn (cold) rồi giữ (warm); giảm số cột và cardinality giúp nạp nhanh hơn.

## Tầng 3: semantic model và DAX

- Star schema, dimension phẳng, quan hệ one-to-many, tránh Both ([Thiết kế star schema](/library/dp600/star-schema-design)).
- Giảm cardinality cột; bỏ cột không dùng; tắt auto date/time; tránh calculated column lớn.
- Aggregations và incremental refresh cho model lớn ([Incremental refresh và aggregations](/library/dp600/incremental-refresh-aggregations)).
- DAX: dùng biến, boolean filter thay `FILTER(bảng)`, tránh iterator lồng nhau, dùng `DIVIDE` ([DAX filter context và CALCULATE](/library/dp600/dax-filter-context-calculate)).

Mẫu viết lại:

```dax
-- Chậm: FILTER duyệt cả bảng fact
Red Slow = CALCULATE ( [Revenue], FILTER ( Sales, RELATED ( 'Product'[Color] ) = "Red" ) )
-- Nhanh: filter cột
Red Fast = CALCULATE ( [Revenue], 'Product'[Color] = "Red" )
```

## Công cụ chẩn đoán

| Công cụ | Dùng để |
| --- | --- |
| Performance Analyzer (Desktop) | Thời gian từng visual: DAX query, visual display, other |
| DAX Studio | Chạy DAX, xem query plan, Server Timings (Formula Engine vs Storage Engine), VertiPaq Analyzer |
| DAX query view | Chạy/ thử DAX trong Desktop và web |
| Query insights (Warehouse) | `queryinsights.exec_requests_history`, `long_running_queries`, `frequently_run_queries` |
| Monitoring hub, Spark monitoring | Lịch sử chạy và chi tiết job |

**Storage Engine** (đa luồng) quét dữ liệu nhanh; **Formula Engine** (đơn luồng) xử lý logic phức tạp. Nếu Server Timings cho thấy FE chiếm phần lớn thời gian và nhiều iterator lồng nhau, hãy đơn giản hóa biểu thức.

## Dataflow, pipeline và Spark

- Dataflow Gen2: giữ query folding, lọc sớm, dùng staging và Fast Copy, incremental refresh.
- Pipeline: dùng Copy activity cho khối lượng lớn, chạy song song bằng ForEach.
- Spark: broadcast join cho bảng nhỏ, lọc sớm, tránh `toPandas()` trên dữ liệu lớn.

Xem [Dataflows, pipelines và notebooks](/library/dp600/dataflows-pipelines-notebooks) và [Monitoring và capacity](/library/dp600/monitoring-capacity).

## Sai lầm thường gặp

1. Chạy VACUUM với retention quá ngắn trên bảng đang có reader hoặc cần time travel.
2. Nghĩ V-Order làm file không đọc được bằng engine khác (vẫn là Parquet chuẩn).
3. Sửa DAX mà không đo trước.
4. Nghĩ fallback là lỗi cấu hình ngẫu nhiên, thay vì tín hiệu về view, RLS hoặc guardrail.

## Mẹo làm bài

Kịch bản "Direct Lake chậm đột ngột" thường là fallback hoặc nhiều file nhỏ; câu trả lời hợp lý nhất thường là OPTIMIZE/V-Order hoặc thay view bằng bảng. "Visual chậm" thì Performance Analyzer rồi DAX Studio. "Model Import quá lớn" thì giảm cardinality, bỏ cột, aggregations.
