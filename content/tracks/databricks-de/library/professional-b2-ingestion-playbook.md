---
title: B2 Professional — hợp đồng ingest, replay và đối soát
summary: Thiết kế landing contract, chọn cơ chế đọc file, xử lý schema drift, checkpoint, discovery, provenance và nghiệm thu một luồng ingest có thể phát lại.
category: Data Ingestion and Loading
level: intermediate
minutes: 25
order: 99
tags: [ingestion, auto loader, replay, schema evolution, provenance]
concepts: [data/object-storage, data/idempotency, data/data-quality]
---

# B2 Professional — hợp đồng ingest, replay và đối soát

## 1. Bắt đầu bằng hợp đồng nguồn

Đừng bắt đầu bằng câu hỏi “dùng Auto Loader hay COPY INTO?”. Trước hết ghi rõ producer xuất bản dữ liệu như thế nào:

| Trường trong hợp đồng | Ví dụ | Câu hỏi vận hành |
|---|---|---|
| Danh tính input | `orders/date=2026-12-06/part-001-v3.json` | Mỗi phiên bản có object key riêng không? |
| Quy tắc hoàn tất | producer upload xong mới thêm vào manifest | Consumer làm sao biết file đã ghi xong? |
| Schema/version | `order-v3`, JSON UTF-8 | Thêm/đổi trường được thông báo bằng cách nào? |
| Partition và thời gian | `date=...`, event time | File tới trễ được giữ và đối soát bao lâu? |
| Replay | manifest, checksum và source revision | Có tái tạo được cùng một input không? |
| Quyền | job đọc landing, ghi raw/checkpoint riêng | Ai có thể đọc, ghi, xóa hoặc thay object? |

Ưu tiên object bất biến có tên phiên bản. Nếu producer ghi đè cùng một path, file discovery không phải changelog đầy đủ: một số phiên bản trung gian có thể không còn quan sát được. Khi mỗi lần sửa đều có ý nghĩa, yêu cầu producer xuất revision mới hoặc một change feed bền vững.

Ví dụ manifest:

```json
{
  "batch_id": "orders-2026-12-06-01",
  "objects": [
    {"path": "orders/date=2026-12-06/part-001-v1.json", "sha256": "...", "records": 14},
    {"path": "orders/date=2026-12-06/part-002-v1.json", "sha256": "...", "records": 14}
  ]
}
```

Đây là ví dụ contract, không phải manifest format bắt buộc của Databricks. Mục tiêu là có thể đối chiếu object dự kiến với object đã nhìn thấy và batch đã ghi.

## 2. Chọn pattern theo state và workload

| Cách đọc | Phù hợp khi | State cần quản lý |
|---|---|---|
| Auto Loader (`cloudFiles`) | Nguồn object storage tăng dần, nhiều file mới, cần discovery/schema tracking | Checkpoint của query; schema location theo schema strategy |
| `COPY INTO` | SQL load file lặp lại, load state và pattern nguồn rõ | Load history/state của target và quy tắc force/reprocess |
| `read_files` hoặc batch reader | Truy vấn file trực tiếp, backfill có kiểm soát, hoặc tạo kết quả theo lệnh | Lịch chạy và trạng thái incremental do pipeline tự thiết kế |
| Streaming table/Lakeflow | Muốn khai báo pipeline table và dựa vào runtime quản lý | Pipeline state/config theo loại resource đã chọn |

Không có ngưỡng số file phổ quát để chuyển công cụ. Đo discovery, parse, transform, sink, backlog, chi phí và yêu cầu latency trên đúng cloud/runtime. Một query đọc toàn thư mục không tự trở thành incremental chỉ vì target là Delta.

Với `availableNow`, query xử lý dữ liệu hiện có qua một hoặc nhiều micro-batch rồi dừng. Nó thường hợp lịch chạy theo giờ/ngày, nhưng vẫn cần checkpoint bền để lần sau tiếp tục đúng tiến độ. `processingTime` giữ query hoạt động theo nhịp trigger; so sánh cả SLA lẫn compute, không chỉ số batch.

## 3. Tách schema nguồn khỏi schema bảng đích

Có ít nhất ba lớp quyết định:

1. **Parser**: bytes trong file tạo thành cột/record thế nào? JSON malformed và CSV quoting là vấn đề đọc file.
2. **Source schema**: Auto Loader suy luận hoặc tiến hóa schema ra sao? `schemaLocation` lưu schema đã theo dõi; `schemaEvolutionMode` điều khiển phản ứng với trường mới.
3. **Target schema**: Delta table cho phép ghi các trường mới hay không? Tùy API, setting để tiến hóa target có thể tách biệt với schema reader.

`checkpointLocation` là state tiến độ và state query; `schemaLocation` là nơi lưu schema Auto Loader. Đừng dùng chung path hoặc coi một path là bản sao của path kia. Mỗi query độc lập cần state riêng và bền.

Ví dụ field `amount` được đọc là `DOUBLE`, nhưng record sau chứa chuỗi `"N/A"`. Đây là type mismatch; cách xử lý phụ thuộc mode, parser và schema. Nó không đồng nghĩa JSON hỏng cú pháp, và `_rescued_data` không tự động tạo dead-letter table. Một field mới `currency` cũng không tự được kiểm duyệt để đưa vào mô hình nghiệp vụ. Hãy quyết định field nào được promote, giá trị nào quarantine, ai duyệt schema và cách giữ raw input.

Với COPY INTO, phân biệt lựa chọn parse như `FORMAT_OPTIONS` với schema evolution cho bảng Delta như `COPY_OPTIONS ('mergeSchema'='true')`. `force = true` yêu cầu đọc lại file, không phải switch để tiến hóa schema hoặc merge business key.

## 4. Replay: ba loại identity

Giữ riêng ba khái niệm:

- **File identity**: path/version/checksum; dùng để nhận diện cùng input file.
- **Record identity**: vị trí record trong file hoặc event ID; dùng để truy về source.
- **Business identity**: ví dụ `order_id`; dùng để phát hiện nghiệp vụ trùng hoặc sửa.

Checkpoint và COPY INTO load state hỗ trợ nhận diện tiến độ/file theo semantics của chúng. Chúng không khẳng định rằng `order_id=O-17` không nằm đồng thời trong hai file. Nếu producer phát lại cùng order ở path mới, raw vẫn nên giữ dấu vết cả hai; lớp sau áp dụng quy tắc duplicate hoặc correction có audit.

Reset checkpoint, đổi sang path rỗng, `COPY_OPTIONS ('force'='true')`, full refresh hoặc overwrite nguồn đều có thể tạo replay. Trước mỗi thao tác, lưu run ID, source manifest, version/checksum, số file/record, target version và kế hoạch reconcile. Không xóa checkpoint theo TTL khi query còn hoạt động. Muốn rebootstrap thì dùng test/staging hoặc target cô lập, so count và business totals, rồi mới cut over.

Với stream file lớn, `cloudFiles.maxFileAge` có thể giới hạn state tracking, nhưng cấu hình quá ngắn có thể khiến file cũ chưa xử lý bị bỏ qua hoặc file đã xử lý được xem lại sau khi state hết hạn. Đây là lựa chọn đánh đổi chi phí state với completeness/replay; không chọn theo TTL lưu source. Tài liệu Databricks khuyến nghị thận trọng (ví dụ khoảng 90 ngày) và cần tính theo khoảng downtime/backfill thực tế.

External side effect trong `foreachBatch` (HTTP, email, queue) cần idempotency key hoặc transactional coordination. Checkpoint không thể tự rollback một API ngoài đã nhận request.

Auto Loader `cloudFiles.cleanSource` có thể MOVE/DELETE input sau khi xử lý để giảm file tồn và chi phí listing, nhưng feature có yêu cầu Databricks Runtime (tài liệu hiện hành: 16.4 LTS trở lên). Trước khi bật, kiểm tra nhiều consumer, retention/audit, quyền xóa/di chuyển và recovery. Đặc biệt, callback `foreachBatch` trả thành công có thể đánh dấu file đủ điều kiện cleanup ngay cả khi logic ứng dụng chỉ xử lý một phần input; không dùng cleanup như cơ chế dedup hoặc thay retention contract.

## 5. Discovery và throughput

Directory listing tìm file bằng cách quét storage. Event-based discovery có thể giảm listing thường xuyên nếu cloud, workspace, runtime, quyền và resource được hỗ trợ. Tuy vậy initial scan, fallback hoặc periodic reconciliation vẫn có thể xuất hiện tùy mode; không hứa “không bao giờ list” nếu tài liệu triển khai không xác nhận.

Với managed file events, lần chạy đầu luôn full-list để đồng bộ event cache, kể cả khi `cloudFiles.includeExistingFiles=false`; cờ này quyết định có ingest file cũ hơn thời điểm bắt đầu hay không. Stream nên chạy ít nhất mỗi bảy ngày để giữ read position incremental; stream mới, migration hoặc read position invalid cũng có thể cần full listing. Managed service tự reconciliation định kỳ; `cloudFiles.backfillInterval` dành cho directory-listing/classic file-notification mode, không bật cùng managed file events.

`cloudFiles.maxFilesPerTrigger` điều chỉnh số file đầu vào tối đa theo trigger. Nó không giới hạn chính xác bytes, rows, thời gian xử lý hay compute. Khi backlog tăng, phân rã số đo:

```text
discovery delay → files discovered → bytes/records parsed → transform time
                → sink commit → backlog remaining
```

Nếu discovery chậm, tăng files-per-trigger không sửa nguyên nhân. Nếu sink chậm, discovery nhanh hơn có thể chỉ dồn backlog vào state. Đo theo cùng scale/schema và báo cả p50/p95 hoặc run-to-run range khi có đủ lượt.

`cloudFiles.maxBytesPerTrigger` là soft limit: một batch có thể vượt số byte đặt ra. Khi đặt đồng thời với giới hạn file, Auto Loader xử lý tới khi chạm một trong hai giới hạn. `cloudFiles.backfillInterval` kích hoạt full directory listing nền để tìm file notification bị lỡ; chỉ file chưa có trong checkpoint mới được ingest, nhưng lần listing vẫn tốn chi phí theo kích thước thư mục.

## 6. Provenance và reconciliation

Lưu các trường tối thiểu có ích cho việc điều tra: batch/run ID, source path/version, ingestion time, schema/parser version, raw checksum (nếu contract cho phép), target commit/version và trạng thái xử lý. Auto Loader có metadata file; nếu chỉ cần path thì project `_metadata.file_path AS source_file`. Không dùng metadata path làm business key; kiểm tra tên reserved và khả năng trùng cột trước khi tạo contract lâu dài.

Mỗi batch cần cân bằng:

```text
records in raw = clean + duplicate + quarantine + explicitly excluded
```

Đối chiếu số file trong manifest với discovered/processed/pending/failed. Một metric không thu thập được là **unknown**, không phải 0. File rỗng, malformed, thiếu quyền và tới trễ phải có trạng thái khác nhau để người vận hành biết hành động tiếp theo.

## 7. Thực hành dự án B2

Tạo hai file bất biến có tổng 28 record order: 24 business key hợp lệ duy nhất, hai record lặp business key nhưng nằm ở input riêng, và hai record lỗi/thiếu trường. Thêm sáu change event riêng để B3 xử lý. Mục tiêu B2 là ghi raw có provenance và phân loại; chưa giải quyết latest state/correction của B3.

Chạy cùng manifest hai lần. Kết quả mong đợi: 28 raw file-record identity, 24 unique valid, 2 duplicate, 2 invalid/quarantine và đủ 6 change events. Mỗi raw row phải trỏ về path và record number. Lần chạy thứ hai không được nhân 28 thành 56; raw count phải bằng tổng các nhóm phân loại. Lưu checksum và output để có thể lặp lại.

Fixture SQLite đi kèm chỉ kiểm logic tham chiếu cục bộ. Nó không chạy Auto Loader, Delta transaction, object storage notification, Unity Catalog permission hay Databricks Runtime. Ghi phần nào đã được kiểm trong fixture và phần nào chỉ cần nghiệm thu khi có môi trường Databricks.

## Nguồn Databricks

- [Auto Loader](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader)
- [Auto Loader options](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/options)
- [Schema inference and evolution](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
- [Production considerations](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/production)
- [Spark API options reference](https://docs.databricks.com/aws/en/spark/api-options)
- [File events](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-events-explained)
- [File metadata](https://docs.databricks.com/aws/en/ingestion/file-metadata-column)
- [COPY INTO](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into)
- [COPY INTO schema evolution](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/examples)
- [Structured Streaming checkpoints](https://docs.databricks.com/aws/en/structured-streaming/checkpoints)

## When not to use this approach

Do not apply incremental file discovery to input whose identity, replay boundary, or lifecycle cannot be established. For a bounded one-time load, a manifest-driven batch may be safer; do not claim replay safety until the same manifest has been run twice.
