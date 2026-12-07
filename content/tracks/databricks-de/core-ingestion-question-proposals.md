# 14 đề sửa Delta/ingestion — chưa áp dụng

13 explanation giữ stem/ID/options/answer/type/difficulty. Processing Q6 làm rõ obsolete files đã bị xóa nên đổi stem/ID, chưa được duyệt. Giữ stem tiếng Anh hiện có của bank chứng chỉ, explanation tiếng Việt; chưa chọn lại target hoặc taxonomy.

## ingestion Q1

- Explanation đề xuất: “Auto Loader phù hợp incremental file ingestion và schema tracking với checkpoint bền, immutable file identity và Delta sink được hỗ trợ. Exactly-once ở đường này không tự dedup cùng business record trong hai file khác nhau hoặc external side effects của foreachBatch. COPY INTO vẫn có load-state idempotency nhưng vận hành/schema/scalability cần so theo workload, không một cutoff số file cố định. Đọc toàn thư mục rồi append mỗi giờ có thể nạp trùng.”

## ingestion Q2

- Explanation đề xuất: “Với cùng target/load state, source file identity không đổi và không dùng force, COPY INTO bỏ qua các file đã load nên không thêm cùng rows lần nữa. Đây là file-load idempotency, không phải business-key dedup cho payload giống nhau ở file mới. Reset/recreate state hoặc COPY_OPTIONS force có thể làm reprocess; lệnh không tự truncate target trong tình huống đề.”

## ingestion Q4

- Explanation đề xuất: “Khi không cung cấp schema và dùng default addNewColumns, Auto Loader ghi schema mới vào schemaLocation rồi báo UnknownFieldException; restart đọc theo schema đã cập nhật. Đây là reader evolution: target Delta vẫn cần cấu hình evolution tương thích hoặc cơ chế pipeline quản lý, nếu không sink có thể tiếp tục lỗi. Khi supplied schema thì default thường là none, không áp quy tắc này cho mọi stream.”

## ingestion Q5

- Explanation đề xuất: “Với inferred schema và rescued-data behavior của tình huống, giá trị N/A không parse thành DOUBLE được nên thông tin được giữ trong rescued data thay vì tự tạo dead-letter table. Phân biệt type mismatch với malformed JSON/corrupt record: parser mode và rescuedDataColumn có ảnh hưởng khác. Không suy từ rescued data rằng mọi dạng lỗi luôn không làm mất record.”

## ingestion Q6

- Explanation đề xuất: “inferColumnTypes yêu cầu Auto Loader suy kiểu cho các format không mang schema types; schemaHints có thể hướng dẫn reader ở các cột cụ thể. Hint không phải phép cast business validation tự bảo đảm mọi giá trị hợp lệ, và inference là sampled. Trigger/discovery mode không thay thế type inference; với kiểu nghiệp vụ tiền/timestamp cần kiểm schema và rescue/quarantine.”

## ingestion Q8

- Explanation đề xuất: “Checkpoint giữ offsets/state/query progress để khôi phục stream; cùng nguồn ổn định và Delta sink/transaction được hỗ trợ có exactly-once effect theo semantics của đường xử lý. Không suy rằng checkpoint tự bảo đảm callback, email, HTTP hoặc mọi business record chỉ xuất hiện một lần. Mỗi query cần checkpoint lifecycle bền và riêng; đây không là backup target data hoặc schemaLocation đơn thuần.”

## ingestion Q9

- Explanation đề xuất: “Event-based discovery giúp giảm chi phí listing trong tình huống này. Cần phân biệt classic useNotifications với managed file events qua external location, runtime, quyền và option phù hợp; DBR18.1 có thể tự dùng events khi được hỗ trợ và không có override. Event mode vẫn có initial/fallback/periodic listing trong các điều kiện tài liệu nêu, không phải không bao giờ list. Tắt checkpoint hoặc force reloading không giải quyết discovery cost đúng cách.”

## ingestion Q13

- Explanation đề xuất: “Các lựa chọn Auto Loader, COPY INTO và pipeline streaming table có thể ingest incremental với checkpoint/load state hợp lệ, nguồn/sink và cấu hình được hỗ trợ. Reset state, force, file overwrite hoặc full refresh có thể reprocess. Chúng không tự loại mọi duplicate business key giữa file mới; CREATE OR REPLACE TABLE over all files là full reload của truy vấn được nêu.”

## processing Q2

- Explanation đề xuất: “Trong lỗi nhiều source rows cùng cố modify một target, cần chọn một kết quả hợp lệ cho mỗi merge key bằng ordering/version và tie policy rõ trước MERGE. Chỉ dropDuplicates theo key không bảo đảm lấy latest. Duplicate-match evaluation phụ thuộc DBR và WHEN conditions; không khẳng định mọi multiple-source match trong mọi MERGE đều bị cấm. VACUUM, external table hoặc append INSERT không sửa logic key/version này.”

## processing Q5

- Explanation đề xuất: “RESTORE TO VERSION41 là thao tác phù hợp để tạo commit mới phản ánh trạng thái trước job lỗi nếu log/data files, quyền và table support còn đủ. Không phải rollback external effects hoặc xóa version42 khỏi lịch sử. Cần kiểm dữ liệu và downstream stream/CDF sau restore vì thay đổi có thể được xử lý như data mới; OPTIMIZE không hoàn tác nghiệp vụ.”

## processing Q6

- Stem đề xuất: “A Delta table uses the default retention settings. Files required by an older snapshot became obsolete more than 7 days ago, and today's VACUUM has deleted those files. Tomorrow, an analyst queries that snapshot with time travel. What is the expected outcome?”
- Explanation đề xuất: “Snapshot cần các data files đã bị VACUUM xóa nên time travel không thể đọc đầy đủ dữ liệu đó. Chỉ tuổi version10 ngày không đủ kết luận thất bại: nếu files vẫn active hoặc chưa bị xóa, bản cũ có thể còn đọc được. Phải kiểm cả log/data retention; VACUUM không chỉ xóa transaction log và không lỗi chỉ vì table đã hơn7 ngày.”

## processing Q7

- Explanation đề xuất: “Liquid clustering phù hợp access pattern cột cardinality cao và cho phép điều chỉnh clustering keys theo workload, trong supported environment. Thay key metadata không có nghĩa toàn bộ data cũ tự tổ chức lại không tốn write/maintenance; cần thao tác reclustering phù hợp runtime và đo data skipping. Partition theo hàng triệu customer IDs dễ tạo nhiều partition/file nhỏ; shuffle partitions không thay data layout query này.”

## processing Q12

- Explanation đề xuất: “DESCRIBE HISTORY là nguồn phù hợp cho version, operation, timestamp và operationMetrics được writer ghi lại; field user/metrics cụ thể có thể thiếu hoặc khác theo writer/runtime. Cần đối chiếu audit/execution log nếu history không đủ attribution. DESCRIBE DETAIL là current table metadata, không thay lịch sử từng MERGE; local delta-rs lab không chứng minh đủ user metadata Databricks.”

## processing Q14

- Explanation đề xuất: “Trong Databricks với target managed Delta hợp lệ và quyền/catalog/schema đã chuẩn bị, saveAsTable tên ba cấp cùng overwrite là lựa chọn phù hợp. Nên ghi format Delta rõ khi muốn code không phụ thuộc provider default; cùng lệnh trên OSS Spark không mặc nhiên là Delta/Unity Catalog. Overwrite không tự chuyển mọi existing external table thành managed hoặc bảo đảm schema/business data đúng; temp view không persist bảng.”
