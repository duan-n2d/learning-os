# 11 đề explanation bổ sung — chưa áp dụng

Giữ stem/options/answer/type/difficulty/ID. Không mở rộng phê duyệt cũ sang track
này; các cặp trùng ý còn cần đề thay stem riêng. Không seed/deploy.

## ingestion Q15

- Explanation đề xuất: “AvailableNow xử lý backlog xác định cho lần trigger, có thể qua nhiều micro-batch, rồi dừng. Checkpoint bền giữ tiến độ cho lần sau khi nguồn/sink và query lifecycle phù hợp; không tự bảo đảm business-key dedup hay side effects đúng một lần. File tới sau ranh giới của lần chạy có thể chờ lần sau.”

## ingestion Q16

- Explanation đề xuất: “rescue giữ schema hiện tại và lưu field mới vào rescued data theo reader/format được hỗ trợ; không cần add cột mới vào schema trước tiếp tục đọc. Không suy rằng mọi malformed record, lỗi quyền hoặc sink đều không làm stream fail. addNewColumns cập nhật schema rồi cần restart; failOnNewColumns chủ ý báo lỗi.”

## ingestion Q18

- Explanation đề xuất: “Streaming table với STREAM read_files là lựa chọn incremental trong môi trường Databricks hỗ trợ, đã chuẩn bị catalog/schema/volume và quyền, lịch refresh và source schema. Không tự dedup cùng business record ở hai file mới. CTAS được chạy thủ công trong đề không giữ stream progress; temp view không thay target persisted.”

## ingestion Q19

- Explanation đề xuất: “Trong pipeline hợp lệ, @dp.table trên hàm trả streaming DataFrame tạo streaming table. Dùng @dp.materialized_view rõ ý khi trả batch DataFrame, tránh phụ thuộc hành vi legacy. Module/decorator được import không tự materialize dataset; engine phân tích dependency graph và chạy update, function không nên collect hoặc tạo external side effects.”

## ingestion Q20

- Explanation đề xuất: “DROP ROW bỏ các dòng vi phạm trước ghi target và cho flow tiếp tục, có metrics khi được hỗ trợ. EXPECT mặc định giữ dòng sai. FAIL UPDATE làm failed flow/table update không thành công, không bảo đảm rollback mọi nhánh song song hoặc side effects của cả pipeline. Drop không tự tạo quarantine; phải thiết kế đường lưu rejected rows nếu cần.”

## ingestion Q21

- Explanation đề xuất: “SEQUENCE BY cung cấp thứ tự nguồn để xử lý sự kiện đảo thứ tự theo key. Cột phải phản ánh ordering nghiệp vụ đáng tin; timestamp trùng cần tie-breaker, chẳng hạn STRUCT với sequence bổ sung. Keys, target và CDC runtime/edition phải hợp lệ; sequence không tự giải quyết conflicting events cùng thứ tự hoặc mọi retention window.”

## ingestion Q22

- Explanation đề xuất: “Full refresh streaming table xóa dữ liệu target và reset flow checkpoints để đọc lại nguồn còn khả dụng. Chỉ tái tạo đầy đủ khi source retention/lifecycle còn đủ lịch sử và permissions/cấu hình phù hợp. Reset checkpoint riêng có thể giữ target rồi replay, khác full refresh và có rủi ro trùng. VACUUM/OPTIMIZE không chạy lại transformation từ nguồn.”

## ingestion Q23

- Explanation đề xuất: “Auto Loader phù hợp scalable incremental file discovery và schema/rescued-data needs khi môi trường hỗ trợ. File volume là dấu hiệu thiết kế, không cutoff nghìn/triệu tuyệt đối; COPY INTO cũng có schema/load-state options. Auto Loader vẫn cần checkpoint lifecycle bền, không dùng để tránh quản lý tiến độ.”

## ingestion Q24

- Explanation đề xuất: “inferColumnTypes=true yêu cầu inference kiểu cho JSON/CSV thay cho mặc định string ở các format này. Inference dùng sample và không xác nhận mọi giá trị của dữ liệu tương lai; schema hints, rescue và business validation vẫn cần thiết. Discovery mode, batch byte limit hoặc sink mergeSchema không thay reader type inference.”

## ingestion Q25

- Explanation đề xuất: “Chọn tường minh _metadata.file_path từ reader hỗ trợ để lưu lineage cấp file; không cần parse Spark UI hay đọc source Delta log. Cần xét raw input có cột tên _metadata trùng và tránh chọn toàn struct nếu không muốn schema field mới lan vào target. File lineage không thay source business key hoặc row-level CDC identity.”

## ingestion Q26

- Explanation đề xuất: “Trong các options của đề, classic file notification qua useNotifications phù hợp để giảm listing cost khi hạ tầng/quyền hỗ trợ. Với managed file events phải dùng external location/runtime/options tương ứng, không đồng nhất với classic resource creation. Events không có nghĩa tuyệt đối không listing; xóa checkpoint, force hoặc đổi CSV không sửa discovery design đúng cách.”
