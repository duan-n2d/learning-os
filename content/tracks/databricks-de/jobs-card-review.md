# 27 thẻ Jobs/CI/CD — nhận xét từng thẻ, chưa sửa

Giữ nguyên nguồn và ID; chưa chốt target hoặc nghiệm thu native workspace.

| # | Front | ID | Nhận xét |
|---|---|---|---|
| 1 | Job, task và run | `s_d499b1b9fe3f854a` | Giữ job/task/run và state riêng; một run thất bại không tự rollback mọi table hoặc external effect đã commit. |
| 2 | Task dependencies và DAG | `s_b2f52478d8dd6b44` | Giữ DAG; task độc lập có thể song song theo compute/concurrency quotas, không đảm bảo bắt đầu đồng thời hoặc tăng tốc tuyến tính. |
| 3 | Run if conditions | `s_ee685693eae29b92` | Bổ sung None failed cần ít nhất một dependency đã chạy; all-excluded dẫn task excluded kể cả All done. Phân biệt failed/upstream_failed/canceled/excluded. |
| 4 | If/else condition task và For each task | `s_c5b6b71e4c0ccfbf` | Giữ If/else và For each; đặt concurrency theo idempotency, rate limits và compute, không chỉ tối đa hóa parallelism. |
| 5 | Task parameters và job parameters | `s_fda8d876e240b34e` | Widgets áp notebook task, không mọi task dùng cùng cách truyền. Job dynamic references là parameter/config substitution, không Python expressions; giữ task.name nếu được support, không tự gọi sai. |
| 6 | Task values (taskValues) | `s_bc02157585dd041d` | set/get dùng Python notebooks, JSON value tối đa 48 KiB theo docs; ưu tiên dynamic parameter reference cho consumer. debugValue chỉ hỗ trợ debug, không defaultValue che lỗi production. |
| 7 | Retry policy của task | `s_090751906577e7cc` | Retry cần idempotent side effects, delay/backoff và timeout budget; không tự sửa data/schema/permission bugs. Partial write có thể đã commit trước task lỗi. |
| 8 | Repair run | `s_6394941867b664e8` | Giữ repair nhưng chọn subset/support multi-task run và lưu ý dùng settings hiện hành. Giữ successful result không chứng minh input snapshot/tính nhất quán không đổi; duplicate front với key-facts còn chờ xử lý. |
| 9 | Timeout, max concurrent runs, queue | `s_bf8549b94646d03d` | Queueing/default phụ thuộc cách tạo/API/mode. max concurrent 1 không kết luận luôn skipped, dev bundle CLI vừa quan sát default 4. Queue không giải quyết overload vô hạn. |
| 10 | Job triggers — schedule, file arrival, table update, continuous | `s_4556496b63d0157c` | Giữ các trigger nhưng file/table update có prerequisites/debounce/limits, không exactly-once business effect hoặc lập tức từng object event. |
| 11 | Thông báo và alert của job | `s_d1932b924efcd90a` | Giữ notifications theo event/task; thông báo thành công không thay kiểm output và billing. Không nhét token/PII vào webhook payload minh họa. |
| 12 | Run as (danh tính chạy job) | `s_429972f3fcfd923f` | Giữ service principal recommendation; tách deployer, run_as, data grants, job permissions và SP User role. Không hứa SP luôn chạy nếu bị thu hồi quyền. |
| 13 | Quyền trên job — CAN VIEW, CAN MANAGE RUN, IS OWNER, CAN MANAGE | `s_9f768b99f14271ba` | Giữ UI/API permission mapping, job rights khác SELECT/storage quyền của run_as. Người trigger không tự quyết execution data permissions. |
| 14 | Job compute vs serverless compute cho job | `s_53121c8457991aaf` | Serverless vẫn có environment/performance/task support và config cần chọn, không hoàn toàn không cấu hình. Classic job compute/pools khởi động và cloud costs cần đo. |
| 15 | Notebook workflows — dbutils.notebook.run vs %run | `s_2839552f91b33e5c` | Giữ notebook context khác nhau, trả chuỗi qua exit; ephemeral notebook run không thay multi-task orchestration, importable modules phù hợp reuse code lớn. |
| 16 | Databricks Asset Bundles (DABs) | `s_49613e5d9663d7b9` | Giữ bundles-as-code; docs hiện gọi Declarative Automation Bundles, không tự đổi target chứng chỉ. Bundle không bao trùm mọi account infrastructure hoặc rollback business data. |
| 17 | databricks.yml — các khối chính | `s_bcdcd2a874593dab` | Ví dụ notebook_path ../src/ingest.py sai khi block ở root databricks.yml như bài mô tả; native CLI từ chối ngoài sync root. Nếu nằm resources/daily_job.yml thì đường dẫn tương đối khác, phải ghi rõ layout. |
| 18 | Lệnh bundle CLI cơ bản | `s_d158a705632eaccf` | validate không deploy job/pipeline nhưng không thuần offline/read-only: CLI1.29 thử workspace mkdirs khi validate layout đã sửa. destroy có tác dụng phá tài nguyên, chỉ lab riêng sau xác nhận scope. |
| 19 | Bundle target mode development vs production | `s_6ab7cabfa79179f3` | Development prefix/paused là defaults có presets overrides và không mọi file/notebook đều thêm prefix. Production khuyến nghị SP, không bắt buộc mọi target có explicit run_as/root_path. |
| 20 | CI/CD cơ bản với Databricks | `s_81eeb61208bf216b` | Giữ staging/integration/approval và cùng reviewed artifact; workflow article validate thiếu auth env vì chỉ gán ở deploy step. Pin action/CLI, chia env dùng đúng scope hoặc OIDC federation nếu được cấu hình. |
| 21 | Git folders (Repos) | `s_05456acaa2b335ce` | Giữ Git folders và remote source jobs nhưng branch ref có thể thay đổi; pin reviewed commit khi cần reproducibility. Git folder không tự triển khai production. |
| 22 | Git folder — quy ước làm việc nhóm | `s_321d90f695938f2f` | Giữ separate dev folder/PR. Không khẳng định UI không có lịch sử/audit nào; bundle/Git tạo reviewable desired configuration hơn click-ops rời rạc. |
| 23 | Cluster pool và autoscaling | `s_34f1fb382051ac53` | Pool idle có thể vẫn tốn cloud instance cost; autoscale/auto-termination không được hỗ trợ giống nhau cho mọi job/streaming/serverless loại compute. |
| 24 | Databricks Runtime và cập nhật | `s_cf388faae743d243` | Giữ LTS sau compatibility/security checks; không mọi runtime cài Photon hoặc mọi operation được Photon tăng tốc. Nêu exact runtime khi bài thực hành cần nó. |
| 25 | Thư viện cho compute | `s_69fa6108eb90639e` | Tách classic cluster/job/notebook libraries với serverless environments. %pip có thể cần restart Python; pin dependency theo compatibility, không coi requests2.32.3 trong ví dụ là khuyến nghị phiên bản hiện hành. |
| 26 | Secrets và dbutils.secrets | `s_2984ded6893b2f37` | Secret redaction là best-effort, không ngăn user có quyền lấy rồi encode/transform/output. Hạn chế ACL, credentials lifecycle và logs; tuyệt đối không dùng dữ liệu thật trong fixture. |
| 27 | Giám sát job — Jobs UI, system tables, API | `s_d38e4b2868f7e064` | System tables có region/retention/permission/availability scope. Job success status không chứng minh dữ liệu đúng; đo output, retries, duration và cost, đối chiếu tags với billing metadata. |
