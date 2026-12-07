# BLUEPRINT và TRACK POINT — Databricks Data Engineer Professional

**Updated 2026-12-07:** The six-level/nine-chapter blueprint remains in progress. Current source inventory: 15 decks / 411 cards, 502 questions, 22 library articles, 14 learn diagrams, and 97 path lessons / 2650 minutes. B5 now includes its 101-question bank at the planned difficulty/type quotas; exact duplicate stems and ID collisions are 0, and focused semantic review is recorded. Root validate and content:check pass after the question bank. B6 source bank now has 48 questions at the planned 5/23/20 difficulty quota, 8 multi-select, exact duplicate stems 0, and ID collisions 0; focused semantic triage is recorded. The chapter has 14 lessons, one detailed lab, and a rendered learn diagram. Legacy review and managed Databricks runtime validation also remain incomplete. No seed/deploy.

## 1. Mục tiêu, đầu vào và phạm vi thi

[Guide được trang chứng chỉ liên kết](https://www.databricks.com/sites/default/files/2026-10/Databricks-Certified-Data-Engineer-Professional-Exam-Guide-9-Oct-2026.pdf) là bản 09/10/2026, có chín section, 60 câu tính điểm/120 phút. Trang giới thiệu còn thông tin khác đã được ghi trong báo cáo nguồn; không trộn hai outline. Điểm đậu chính thức không được công bố trên trang chứng chỉ: **CẦN KIỂM**, không gọi ngưỡng 70% hiện có là chuẩn Professional.

Đầu vào khóa này: đọc/viết Python và SQL cơ bản, dùng Git, hiểu grain/join/NULL, DataFrame, transaction một bảng, replay và CDC. Diagnostic nội bộ 45 phút yêu cầu sửa một join nhân dòng, kiểm một fixture Python, giải thích replay và đọc một thay đổi version. Nếu chưa làm được, học đúng mục còn thiếu của data-eng trước, không chép lại cả khóa đó vào track chứng chỉ. Thời gian bù đầu vào không nằm trong dự toán dưới đây.

B1 có bước chuẩn bị workspace/SQL warehouse/volume, nhận catalog/schema được phép dùng, kiểm quyền tối thiểu và cấu hình môi trường. Nội dung Unity Catalog cơ bản được đọc trước khi dùng đối tượng; chính sách nâng cao học ở B4. Không dùng tài liệu quyền ở bậc sau như một giả định ngầm chưa được dạy.

## 2. Sáu bậc và chín chapter theo domain

Domain dưới đây là ID **đề nghị**; file-level domain hiện có vẫn giữ làm neo ID. Bậc học đi theo tiên quyết, không nhất thiết theo thứ tự đánh số của exam guide. Giờ học = focus lesson × 25 phút; thực hành là phần chạy lab, sửa lỗi và dự án riêng. Đây là ngân sách thiết kế ban đầu cho người đã đủ đầu vào, không phải cam kết đậu chứng chỉ.

| Bậc / điều kiện vào | Bạn có thể… (đầu ra kiểm được) | Chapter / domain đề nghị | Lesson | Giờ học | Giờ thực hành |
|---|---|---|---:|---:|---:|
| B1 — đủ diagnostic đầu vào, có sandbox hợp lệ | Ghi grain/key cho ba bảng; tìm và sửa join nhân dòng bằng số đếm đối chiếu; phân biệt chỉ số cộng được với tỷ lệ cần mẫu số; dựng mô hình và đề xuất layout/metric có căn cứ thay vì chọn partition theo tên cột. | `platform` → `data-modeling` (section 9) | 12 | 5 | 12 |
| B2 — qua B1, có schema/quyền/path rõ | Nạp nguồn file và chạy lại cùng tập file không tăng target ngoài dự kiến; xử lý cột mới/sai kiểu có đối soát dữ liệu; phân biệt nạp dữ liệu với truy vấn nguồn ngoài; kiểm đường chia sẻ/quyền bằng thử được phép và bị từ chối. | `ingestion` → `ingestion` (2) | 12 | 5 | 16 |
| B3 — qua B2, hiểu event/version và có input giữ lại | Viết transformation có unit/schema test; xử lý VARIANT/array/NULL đúng brief; đối chiếu chất lượng trước/sau AI enrichment; giữ latest-state khi replay/late update/delete; dựng control flow job và chứng minh retry không nhân hiệu ứng. | `processing` → `manipulation` (3); `productionizing` → `code-processing` (1) | 28 | 11 giờ 40 | 40 |
| B4 — qua B3, biết đọc chính sách truy cập của fixture | Tính quyền hiệu lực và kiểm kế thừa; dùng metadata để tìm dữ liệu mà không nhầm tag với policy; kiểm row/mask theo ba vai; lập bảng nguồn/bản sao/log/retention cần xử lý cho dữ liệu giả nhạy cảm, không tuyên bố xóa hết chỉ từ một DELETE. | `governance` → `governance` (7); `security-compliance` → `security-compliance` (6) | 16 | 6 giờ 40 | 24 |
| B5 — qua B4, kết quả và quyền đã có oracle | Đối soát nguồn/đích/quarantine/replay; tìm nút thắt bằng query profile hoặc log; so ít nhất ba lượt cùng dữ liệu/cấu hình, tách cold/warm; báo usage/chi phí theo nguồn đo được và nêu phần thiếu thay vì ghi 0 khi không có quyền đọc. | `monitoring` → `monitoring` (4); `optimization` → `optimization` (5) | 20 | 8 giờ 20 | 32 |
| B6 — qua B5, có pipeline và bằng chứng versioned | Đóng gói kiểm thử và cấu hình deployment; tái hiện/diagnose một lỗi rồi repair đúng phạm vi; liên kết commit/run/task/output và kết quả eval; nộp báo cáo cost/tracing/regression cho chính pipeline B5 và diễn tập rollback có kiểm kết quả. | `debug-deploy` → `debug-deploy` (8) | 14 | 5 giờ 50 | 32 |
| **Tổng** | Chưa phải trạng thái đã triển khai | **9 chapter / 9 domain** | **102** | **42 giờ 30** | **156** |

Tổng dự toán **198 giờ 30 phút**, chưa tính phần bù đầu vào hoặc thời gian chờ môi trường. Giữ cả năm chapter ID cũ (`platform`, `ingestion`, `processing`, `productionizing`, `governance`) và 19 lesson ID cũ. Thêm bốn chapter, 83 lesson; trong 102 lesson đã có chín checkpoint và sáu lesson dự án. Đổi chapter chứa lesson không được đổi lesson ID.

### Thứ tự nội dung và chỗ cần chuẩn bị

- **B1:** grain, quan hệ fact/dimension, phép tổng hợp/tỷ lệ; bảng Delta/Iceberg và lựa chọn layout; materialized view/Metric View trong ngữ cảnh Databricks. Tái dùng nền modeling, không tự biến mọi bảng Parquet thành bảng Delta hoặc metric thành số cộng được.
- **B2:** path/volume và immutable input trước Auto Loader; schema/checkpoint trước restart; quyền/credential trước Connect/federation/sharing. Chuẩn bị cả đường bị từ chối và giới hạn nguồn còn giữ trước full refresh. Không dùng mock API để nhận là đã chạy connector thật.
- **B3:** hàm Python/SQL và test trước UDF; JSON/NULL/type trước VARIANT; schema/rubric/baseline trước `ai_query`; event/version/tombstone trước AUTO CDC; watermark/state/checkpoint trước callback hoặc replay; control flow trước repair. `lakeflow-pipelines-expectations` đang trộn quality và CDC: giữ ID cho phần canonical phù hợp, tách phần cần học sau bằng bài mới sau duyệt; không chấm check CDC khi mới học quality.
- **B4:** naming/quyền tối thiểu đã được giới thiệu ở B1; giờ mở rộng metadata/kế thừa, ABAC/row/mask, các đường đọc và retention. “Có tag” không tự là “đã áp policy”.
- **B5:** log/schema metric/mẫu số trước cảnh báo; đọc plan trước đổi join/layout/cache; cùng kết quả/quyền trước so hiệu năng; biết lineage của usage trước cộng cost.
- **B6:** project/module và dependency đã học ở B3; thêm bundle target, auth CI, diagnose/repair/rollback, eval/tracing/cost. Không lấy một file cấu hình validate được làm bằng chứng deployment thành công.

## 3. Giữ lại nội dung và tái dùng data-eng

[Bảng đủ 48 mục và 131 câu](professional-existing-content-map.md) ánh xạ từng lesson, learn, library, deck, bank và từng ID câu hỏi. Một tài liệu có một nơi sở hữu chính; các chapter khác tham chiếu phần cần đọc, không viết bản sao. Bảy deck có nội dung trộn domain/bậc: không coi học toàn deck là tiên quyết của bậc sở hữu chính.

| Bậc | Path / learn / library / deck hiện có | Lesson thêm | Library thêm dự kiến | Learn thêm dự kiến | Deck mới dự kiến / thẻ mới |
|---|---|---:|---:|---:|---|
| B1 | 3 / 1 / 3 / 2 | 9 | 3 | 2 | 2 / 50–120 |
| B2 | 4 / 1 / 1 / 1 | 8 | 4 | 2 | 2 / 50–120 |
| B3 | 7 / 1 / 5 / 2 | 21 | 6 | 4 | 5 / 125–300 |
| B4 | 3 / 1 / 1 / 1 | 13 | 3 | 1 | 3 / 75–180 |
| B5 | 1 / 0 / 1 / 0 | 19 | 3 | 2 | 3 / 75–180 |
| B6 | 1 / 1 / 1 / 1 | 13 | 1 | 1 | 1 / 25–60 |
| **Thêm** | Không tính lại 19 path/5 learn/12 library/7 deck cũ | **83** | **20** | **12** | **16 / 400–960** |

Đây là dự toán biên soạn, không phải quota filler. Các bài cũ đã có phát hiện cần sửa; giữ ID không có nghĩa giữ nguyên thông tin sai. Bài `exam-overview-and-prep` đã được cập nhật theo Professional; domain mapping hiện hành đã ghi vào source nhưng nội dung/độ khó từng câu chưa được nghiệm thu là Professional.

| Tái dùng trực tiếp, không viết lại nền | Áp dụng vào Professional |
|---|---|
| [SQL grain/NULL](../data-eng/library/b1-sql-grain-and-null.md), [modeling/SCD2](../data-eng/library/b2-modeling-and-scd2-lab.md) | B1 chuẩn bị, rồi bổ sung phần layout/Metric Views của Databricks và bài nhận diện trade-off. |
| [CDC/replay](../data-eng/library/b3-cdc-replay-lab.md), [watermark](../data-eng/library/b4-spark-watermark-lab.md) | B3 nền event/version và state; phải kiểm riêng AUTO CDC/managed runtime. |
| [Data quality](../data-eng/library/data-quality-contracts.md), [semantic layer](../data-eng/library/semantic-layer.md) | Contract/mẫu số trước expectation, AI enrichment và metric. |
| [Governance/privacy lab](../data-eng/library/b4-governance-privacy-lab.md), [observability](../data-eng/library/data-quality-tooling-and-observability.md) | B4–B5 nền least privilege và đối soát; không nhận PostgreSQL policy là UC ABAC. |
| [Eval/trace/cost](../data-eng/library/b5-eval-trace-cost-lab.md) | B6 tái dùng cách giữ input/version/oracle và báo phần chưa quan sát; thêm bằng chứng jobs/pipeline thực tế. |

Registry đã có `data/star-schema`, `data/scd-type-2`, `data/delta-lake`, `data/iceberg`, `data/streaming`, `data/cdc`, `data/idempotency`, `data/data-quality`, `data/pii-protection`, `data/semantic-layer`, `data/orchestration` và `security/access-control`. Khi bổ sung nội dung sẽ tham chiếu các concept phù hợp; chưa đăng ký thêm concept sản phẩm chỉ vì đổi tên. Bài gắn tính năng Databricks phải có giá trị so sánh/thực hành riêng.

Đề nghị xem xét concept dùng chung `data/materialized-view`, `data/query-federation` và `security/attribute-based-access-control` khi có bài tham chiếu thật sau duyệt. Cần đối chiếu với các concept hiện có trước đăng ký; không tạo registry entry trống chỉ để đủ danh sách. Không đăng ký một concept mới cho mỗi tên sản phẩm hoặc copy lại định nghĩa vào từng track.

## 4. Track point theo chapter

Mỗi chapter kết thúc bằng `<chapter>-checkpoint`: 5–8 dòng “Tôi làm được…”, link deck/card subset đã học, bài 10 câu/15 phút, đạt ≥8/10 và đường ôn. Năm chapter đang có trong source đã nhận checkpoint; bảng dưới vẫn là mapping đề nghị cho blueprint chín chapter, gồm các chapter/domain còn phải tách mới.

| Lesson checkpoint đề nghị | Sáu việc phải có bằng chứng | Khi chưa đạt |
|---|---|---|
| `platform-checkpoint` | Ghi grain/key; tìm join nhân dòng; kiểm tổng theo nhóm; giữ mẫu số tỷ lệ; chọn loại model/metric đúng yêu cầu; giải thích layout bằng access pattern. | Ôn `delta-basics`, `medallion-git`, bài modeling/Metric Views mới. |
| `ingestion-checkpoint` | Chuẩn bị source/quyền; phân biệt file với record dedup; giữ schema/checkpoint; chạy lại input; kiểm nguồn ngoài/quyền; đối soát dữ liệu còn giữ trước rebuild. | `auto-loader`, `auto-loader-schema`, `copy-into-read-files`, `delta-sharing`, các bài Connect/federation mới. |
| `processing-checkpoint` | Test hàm/schema; xử lý array/VARIANT; phân biệt thiếu/null/sai kiểu; áp policy quality; so AI với baseline; ghi các record không xử lý được. | `complex-types`, bài quality/VARIANT/UDF/eval mới. |
| `productionizing-checkpoint` | Tách module/dependency; chọn ST/MV có ràng buộc; giữ event order/version; chống replay/stale/delete resurrection; kiểm state/checkpoint; vận hành nhánh job đúng kết quả. | `triggers-checkpoints`, `merge-cdf`, `declarative-pipelines`, `expectations-cdc`, `jobs`. |
| `governance-checkpoint` | Tìm dữ liệu bằng metadata; phân biệt tag thường với governed tag; tính quyền kế thừa; kiểm group/owner; thử được phép/bị từ chối; ghi chứng cứ thay vì suy từ tên vai. | `unity-catalog`, bài tags/comments/inheritance mới. |
| `security-compliance-checkpoint` | Nêu dữ liệu giả nhạy cảm; giữ least privilege; kiểm ba vai; thử mask/row policy ở đường đọc khác; liệt kê bản sao/retention; báo đúng phạm vi purge đã kiểm. | `storage-volumes`, `masks-lineage-audit`, bài ABAC/retention mới. |
| `monitoring-checkpoint` | Định nghĩa mẫu số; đối soát raw/clean/quarantine/replay; nối run/task/output; đọc log/system table; inject lỗi và quan sát; phân biệt missing metric với 0. | Các bài metric/event log/system tables/alert mới. |
| `optimization-checkpoint` | Giữ baseline; đọc plan; chọn một thay đổi; kiểm cùng kết quả/quyền; so cold/warm/ít nhất ba run; báo usage và giới hạn. | `table-maintenance`, `cost-and-cluster-choices`, bài query profile/layout mới. |
| `debug-deploy-checkpoint` | Khóa dependency/config; kiểm target/auth; test trước deploy; diagnose/repair đúng phạm vi; rollback có kiểm kết quả; nộp eval/trace/cost report. | `bundles-triggers`, `asset-bundles-cicd` và bài diagnose/rollback mới. |

“Deck ôn” phải là tập thẻ đã kiểm theo bậc/domain; không tự chuyển thẻ giữa deck vì ID phụ thuộc deck. Nếu app chỉ chọn cả deck, dùng phiếu/list ID để ôn phần phù hợp trước khi có hỗ trợ subset. Không nhân bản front ở deck mới để giả giữ ID.

## 5. Chuỗi mini-project và điều kiện qua bậc

Đề tài nối tiếp: **hồ sơ thiết bị và bảo trì**, dữ liệu tác giả sẽ tự tạo sau duyệt. Fixture thiết kế gồm ba thiết bị, 24 heartbeat hợp lệ, hai bản phát lại và hai input không hợp lệ (28 dòng raw), cộng sáu change event bảo trì có late version/delete/replay. Số lượng là oracle dự kiến cho fixture được viết đúng hợp đồng; chưa có lab hoặc dữ liệu đầu ra đã chạy trong lô blueprint.

| Mốc bậc | Đầu vào → sản phẩm / tiêu chí số | Bài kiểm và điểm nội bộ | Gợi ý nếu kẹt |
|---|---|---|---|
| `pro-b1-project` | Synthetic order lines + payment attempts + effective-dated customer → grain/key note, join an toàn, revenue/orders/AOV và reconciliation. Tối thiểu 100 order lines/100 attempts/20 customers; mọi tổng đối chiếu đến cent, mỗi order khớp không quá một customer version, rubric ≥16/20 và không lỗi grain/reconciliation. | Checkpoint riêng: 10 câu/12 phút trên phần đã học, ≥8/10; project rubric ≥16/20. | Chạy SQLite reference fixture, xem 2×2 fan-out, thu về một order rồi kiểm key/count; ôn modeling lesson và domain test. |
| `pro-b2-project` | Tái dùng mô hình B1, thêm nguồn raw → ingestion có schema/checkpoint/source lineage. Cùng tập file bất biến chạy hai lần không nhân raw đã nạp; giữ đủ 28 raw và sáu change input để xử lý ở B3, không âm thầm bỏ input lỗi. Có bài quyền/kết nối nguồn ngoài riêng. | 25 câu/30 phút domain 2, ≥80%; dự án ≥16/20, đối soát source/replay bắt buộc. | Phân biệt file identity, record identity và quyền; không xóa checkpoint để che lỗi. |
| `pro-b3-project` | Tái dùng raw B2 → clean/quarantine/latest-state và job điều khiển. Theo contract fixture: 24 clean + hai duplicate + hai invalid = 28; maintenance cuối giữ version mới và tombstone, chạy lại không làm sống lại key đã xóa. Có test quality/VARIANT/UDF, baseline/eval cho AI enrichment và case lỗi ngoài happy path. | 40 câu/50 phút domains 1/3, ≥80%; dự án ≥17/20, bắt buộc đúng replay/delete/schema. | Chạy một key qua các version trước, ghi state transition; phân biệt logical result với số physical commit. |
| `pro-b4-project` | Tái dùng B3, bổ sung region/PII giả → ma trận quyền, metadata và policy. Vai chỉ xem hai thiết bị thấy đúng 16 heartbeat; vai toàn bộ thấy 24 theo quyền đã cấp; vai không được đọc phải bị từ chối, không chỉ trả bảng rỗng do filter ở client. Có kiểm field nhạy cảm và bản sao/retention. | 30 câu/40 phút domains 6/7, ≥80%; dự án ≥17/20; một đường vượt quyền làm chưa đạt. | Thử trực tiếp backend bằng vai bị hạn chế; tách thiếu USE/SELECT, policy và mask trước khi sửa. |
| `pro-b5-project` | Tái dùng B4 → dashboard đối soát, alert, query profile và thí nghiệm một thay đổi hiệu năng. Kết quả/quyền giữ đúng, ít nhất ba run cùng scale/config, tách cold/warm; mỗi metric có mẫu số/nguồn. Dữ liệu nhỏ không bắt buộc phải nhanh hơn; kết quả không cải thiện vẫn được nếu phân tích đúng. | 35 câu/45 phút domains 4/5, ≥80%; dự án ≥17/20, không dùng metric thiếu để tuyên bố thành công. | Đọc plan/log trước đổi compute; tăng scale chỉ trong quota cho phép, ghi phần chưa đo được. |
| `pro-b6-project` | Đóng gói **chính pipeline B5** → test/release/repair/rollback, eval regression, trace commit→run→task→output và báo cáo usage/cost. Tất cả case nghiệm thu có kết quả; một case lỗi được tái hiện/repair; rollback có kiểm dữ liệu/quyền; không ghi 0 cho chi phí không quan sát được. | Mock đủ 9 domain, 60 câu/120 phút, mục tiêu nội bộ ≥80%; portfolio ≥18/20, không lỗi toàn vẹn/quyền chưa xử lý. | Tách lỗi dữ liệu, code, dependency và môi trường; dùng run/task ID, không “retry mọi thứ” để bỏ qua nguyên nhân. |

Mỗi dự án có checklist sáu mục: input/version cố định; oracle và số đếm; negative/replay case; output đối chiếu; quyền/usage/phần chưa kiểm; lỗi còn lại và lesson ôn. Học viên lưu bản đầu và bản sửa, không chỉ nộp ảnh “job xanh”. Câu quiz, rubric dự án và bằng chứng chạy thật được chấm riêng; grader stub hoặc trace giả không được tính là runtime platform đã đạt.

B5 cần thêm một **fixture benchmark có scale và oracle riêng**, ngoài bộ 24 dòng dùng kiểm đúng/sai. Đề nghị generator cố định seed với 10.000 thiết bị × 100 event = một triệu event, có skew/access pattern được ghi rõ; kiểm tổng/schema trước khi đo. Thí nghiệm phải có profile/scan/shuffle/state metrics phù hợp, ba run cùng điều kiện và nguồn usage, không dùng 24 dòng để tuyên bố đã tối ưu workload lớn. Scale cụ thể phải được chốt theo quota/môi trường trước chạy; nếu chưa chạy được thì ghi chưa kiểm benchmark, không nhận đạt phần hiệu năng bằng mô hình tham chiếu hoặc hạ dữ liệu rồi giữ nguyên kết luận.

**Ngoại lệ cần duyệt rõ:** goal yêu cầu mốc bậc là mock theo blueprint. Đề nghị B1–B5 dùng bài kiểm đúng phần đã học như bảng trên, chỉ B6 dùng full mock chín domain. Nếu bốc full mock ở B1 rồi dùng điểm để chặn qua bậc sẽ kiểm kiến thức chưa dạy. Nếu muốn diagnostic full mock đầu khóa, nó chỉ tìm gap, không là điều kiện qua B1. Mục tiêu 80% là nội bộ; không suy thành điểm đậu chứng chỉ.

## 6. Ngân hàng câu hỏi và difficulty

Đã đọc mục tiêu của từng câu trong 131 câu cũ để lập [bảng alignment](professional-existing-content-map.md): **51 câu chỉ dùng làm nền**, 80 câu là candidate theo outline; trong 80 có tám câu thuộc các target trùng đang chờ thay. Vì thế còn **72 candidate không trùng theo danh sách đã biết**, nhưng **0 câu đã được nghiệm thu Professional** trong lần ánh xạ này. Candidate vẫn cần sửa các phát hiện cũ, kiểm đáp án/giới hạn runtime và duyệt ID khi cần.

Không lấy 490−131 rồi coi mọi câu cũ đã dùng được. Mục tiêu pool dưới đây là 490 câu active Professional, mỗi domain ≥40 và đủ ba mức khó; đồng thời giữ nguồn nền/lịch sử theo quyết định riêng, không xóa câu để làm đẹp số.

| Domain / bậc | Target dễ/vừa/khó | Candidate có điều kiện (cùng thứ tự mức) | Sàn câu thêm nếu dùng được các candidate | Multi target / multi còn thiếu |
|---|---|---|---|---|
| code-processing / B3 | 16 / 48 / 16 | 2 / 15 / 5 | 14 / 33 / 11 = 58 | 12 / 11 |
| ingestion / B2 | 20 / 25 / 5 | 0 / 9 / 1 | 20 / 16 / 4 = 40 | 8 / 6 |
| manipulation / B3 | 12 / 36 / 12 | 1 / 8 / 0 | 11 / 28 / 12 = 51 | 9 / 9 |
| monitoring / B5 | 5 / 25 / 20 | 0 / 2 / 0 | 5 / 23 / 20 = 48 | 8 / 8 |
| optimization / B5 | 6 / 30 / 24 | 1 / 4 / 2 | 5 / 26 / 22 = 53 | 9 / 8 |
| security-compliance / B4 | 8 / 27 / 15 | 0 / 8 / 0 | 8 / 19 / 15 = 42 | 8 / 7 |
| governance / B4 | 6 / 22 / 12 | 0 / 1 / 0 | 6 / 21 / 12 = 39 | 6 / 6 |
| debug-deploy / B6 | 6 / 24 / 30 | 0 / 11 / 1 | 6 / 13 / 29 = 48 | 9 / 7 |
| data-modeling / B1 | 24 / 14 / 2 | 0 legacy candidates; 40 new accepted (24 / 14 / 2) | 0 remaining for B1 | 6 / 0 |

Tổng sàn ban đầu là **419 câu thêm** nếu 71 candidate legacy còn lại được sửa và nghiệm thu; Governance Q10 không còn được tính do premise sự thật sai và stem cần migration. Đã bổ sung 40 câu mới B1 và 40 câu mới B2; còn 339 câu theo kịch bản dùng đủ candidate hợp lệ. Nếu không dùng legacy nào thì còn **410 câu mới** trên pool mục tiêu 490. Tối thiểu 68 multi-select theo phân bổ bậc; B1 đủ 6/6 và B2 đủ 6/6 nếu dùng 2 multi legacy được review. Difficulty candidate cũ chưa phải độ khó thực nghiệm của Professional; không tự nâng nhãn để cân tỷ lệ.

| Bậc | Sàn câu thêm có điều kiện | Trong đó multi tối thiểu |
|---|---:|---:|
| B1 | 40 | 6 |
| B2 | 40 | 6 |
| B3 | 109 | 20 |
| B4 | 81 | 13 |
| B5 | 101 | 16 |
| B6 | 48 | 7 |

Tỷ lệ mục tiêu theo bậc: B1 60/35/5, B2 40/50/10, B3 20/60/20, B4 15/55/30, B5 10/50/40, B6 10/40/50 (% dễ/vừa/khó). B1 có phần khó nhỏ để đáp ứng yêu cầu cert “mỗi domain đủ ba mức”; không lấy pattern beginner cũ làm một tình huống khó Professional.

Modeling hiện không có candidate được đếm; cần nhiệm vụ về grain/layout/metric, không dùng câu “bronze là gì” lấp số. Governance có ít candidate và nhiều câu cũ về quyền trùng: phải tìm tác vụ khác nhau trong scope, không đổi tên nhóm/table để tạo đủ 40. Mỗi câu mới cần mục tiêu/tiên quyết/distractor mạnh nhất sai và đối chiếu các câu gần nhất; không tái tạo câu mẫu trong exam guide hoặc đề thi thật.

Phân bổ mock 60 câu theo guide: **14/7/7/6/9/5/3/6/3** theo section 1→9. Pool mỗi domain và số câu trên một mock là hai bảng khác nhau; thiếu pool phải được báo, không lấy câu từ domain khác để gọi là đúng blueprint.

## 7. Trùng, ID và lịch sử

[24 đề retire thẻ](card-retirement-review.md) và [16 đề thay câu trùng](duplicate-replacement-review.md) vẫn chờ duyệt. Riêng front `Repair run`: đề nghị giữ `dbx-jobs-production` #8 (`s_6394941867b664e8`), retire bản `dbx-key-facts` #33 (`s_680d13d963019821`) khỏi nội dung học active, giữ lịch sử. Không tự áp dụng qua việc chọn Professional.

Nếu duyệt 24 retire, số thẻ active dự kiến 211→187; key-facts 40→17 dưới khoảng 25–60 khuyến nghị. Không sinh tám thẻ filler để lấp. Cần duyệt cách giữ deck nền nhỏ/appendix hoặc thêm nội dung có mục tiêu mới trước khi nghiệm thu deck; target 23 deck và 400–960 thẻ thêm ở trên vẫn là dự toán, chưa giải quyết ngoại lệ này.

Giữ cả 211/131 ID hiện tại trong lô kế hoạch. Domain của file là neo sinh ID; domain hiệu lực có thể được đề nghị khác theo từng câu, nhưng không đổi tên file/domain anchor hàng loạt. Chuyển domain/đáp án/options hoặc blueprint vẫn có thể đổi cách đọc lịch sử dù ID còn nguyên, nên cần version/snapshot/retirement đúng phạm vi trước phát hành.

## 8. Runtime phải kiểm và phần code đề nghị riêng

| Nội dung | Bằng chứng hiện có | Cần làm trước khi nhận là đã kiểm thực hành |
|---|---|---|
| Delta log/MERGE/replay | Lab delta-rs và Spark/SQL tham chiếu đã có trong báo cáo review | Chạy chính cú pháp/feature của runtime Databricks đã chọn; không đổi nhãn receipt native thành platform. |
| Auto Loader, schema, managed pipelines/AUTO CDC, Jobs | Nguồn tài liệu và các phát hiện cụ thể; chưa có runtime platform | Fixture, input boundary, restart/replay, negative cases, version/compute/grants, run ID và output oracle. |
| UDF/VARIANT/AI functions/MV/Metric Views | Có nền SQL/Python/semantic/eval để tái dùng | Kiểm tính năng được hỗ trợ trong môi trường, chạy case success/error, schema/quality/usage; AI stub chỉ kiểm hợp đồng, không kiểm inference thật. |
| Connect/federation/OpenSharing/Clean Rooms | Có tài liệu và bước chuẩn bị | Kiểm connector/source/credential/quyền; Clean Rooms cần các bên có workspace phù hợp, không thay bằng hai bảng SQLite rồi gọi là đã chạy. |
| UC governance/ABAC/row/mask/purge | Có mô hình quyền/lab tham chiếu | Thử vai được phép/bị từ chối trên từng đường đọc và kiểm bản sao/retention trong fixture, không chỉ chụp UI grant. |
| Monitor/optimize/deploy/repair/cost | Có phát hiện và các mô hình tham chiếu | Run/profile/log thực, giữ baseline, fault injection, repair/rollback và báo phần thiếu nguồn đo. |

[Free Edition có giới hạn](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations); không hứa mọi lab Professional chạy miễn phí hoặc mọi feature khả dụng. [Clean Rooms](https://docs.databricks.com/aws/en/clean-rooms/) và [federation](https://docs.databricks.com/aws/en/query-federation/) có điều kiện môi trường/quyền riêng. Đây vẫn là nội dung bắt buộc của outline; không đổi thành “tùy chọn” để né phần chưa chạy. Khi không có môi trường thì ghi **chưa kiểm runtime**, giữ hạng mục mở; không tự tạo tài khoản, tăng quyền hoặc bật chi phí qua blueprint.

Đề xuất code, chưa thực hiện:

1. Chọn pool theo assessment map/bậc và báo thiếu; `createExam` hiện chỉ track/domain/count, không bảo đảm đúng bậc và còn cơ chế bù thiếu domain.
2. Tách câu nền khỏi pool Professional. `questions.active` và cơ chế retire đang có là đầu vào xem xét; seed upsert hiện không tự bật lại câu inactive, nhưng không được mặc định mọi câu nền đã retire. Không thêm field lạ vào YAML để bỏ qua bước thiết kế này.
3. Retirement thẻ phải khác thao tác `suspended` của người học, giữ FSRS state và đọc lịch sử. Chỉ ẩn khỏi một màn hình chưa loại hết trùng trong luồng học.
4. Version hóa payload/blueprint cần cho bài đang làm/đã nộp; giữ cách diễn giải response và domain cũ, không chỉ đếm ID.

## 9. Những điểm cần duyệt

- Duyệt sáu bậc/chín chapter, thứ tự tiên quyết và dự toán 198 giờ 30 cho người đủ đầu vào; triển khai B1 trước.
- Duyệt ngoại lệ mốc B1–B5 theo phần đã học, full mock ở B6; ngưỡng 80% chỉ là nội bộ vì không có pass mark chính thức để điền.
- Duyệt nguyên tắc giữ nguồn nền ngoài pool Professional và xử lý deck key-facts nhỏ; các old→new/retirement cụ thể vẫn phải chốt riêng, không mặc định đã được duyệt cùng blueprint.

Sau duyệt mới viết/sửa từng bậc, chạy thực hành và render nguồn cuối, rồi kiểm lại trùng/ID/difficulty. Bằng chứng kế hoạch: [proposal và mọi ID](practice/runtime-evidence/professional-blueprint-2026-12-05/proposal.json). Chưa có bậc nào được nhận là Professional đã hoàn tất.
