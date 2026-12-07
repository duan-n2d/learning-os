# 19 hướng dẫn path — review chi tiết, chưa áp dụng blueprint

Đã đọc đủ19 guides trong5 chapters. Giữ source path/lesson IDs, target và schema;
chưa gán bậc mới khi Associate/Professional còn chờ chốt. Mỗi hàng dưới đây ghi
phát hiện, bài tập/output cần có khi được duyệt sửa, không phải bài thực hành
managed runtime đã hoàn thành.

## Từng lesson

| ID | Nhận xét và việc cần sửa sau duyệt |
|---|---|
| exam-and-lakehouse | Thông tin Associate hiện khớp trang chính thức nhưng cần ngày kiểm/guide version và phân biệt target app với quyết định người dùng. Bài tập nên vẽ luồng một dataset qua control/compute/storage và ghi scope, không nói single-copy hoặc control-plane-never-data như bảo đảm tuyệt đối. Chưa có checklist/prerequisites/test acceptance cụ thể. |
| compute | So classic/jobs/serverless/warehouse/Photon có ích nhưng đang chỉ hỏi tên và cost chung. Dùng một batch/report cùng output/SLA, tách usage unit/list price/cloud bill và đo startup/runtime. Native billing fixture chỉ chứng minh logic SQL; chưa đo cloud cost hoặc Photon. Default môi trường Free Edition không có classic cluster để đối chiếu mọi lựa chọn. |
| medallion-git | Gộp hai kỹ năng không cùng prerequisite: data grain/replay và Git branching. Cần cân nhắc tách sau khi chốt blueprint; domain platform hiện không bảo đảm test được Git/cicd. Ví dụ nên có raw duplicate/PII policy và một PR/diff nhỏ riêng, không tạo nhiều bản giảng cùng lý thuyết data-eng. |
| auto-loader | Exactly-once phải gắn source identity/checkpoint/sink lifecycle, không business-key dedup hay external effects. Bài tập cần input immutable hai file, record counts và replay/new-file behavior; native Delta/file stream OSS trước đây không chứng minh cloudFiles thật đã chạy. Guide cần liên kết learn Auto Loader có sẵn và giới hạn classic/managed events theo runtime. |
| auto-loader-schema | Thiếu link library nội bộ, chỉ có external reference. Cần supplied/inferred schema, schemaHints không cast, rescued/corrupt policy và sink evolution. Fixture nên thêm field/type mismatch/malformed qua các file tách biệt, ghi schema/output từng bước; restart không tự bảo đảm sink tương thích. Cùng domain ingestion không phải test riêng schema. |
| copy-into-read-files | Phân biệt file-load idempotency với business dedup; không cutoff file count cứng giữa COPY/Auto Loader. Cần fixture nạp lại cùng file và cùng payload dưới file mới, nêu load-state/force conditions, read_files batch vs stream. Đo rows trước/sau, chưa chạy Databricks SQL các lệnh này. |
| triggers-checkpoints | Không chỉ hỏi rẻ hơn: AvailableNow có backlog boundary, processingTime có mode/compute limits và không guarantee interval SLA. Free Edition serverless-only không hỗ trợ mọi processingTime sample của library. Cần riêng checkpoint generations/query identity; native Spark callback replay đã có evidence nhưng không bảo đảm Delta native sink/Auto Loader. |
| delta-basics | Có library nhưng không nối learn Delta transaction log đã có. Cần tự tạo versions và expected snapshots thay hardcode version/date; kiểm cả log/data retention. HISTORY/DETAIL metadata không thay read audit. Native Delta fixture đã kiểm snapshots/checkpoint, chưa chạy mọi Databricks SQL command. |
| merge-cdf | Hai khái niệm khó đang rút thành hai câu hỏi. Cần business key/source sequence/tie/delete/tombstone trước MERGE; NOT MATCHED BY SOURCE không xóa theo partial feed. Bài tập phải có stale update, replay và DELETE unknown, cùng expected CDF types/retention. Native Delta reference không phải CDF/DBR compatibility test. |
| table-maintenance | OPTIMIZE/VACUUM/clustering không chỉ retention trivia. Cần table private, row/hash invariant trước/sau compaction, file counts, retention/recovery policy và maintenance cost. Không đo snapshot age để kết luận chắc file bị vacuum; đổi clustering keys không tự rewrite lịch sử. Domain transformation không bảo đảm test được troubleshooting/optimization riêng. |
| complex-types | Đây là guide duy nhất nói thử ARRAY nhưng chưa có dữ liệu/output. Tái dùng fixture native explode2/outer4, ANSI empty-index và NULL higher-order đã kiểm, thêm schema/grain/rounding rõ. Key-facts không có đủ thẻ SQL này; cần deck chuyên đề trong blueprint. from_json/PIVOT/UDF snippets chưa được toàn bộ native verification. |
| declarative-pipelines | Thêm setup dependencies/permissions, structured DataFrame returns, no side effects và links learn/library đã có. Phân biệt manual debugging run behavior với bundle target mode; continuous updates từ UI vẫn có semantics riêng. Mini-lab cần graph/dataset rows/run IDs và failure scope, chưa có managed pipeline thực đã chạy. |
| expectations-cdc | Thiếu link library; gộp quality policy và SCD2 yêu cầu prerequisite khác nhau, không coi25 phút đọc là đủ thực hành. Cần fixture valid/negative/NULL/bad cast/quarantine và sequence/tie/history expected outputs riêng. FAIL không rollback toàn DAG; native Delta CHECK khác Lakeflow expectation. Domain transformation quá rộng để tự chứng minh mastery hai phần. |
| jobs | DAG/retry/repair/taskValues cần input/output hợp đồng và idempotent sink, không chỉ thuộc thuật ngữ. Cần hai ingest tasks, join dependency, một lỗi sau commit, sửa rồi repair, đối chiếu reused inputs/settings/duplicate effects. CLI validate loopback của lô trước chưa kiểm scheduler, task values hoặc repair thật. |
| bundles-triggers | Hai kỹ năng file-event detection và release automation đang chung một lesson. Cần sửa root-relative notebook path và auth env cả validate/deploy ở library; validate không thuần offline. File arrival có permissions/debounce/limits, không exactly-one-run-per-file. Không chạy deploy như bài vô hại trước xác định workspace/cost/scope. |
| unity-catalog | Nối learn UC đã có thay bắt người học tìm riêng. Bộ USE CATALOG/USE SCHEMA/SELECT đúng cho table read nhưng cần negative identity test và inherited/group access. Bài tập phải thu hồi một grant và chứng minh đường grant còn lại; không gọi REVOKE là DENY, không dùng admin/owner để nhận least-privilege test đã đạt. |
| storage-volumes | Ba chủ đề storage identity/volume/table constraint thiếu prerequisites rõ. Thêm library link, catalog/schema/perms, READ+WRITE VOLUME cho file write, input quantity âm/NULL/zero và output reject transaction. Native Delta CHECK lab đã kiểm phần constraint, chưa kiểm UC volume/cloud IAM hoặc external-location policy. |
| masks-lineage-audit | Thiếu link library, ba công cụ không cùng một guarantee. Cần hai identities/region mapping/PII fake rows, expected mask/filter, lineage visibility/coverage và audit action/time/context. Không coi history/lineage là đủ mọi read audit; không nói mask ngăn reader lưu dữ liệu. Chưa có actual UC identity/lineage/audit lab. |
| delta-sharing | Thiếu library link; câu hỏi có sao chép cần viết rõ không vận hành exported replica riêng khác chuyển bytes/recipient lưu kết quả. Cần provider/recipient modes, support/auth/permissions và trust boundary. Chưa share dữ liệu ra ngoài; không tự tạo recipient hay gửi credential để kiểm bài. |

## Bằng chứng tham chiếu và thời lượng

Source có475 phút học (7 giờ55), không giờ thực hành tách riêng, không mini-project
hay chapter-checkpoint cuối. Cả19 đều deck dbx-key-facts; không guide nào có
`/learn/...` dù có5 learn. Có15 library resource references;5 lessons không có
library resource: auto-loader-schema, expectations-cdc, storage-volumes,
masks-lineage-audit, delta-sharing. Direct GET40 URL unique đạt200; đó là kiểm
truy cập, không kiểm mọi phát biểu hoặc chứng minh cloud practice chạy được.
[Link audit](practice/runtime-evidence/path-link-audit.json).

Path dùng6 trong7 exam domains, không có lesson domain troubleshooting. Đây là
lệch coverage tổ chức học, không có nghĩa app không có câu troubleshooting.
Guide medallion-git và bundles-triggers trộn kỹ năng; cùng một broad domain
filter không tạo test riêng cho từng topic, và API hiện không bảo đảm difficulty
distribution theo bậc. Không tự thêm domain hoặc đổi taxonomy để sửa lệch này.

Nếu24 đề retire thẻ được duyệt, key-facts còn17 thẻ và cả19 references vẫn trỏ
deck ấy. Phải đồng bộ phương án deck/path trong blueprint; không archive trước
rồi để learner ôn thiếu nội dung, không nhân bản thẻ để lấp sàn25.

## Worker thật đã chạy trong fixture

[Runner](practice/check_path_exam.mjs) lấy trực tiếp createExam/apportion/loadTrack,
toLesson và helpers từ code hiện tại, chạy Node24 với source question pool và
in-memory D1 adapter. Không browser/auth middleware, không D1 thật hay seed:

- Tạo test10 câu đúng domain cho từng19 lesson filters; không timer. Domain
  troubleshooting ngoài path cũng tạo được test10 câu ở ca bổ sung.
- Hai mock đều45 unique IDs,5400 giây, pass70 (ngưỡng app). Phân bổ theo code
  largest-remainder: platform3/ingestion9/transformation10/jobs7/cicd5/
  troubleshooting4/governance7. Không đòi số câu mỗi domain đúng phần trăm lẻ
  tuyệt đối trên45 câu; đó là rounding của code, không mô tả kỳ thi chính thức.
  Unique IDs không có nghĩa unique decisions:16 cặp câu trùng ý vẫn chưa xử lý,
  helper không tự lọc trùng ý hoặc chứng minh45 câu đo45 năng lực độc lập.
- Hai mock lần quan sát này trùng17 IDs; không cam kết lần sau cùng mức overlap,
  và hai lần làm không phải hai đề độc lập hay chứng minh người học qua chuẩn.
- Priority mistakes-first cho short test và invalid domain400 đã kiểm.
- toLesson trả learn_id=NULL đủ19 rows hiện tại. Positive control chỉ thêm
  guide link trên object tạm trả đúng databricks-de/delta-transaction-log:
  không cần invent field YAML mới để nối bài learn sau khi được duyệt.

[Biên nhận](practice/runtime-evidence/path-exam-check.json). Fake inserts chỉ
được ghi vào array trong process; không thay tiến độ hay dữ liệu người học.

## UI/code: phát hiện và đề xuất riêng

Đã đọc source Tracks/Today/Tests và worker plan. Lesson path có nút focus,
đánh dấu đã nắm và ôn deck; không có nút tạo test theo l.domain tại chỗ.
Test của Today chọn weakest domain trong track, không bắt buộc domain lesson
đang học. Tests/track ExamStart gửi mixed short test không domain. Vì vậy
không mô tả test domain fixture trên đây như workflow UI đã có/chạy bằng browser.

Đề xuất sau duyệt: nối5 learn bằng guide links hiện có; cân nhắc nút test dùng
API domain đã hỗ trợ, chỉ bật nếu có câu; hiển thị domain scope rộng, không
gọi đó là test topic/chapter nếu pool chưa được curate. Short timer/điểm đạt
từng mốc khác70 và automatic mastery gate chưa có trong code đang kiểm; phải
đề xuất riêng nếu blueprint cần enforcement. Người dùng hiện có thể tự đánh
dấu đã nắm; không giả định checkpoint đã được app bắt buộc thông qua.

Chưa sửa code/schema/source. Các phần trên là review và code proposals, không
phê duyệt Bước1/2 thay người dùng. Toàn track còn target/blueprint,84 đề câu,
16 cặp trùng,24 retire proposals, knowledge edits và managed runtime verification.
