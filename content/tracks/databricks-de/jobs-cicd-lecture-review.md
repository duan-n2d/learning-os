# Jobs/CI/CD — review nguồn và kiểm chứng CLI, chưa áp dụng sửa

Đã đọc learn Asset Bundles (7 bước/3 check), hai library Asset Bundles và Jobs,
27 thẻ jobs-production, toàn bộ 31 câu productionizing. Đây là review nội dung
hiện có, chưa xác nhận Associate/Professional hoặc nghiệm thu theo bậc.

## Từng bước learn Asset Bundles

| Bước | Kết luận/hướng sửa |
|---|---|
| 1. Click-ops | Giữ drift/reproducibility nhưng không nói UI không có bất kỳ lịch sử/audit nào. Nêu một job bị sửa schedule và cách diff desired configuration trong Git. |
| 2. Code/resources/targets | Giữ bundle layout, phân biệt root databricks.yml với included resources file để resolve path. Bundle không bao trùm mọi account/network infrastructure hoặc dữ liệu nghiệp vụ. |
| 3. Git | Giữ PR/history; pin reviewed commit/artifact giữa staging và production. Git branch di chuyển không tự chứng minh deploy cùng nội dung đã test. |
| 4. Validate | Sửa “trước khi chạm workspace thật”: validate có thể cần auth/permission và thử tạo thư mục. JSON Schema kiểm cấu trúc không chứng minh notebook path, grants, compute hay business output đúng. |
| 5. Dev | Prefix và paused là default có presets/overrides; không tuyệt đối mọi resource kể cả notebook/file. Nêu identity/root path và tránh shared state hoặc cùng dữ liệu business bị ghi đè. |
| 6. Prod | SP là khuyến nghị, không phải mọi mode production bắt buộc explicit run_as/root_path. Tách deploy identity với run identity và cấp data permissions. CI approval là team policy, không hứa bundle tự buộc mọi thay đổi qua PR. |
| 7. Run | Job resource key khác display name; ghi target rõ trong smoke test. Đối chiếu expected output, run ID, version/cost; successful run không đủ kết luận dữ liệu đúng. |

Ba check giữ answer. Check dev prefix cần scope default/loại resource và có
override. Check validate không deploy là đúng, nhưng explanation không nên làm
người học hiểu đó là mọi thao tác đều offline hoặc không cần quyền workspace.

## Library Asset Bundles

Ví dụ root databricks.yml trỏ `../src/ingest.py` trong khi cây thư mục đặt
`src/ingest.py` bên trong bundle. Native CLI từ chối path nằm ngoài sync root.
Nếu YAML được chuyển sang resources/daily_job.yml thì đường dẫn tương đối phải
giải thích lại; không chỉ sửa dấu ../ mà bỏ qua nơi định nghĩa.

Include resources/*.yml cần file thật; host và SP UUID đang là placeholder.
Ví dụ thiếu mô tả compute/serverless availability và notebook input/output,
không thể chạy nguyên văn trên máy cá nhân rồi nhận đã triển khai.
Config schema hợp lệ không chứng minh deploy/run thành công.

Workflow đang đặt OAuth env ở deploy step, còn validate step trước đó không
nhận env ấy trên runner sạch. Đề đặt auth đúng scope cho cả hai hoặc dùng
workload identity federation với cấu hình trust/permissions đầy đủ. Pin CLI
và action theo phiên bản/commit đã kiểm, không dùng setup-cli@main như bản phát
hành tái lập. Chưa chạy Actions hoặc deploy workspace từ workflow bài học.
[Authentication](https://docs.databricks.com/aws/en/dev-tools/bundles/authentication),
[federation](https://docs.databricks.com/aws/en/dev-tools/auth/oauth-federation-provider).

Production mode không tự bắt SP cho mọi trường hợp; Git branch validation chỉ
khi configured và có override. Development schedules có thể unpause bằng preset
hay resource config. Tài liệu hiện gọi Declarative Automation Bundles; không tự
đổi taxonomy/mục tiêu đề thi khi chưa chốt.
[Modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes).

## Library Jobs

DAG task độc lập có thể song song nhưng bị compute/concurrency limits. `None
failed` còn cần ít nhất một dependency đã chạy; nếu mọi dependency excluded,
task cũng excluded kể cả All done. Không viết cleanup luôn chạy trong mọi
cancel/exclusion chỉ vì chọn All done.
[Run if](https://docs.databricks.com/aws/en/jobs/run-if).

Widgets là cách notebook lấy parameters, không giao diện chung cho mọi task.
taskValues set/get dùng Python notebook; giá trị JSON nhỏ, consumer nên nhận
dynamic parameters. Không dùng debugValue=0 để vô tình che production wiring
bug. Tái dùng bài contract/schema data-eng thay chép lại.
[Task values](https://docs.databricks.com/aws/en/jobs/task-values).

Retry/repair không rollback table commits hoặc HTTP side effects. Repair chạy
subset trong multi-task run, có thể dùng settings hiện hành khác lần đầu;
giữ successful task không đảm bảo input snapshot/contract không đổi. Queueing
và maximum runs phụ thuộc mode/cách tạo job, tránh giải thích skipped là default
duy nhất. Giữ câu bank hiện đã nói skip/queue theo config.
[Repair](https://docs.databricks.com/aws/en/jobs/repair-job-failures).

File arrival cần path/quyền và có debounce/limits; không đồng nghĩa một file
tạo đúng một run tức thì hay không polling ở tầng platform. Job compute thường
hợp batch nhưng phải tính startup, DBU/cloud SKU/pool idle, serverless task
support; không hứa cheapest cho mọi workload. Thêm nguyên tắc least privilege
cho deployer/run_as, secrets best-effort redaction và cost/output observability.

## CLI thực đã chạy: hai thất bại có ý nghĩa

[Runner](practice/check_bundle_cli_reference.py) tải CLI 1.29.0 từ release chính
thức và đối chiếu SHA256SUMS. `bundle schema` chạy exit 0; root YAML trong bài
qua JSON Schema nhưng sai layout notebook vẫn không được schema phát hiện.

Để không dùng tài khoản hoặc workspace thật, runner bỏ env credentials, chỉ
định config rỗng và đổi hai placeholder hosts trong bản tạm sang máy chủ loopback.
Máy chủ chỉ trả identity giả cho GET và từ chối mọi yêu cầu ghi. Các lệnh CLI
đều là validate, không deploy/run/destroy:

| Biến thể | Kết quả thực |
|---|---|
| Layout như nguồn, src nằm trong bundle, path ../src | CLI exit 1: path không thuộc sync root. |
| Bản tạm sửa path ./src | Qua lỗi path, CLI thử POST workspace/mkdirs và bị fixture trả 405; exit 1. |

Không báo validate thành công. `passed=true` của runner chỉ xác nhận đã tái hiện
đúng hai hành vi và chặn mutation trong fixture. Kết quả CLI còn cho thấy dev
default prefix/paused, max concurrent 4 và queue enabled ở phiên bản này; đây là
resolved config, không phải job đã chạy. Không suy thành default mọi job/API.

Lần đầu harness kỳ vọng validate chỉ GET và bản sửa sẽ exit 0; giả định đó sai.
Giữ [biên nhận thất bại ban đầu](practice/runtime-evidence/bundle-cli-initial-expectation-failed.json)
và [kết quả đã hiệu chỉnh phạm vi](practice/runtime-evidence/bundle-cli-reference.json).
Fixture được dọn; không dùng credentials thật, không workspace liên hệ, không
sửa nguồn/ID/D1. Chưa kiểm scheduler, repair, cloud auth, compute hoặc workflow.

## Từng câu productionizing

| Q | Kết luận |
|---|---|
| 1 | Streaming table đúng cho append ingestion, nhưng exactly-once có điều kiện, không business-key dedup/external effect. |
| 2 | DROP ROW đúng; trùng quyết định ingestion Q20 dù có amount predicate cụ thể. |
| 3 | Warn giữ rows đúng; không nói FAIL dừng/rollback toàn DAG. |
| 4 | FAIL UPDATE đúng mục tiêu validation flow; không hứa mọi nhánh đã commit rollback. |
| 5 | Debug manual update đúng hướng; options dùng tên legacy cần thay bằng hành vi current UI/Jobs, giữ ID. |
| 6 | Triggered daily phù hợp; chi phí cần đo, không mọi continuous đều sai hoặc luôn đắt hơn. |
| 7 | AUTO CDC SCD2 đúng; giữ vì kiểm cả history model ngoài ordering ở ingestion Q21; thêm tie/retention prerequisites. |
| 8 | DAG đúng; parallel là khả năng theo capacity, không guarantee cùng lúc. |
| 9 | Repair phù hợp; cần idempotency và settings/input consistency. |
| 10 | Task values đúng trong Python notebooks; thêm dynamic parameter cho consumer khác task type. |
| 11 | File arrival đúng; cron không luôn tiêu compute khi không có dữ liệu theo cùng giả định, cần scope. |
| 12 | Bundles đúng; giữ. |
| 13 | Retry/notifications/timeout đúng; RESTORE không generic rollback mọi side effects. |
| 14 | All done phù hợp đã chạy/finished dependencies; thêm all-excluded exception và cancellation scope. |
| 15 | Skip/queue theo config giải thích đã có điều kiện; giữ, không sửa vì dev bundle có default khác. |
| 16 | Trùng taskValues với Q10. |
| 17 | Validate không deploy đúng; thêm auth và mkdir permission probe, không offline guarantee. |
| 18 | Targets đúng; giữ. |
| 19 | SP đúng lựa chọn, không miễn quyền hay đảm bảo sống sót mọi thay đổi quyền. |
| 20 | Trùng file arrival với Q11. |
| 21 | CI staging/test/SP đúng; giữ, thêm workflow auth prerequisites trong bài. |
| 22 | %run đúng yêu cầu session functions; difficulty 3 cho recall cần xét khi lập blueprint. |
| 23 | Retry với delay đúng; thêm idempotent sink/timeout budget. |
| 24 | Job cluster phù hợp các lựa chọn nhưng cheapest phụ thuộc workload/SKU/startup; scope classic batch. |
| 25 | Development default đúng hướng; sửa option/explanation tuyệt đối về mọi resources/schedules và SP requirement. |
| 26 | Pipeline development:false đúng; phân biệt mandatory checks với recommendation SP, branch config/override. |
| 27 | Deploy -t prod đúng; giữ, không chạy lệnh phát hành trong lab này. |
| 28 | OAuth M2M SP tốt nhất trong các options; thêm federation được ưu tiên khi khả thi, không biến client secret thành lựa chọn duy nhất. |
| 29 | Importable functions + tests đúng; giữ, unit tests không thay integration/runtime. |
| 30 | Variables/target override đúng; resolution lúc deploy khác dynamic task parameter khi run. |
| 31 | Git folder capabilities đúng; giữ, không tự deploy production. |

Thêm ba cặp trùng cần đề thay: productionizing Q10/Q16, Q11/Q20;
ingestion Q20/productionizing Q2. Đề giữ câu đầu mỗi cặp. Cộng bốn cặp ingestion
và bốn governance là 11 cặp đang chờ, chưa audit toàn track hoặc thay ID.
