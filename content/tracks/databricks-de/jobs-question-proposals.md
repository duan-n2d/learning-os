# 21 đề sửa productionizing — chưa áp dụng

Giữ stem/ID/answer/type/difficulty. Q5 và Q25 sửa một option cùng explanation;
19 câu còn lại chỉ explanation. Các cặp trùng cần đề thay stem riêng sau duyệt.

## productionizing Q1

- Explanation đề xuất: “Streaming table phù hợp append-only ingestion qua Auto Loader với checkpoint, nguồn/sink và lifecycle được hỗ trợ. Exactly-once effect của đường xử lý không tự dedup cùng business record nằm trong nhiều file hoặc bảo đảm external side effect chỉ xảy ra một lần. Materialized view duy trì kết quả truy vấn theo refresh semantics, không tự thay mọi yêu cầu streaming ingestion.”

## productionizing Q3

- Explanation đề xuất: “EXPECT mặc định giữ các rows vi phạm và ghi quality metrics khi flow/operator/run hỗ trợ. DROP ROW mới loại dòng, và không tự tạo quarantine. FAIL UPDATE khiến failed flow/table update không thành công; không suy mọi nhánh song song hoặc table/external effect đã commit của cả pipeline đều rollback.”

## productionizing Q4

- Explanation đề xuất: “FAIL UPDATE làm flow/table update chứa vi phạm không thành công và cần xử lý nguyên nhân trước reprocess. Không có mệnh đề ON VIOLATION QUARANTINE như option nêu; quarantine phải thiết kế riêng. Phạm vi bảo đảm không mở rộng thành transaction chung cho mọi nhánh pipeline, mọi output đã commit hoặc external side effect.”

## productionizing Q5

- Option 1 đề xuất: “A non-continuous pipeline update started manually from the editor or monitoring UI, using its default debugging-focused run behavior”
- Explanation đề xuất: “Với non-continuous pipeline, update thủ công từ editor/monitoring UI mặc định có debugging-focused behavior: reuse compute và tắt pipeline retries để thấy lỗi nhanh. Jobs/API updates và mọi continuous update dùng retry/restart cho những lỗi được hỗ trợ; triggered run có thể override behavior. Tên development/production mode cũ không thay điều kiện trigger hiện hành, và không đồng nhất với bundle target mode.”

## productionizing Q6

- Explanation đề xuất: “Triggered update theo lịch sau khi dữ liệu daily đến phù hợp SLA vài giờ và tránh giữ compute chạy rỗng. So sánh cost bằng workload, startup/runtime, pricing/compute mode và freshness thực tế; không hứa triggered luôn rẻ nhất hoặc continuous chỉ hợp một mức latency cố định. Development/debugging behavior không thay production reliability policy.”

## productionizing Q7

- Explanation đề xuất: “AUTO CDC với KEYS, SEQUENCE BY đáng tin và SCD Type 2 phù hợp giữ lịch sử từ feed thay đổi. Timestamp trùng cần tie-breaker/policy rõ; schema, target streaming table, runtime/edition và retention/tombstone phải đáp ứng. Append thô không tự tạo SCD2/delete semantics; native Delta MERGE reference không chứng minh AUTO CDC engine đã được kiểm.”

## productionizing Q8

- Explanation đề xuất: “build_report depends_on cả hai ingest tasks và default All succeeded tạo đúng dependency graph. Hai ingest tasks không phụ thuộc nhau nên có thể chạy song song khi compute, task concurrency và quotas cho phép; không guarantee cùng khởi động hoặc đủ capacity. Schedule lệch giờ không thay dependency thành công.”

## productionizing Q9

- Explanation đề xuất: “Sau khi sửa nguyên nhân, Repair run cho multi-task job chạy lại subset unsuccessful tasks và dependent tasks được chọn, giữ kết quả thành công phù hợp. Cần kiểm settings/input còn tương thích và sink idempotency: task lỗi có thể đã commit một phần output trước đó. Repair không rollback hoặc tự loại duplicate side effects và không phải lúc nào cũng tiết kiệm bằng cùng một hệ số.”

## productionizing Q10

- Explanation đề xuất: “taskValues set/get truyền JSON-serializable value nhỏ trong cùng run khi dùng Python notebook APIs, với giới hạn size theo tài liệu. Consumer khác task type nên dùng dynamic parameter reference tasks.<name>.values.<key> được hỗ trợ. Producer/consumer cần dependency và key đúng; không dùng debugValue để che lỗi wiring production. Python globals không chia sẻ giữa các task sessions.”

## productionizing Q11

- Explanation đề xuất: “File arrival trigger phù hợp kích hoạt theo path volume/external location đã cấu hình và có quyền. Cần xét platform detection/debounce/limits, không bảo đảm mỗi file tạo một run tức thì hoặc business side effect đúng một lần. Cron là time-based polling của workload, không phải lựa chọn event-based trong đề; không kết luận mọi cron đều tốn cùng compute hoặc file event tuyệt đối không polling ở tầng platform.”

## productionizing Q13

- Explanation đề xuất: “Jobs hỗ trợ retry, notifications và timeout ở task/job phù hợp. Không có automatic rollback mọi Delta table và external effect đã commit trước task thất bại. Thiết kế idempotency/transaction boundaries và reconciliation; RESTORE chỉ phù hợp một số table/recovery scenarios khi retention/support đủ, không hoàn tác HTTP, email hoặc mọi multi-table business transaction.”

## productionizing Q14

- Explanation đề xuất: “All done phù hợp cleanup khi dependencies đã kết thúc bất kể success/failure trong flow nêu. Có ngoại lệ: nếu mọi dependency excluded thì task cũng excluded; cancellation/compute failure vẫn có thể ngăn cleanup thực thi. None failed không đồng nghĩa mọi task bị bỏ qua vẫn cho chạy vì cần ít nhất một dependency đã chạy. Cleanup quan trọng cần thiết kế retry/reconciliation riêng.”

## productionizing Q17

- Explanation đề xuất: “bundle validate kiểm cấu hình trước deploy, không tạo/cập nhật deployed jobs/pipelines như bundle deploy. Tuy vậy không phải lệnh thuần offline/read-only: CLI1.29 thực nghiệm có auth/current-user resolution và thử workspace mkdirs cho permission/path checks. bundle schema kiểm cấu trúc cục bộ nhưng không chứng minh grants, path hoặc runtime thành công. destroy gỡ tài nguyên, run kích hoạt resource đã deploy.”

## productionizing Q19

- Explanation đề xuất: “Service principal tách execution identity khỏi tài khoản cá nhân và thuận tiện quản trị quyền/lifecycle cho automation. Nó vẫn cần job/run-as permissions, UC/storage grants và credentials/trust phù hợp; bị thu hồi quyền hoặc cấu hình sai vẫn làm job lỗi. Quyền deployer/triggerer khác data permissions của run-as, không tự có unlimited access hoặc bỏ audit.”

## productionizing Q22

- Explanation đề xuất: “%run chạy notebook helper trong context của caller nên dùng trực tiếp các hàm/biến được định nghĩa khi môi trường hỗ trợ. dbutils.notebook.run thực thi notebook trong run/context riêng và trả chuỗi exit, không import hàm qua kết quả đó. Với code reuse lớn nên cân nhắc Python modules/import và tests; chưa chạy notebook magic hoặc workspace job trong lô review.”

## productionizing Q23

- Explanation đề xuất: “Retry policy với delay phù hợp lỗi mạng thoáng qua, trong giới hạn timeout/attempt budget. Sink và external calls phải idempotent hoặc có dedup/reconciliation vì attempt trước có thể đã commit effect. Retry không tự chữa schema/permission/data errors; Repair run là thao tác recovery subset sau run lỗi được hỗ trợ, không automatic retry policy.”

## productionizing Q24

- Explanation đề xuất: “Trong các lựa chọn classic batch của đề, job cluster tạo cho run và terminate sau đó tránh giữ compute luôn bật và tách khỏi analyst workload. Cost thực còn phụ thuộc SKU, DBU/cloud pricing, startup, pool idle và runtime; không bảo đảm job cluster luôn cheapest cho mọi nightly job. Cần đo cùng output/SLA trước quyết định; không nhầm với serverless comparison ngoài scope câu.”

## productionizing Q25

- Option 0 đề xuất: “By default, jobs and pipelines get a [dev <user>] name prefix and schedules/triggers are paused; supported presets can override these defaults”
- Explanation đề xuất: “Development bundle mode áp các defaults như dev naming/tags và paused schedules/triggers cho supported resources; files/notebooks không nhất thiết được prefix như job/pipeline names. Presets hoặc resource overrides có thể thay supported defaults. Production khuyến nghị service principal, không bắt buộc mọi target có SP run_as; branch validation chỉ khi được cấu hình. Đây khác pipeline update debugging behavior.”

## productionizing Q26

- Explanation đề xuất: “Production bundle mode kiểm related pipelines development:false. Branch check áp dụng khi target khai báo Git branch và có override được tài liệu mô tả; không cho cluster override kiểu development mode. Service principal là recommended/enforceable bằng cấu hình run_as chứ không mặc định mandatory mọi production target. Job schedules không bắt buộc paused như development default.”

## productionizing Q28

- Explanation đề xuất: “Trong các options, service principal với OAuth M2M tốt hơn plaintext user/password, chia sẻ PAT cá nhân hoặc tắt auth. Khi môi trường hỗ trợ, workload identity federation/OIDC được khuyến nghị để tránh quản lý client secret dài hạn. Cần trust configuration, identity/data permissions và env/auth scope cho cả validate lẫn deploy; giữ secret ngoài Git và giới hạn workflow permissions.”

## productionizing Q30

- Explanation đề xuất: “Khai báo custom variable ở variables và override trong targets.<name>.variables cho phép cùng config dùng catalog khác nhau khi resolve bundle cho mỗi target. Biến này không tự tạo catalog hoặc cấp quyền và khác dynamic job/task parameters được resolve khi run. Cần kiểm resolved target/config trước deploy; đổi runtime hoặc sửa UI sau deploy không thay variable design.”
