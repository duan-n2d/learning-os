# Lakeflow: review chi tiết, chưa sửa nguồn

Phạm vi đọc thêm: learn `lakeflow-pipelines-expectations` (7 bước, 3 check),
library `lakeflow-declarative-pipelines`, 29 thẻ `dbx-ingestion-pipelines`,
ingestion Q14–26. Không chốt mục tiêu chứng chỉ hoặc gán bậc khi chưa duyệt.

## Từng bước learn

| Bước | Kết luận và việc sửa sau khi được duyệt |
|---|---|
| 1. Khai báo thay vì điều phối | Giữ DAG suy từ references. Bổ sung môi trường pipeline, dependencies và function trả DataFrame; function có thể được phân tích nhiều lần nên không collect/write/gọi HTTP để tạo tác dụng phụ. Retry phụ thuộc loại lỗi và cách trigger, không tự chữa business bug. |
| 2. Streaming table cho nguồn append | Giữ append-only làm mô hình đầu. Phân biệt bảng có UPDATE/DELETE với append CDC events: đọc stream bảng bị sửa không tự áp đúng CDC; dùng cơ chế được hỗ trợ và ordering. Full refresh cần nguồn còn đủ lịch sử. |
| 3. Silver đọc bronze | Thêm schema fixture và bad records: id thiếu, amount âm/NULL/N/A, date sai, trùng key. CAST có thể lỗi trước quality rule; expectation trên id không bảo vệ các cột khác. Tái dùng bài kiểm chất lượng data-eng, không chép lại một bài nền thứ hai. |
| 4. Ba hành động | Giữ warn/drop/fail nhưng viết rõ transaction/flow bị lỗi; không hứa rollback toàn bộ DAG. Predicate nullable cần quy tắc nghiệp vụ rõ: amount bắt buộc thì kiểm NOT NULL kèm điều kiện, không chỉ amount >= 0. Không suy NULL behavior của Lakeflow từ Delta CHECK hoặc Python bool. |
| 5. Metric chất lượng | Phần fail không ghi metric như warn/drop là đúng ý. Thêm trường hợp UI không có tab, operator/flow không hỗ trợ; đọc event log theo run/flow và đếm đúng micro-batches, không cộng lặp progress snapshots. |
| 6. Gold materialized view | Giữ aggregate/join; refresh có thể incremental hoặc recompute theo khả năng và cost. Kiểm grain, currency, late correction trước SUM. Không cam kết engine luôn chỉ đọc phần mới. |
| 7. Chọn action | Giữ mức độ nghiêm trọng nhưng thêm ngưỡng drop, quarantine/reason và quy trình sửa/replay. Fail là lựa chọn policy, không mọi lỗi nhỏ đều cần chặn toàn pipeline. |

Ba check giữ đáp án hiện có. Check fail cần explanation nói rõ phạm vi failed
flow/update, không mặc định toàn pipeline là một transaction. Check append
giữ vai trò nhập môn, không dùng để kết luận streaming table không thể tham gia
pipeline CDC. Chưa sửa check nguồn.

## Library và ví dụ thực tế cần hoàn thiện

SQL/Python hiện đọc `silver_orders` nhưng chưa định nghĩa silver trong ví dụ
đầu: chạy như một script độc lập sẽ thiếu dependency. Cần đưa fixture và thứ
tự khai báo đầy đủ hoặc đánh dấu từng đoạn là trích đoạn. Decorator batch nên
ghi `materialized_view` rõ ý; không dựa vào cách xử lý legacy của `table`.

Ví dụ đơn hàng đề xuất dùng raw input 5 dòng: hợp lệ 100, amount -5, amount NULL,
amount N/A và id thiếu. Khi triển khai phải ghi bảng expected output cho từng
rule/policy, so gross accepted total với input, và giữ rejected rows/reasons
ở đường quarantine. Đây là đề fixture, **chưa chạy Lakeflow** và chưa có số
metric pass/drop/fail native để nghiệm thu.

Mẫu AUTO CDC cần target streaming table, nguồn `customers_feed` có schema và
quyền, sequence đáng tin và tie policy. Dùng timestamp đơn lẻ không tự phân
biệt hai sự kiện đồng thời. Giữ giới thiệu SCD1/2 và dẫn bài nền data-eng;
không nhân bản toàn bộ lý thuyết SCD vào library này.

`FAIL UPDATE` không có nghĩa mọi nhánh đã commit đều được rollback; tránh ví dụ
gửi email/HTTP trong dataset function. Full refresh khác reset checkpoint mà
giữ target; source retention phải đủ trước tái tạo. Giữ phần hành vi UI/Jobs/API
đang có, thêm override và recoverable-error scope thay vì tự nhận nó lỗi chỉ
vì khác tên development/production cũ.

Nguồn chính thức: [expectations](https://docs.databricks.com/aws/en/ldp/expectations),
[updates](https://docs.databricks.com/aws/en/ldp/updates),
[Python pipeline](https://docs.databricks.com/aws/en/ldp/developer/python-dev),
[CDC](https://docs.databricks.com/aws/en/ldp/cdc).

## Kiểm chứng đã chạy và giới hạn

[Runner](practice/check_pipeline_snippets.py) đọc ví dụ trực tiếp từ YAML/Markdown:

- Ví dụ `_metadata` ở thẻ 10 có biểu thức xuống dòng không được bọc ngoặc;
  Python AST trả `IndentationError`. Bản đề xuất bọc ngoặc parse được. Chưa sửa
  thẻ vì back/example thay đổi vẫn cần xử lý nhất quán với yêu cầu giữ ID.
- Python block trong library parse được. Điều này không xác nhận catalog/schema,
  quyền, dataset dependency, cloudFiles hoặc SQL snippets chạy thành công.
- Kiểm package PySpark 4.3.0 thực đang cài: có table/materialized_view, không có
  expect/expect_or_drop/expect_or_fail. Có symbol create_auto_cdc_flow; import
  symbol không chứng minh server thực thi được AUTO CDC. Tài liệu Databricks
  hiện còn mô tả API này không thuộc OSS SDP: ghi nhận chênh lệch phiên bản,
  chưa biến điều đó thành khẳng định hỗ trợ mọi OSS Spark.

Không mock decorator rồi gọi là đã chạy Lakeflow. Biên nhận có hash nguồn,
package module và ví dụ lỗi/bản đề xuất: [kết quả](practice/runtime-evidence/pipeline-snippet-inspection.json).
Direct GET 7/7 URL đạt 200; đó là kiểm truy cập, không thay kiểm runtime.

## Từng câu ingestion Q14–26

| Câu | Kết luận |
|---|---|
| 14 | Giữ notebook widget parameter; không biến thành env/Spark config tự động. Chưa chạy Jobs notebook. |
| 15 | Đúng AvailableNow; bổ sung ranh giới backlog/checkpoint/sink, trùng quyết định với Q7. |
| 16 | Rescue phù hợp schema mới, không hứa mọi parser/corrupt input đều không fail. |
| 17 | Đúng COPY INTO theo load state, nhưng trùng ý Q2; cần thay một câu sau khi duyệt. |
| 18 | Đúng streaming read_files trong supported UC/SQL/pipeline environment; bổ sung schema/quyền/refresh boundary. |
| 19 | Đúng streaming DataFrame; đề xuất explanation dùng decorator rõ cho batch, không diễn giải module import như thực thi dataset. |
| 20 | Đúng DROP ROW; sửa explanation FAIL UPDATE quá rộng và nhắc quarantine không tự sinh. |
| 21 | Đúng SEQUENCE BY; cần source order, tie policy, keys và retention/tombstone phù hợp. |
| 22 | Đúng full refresh khi nguồn còn đủ; reset checkpoint riêng không thay thế việc xóa target. |
| 23 | Giữ Auto Loader theo workload; không cutoff số file cứng và không nói COPY INTO không schema support. |
| 24 | Đúng inferColumnTypes nhưng trùng quyết định Q6; inference không là validation mọi record. |
| 25 | Đúng select metadata field, cần hỗ trợ runtime và tránh raw schema cột _metadata xung đột. |
| 26 | Đúng classic notification trong options; bổ sung managed events và trùng quyết định Q9. |

## Không chấp nhận trùng: bốn cặp cần xử lý

Q2/Q17 cùng COPY file-load retry; Q7/Q15 cùng AvailableNow theo lịch;
Q6/Q24 cùng inferColumnTypes; Q9/Q26 cùng discovery khi listing chậm.
Đề nghị giữ Q2, Q7, Q6, Q9 làm canonical; thay Q17, Q15, Q24, Q26 bằng tình huống
khác sau khi có đề cụ thể và old→new được duyệt. Chưa tự đổi stem hoặc đánh dấu
duplicate-free. 11 đề explanation bổ sung là bản độc lập hiện tại; nếu đổi stem
ở các câu trùng thì phải supersede đề explanation tương ứng, không áp hai lần.

Toàn track còn hai learn, bảy library, 152 thẻ và 91 câu ngoài phạm vi đọc chi
tiết đã ghi nhận. Các phần đã đọc vẫn có sửa/kiểm chứng đang chờ; chưa nghiệm thu.
