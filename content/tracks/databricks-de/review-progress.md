<!-- current-duplicate-proposals -->

## 2026-12-06 — đối chiếu lại nguồn Professional và blueprint

Đã mở lại trang chứng chỉ và theo đúng liên kết PDF ngày 09/10/2026. Guide vẫn ghi 9 section, 60 câu tính điểm/120 phút, có thể kèm câu không tính điểm và khuyến nghị một năm thực hành. Trang Professional còn mâu thuẫn: bảng có 10 mục, FAQ ghi 59 câu; trang ghi điểm đậu không công bố. Ghi chi tiết và liên kết tại `professional-exam-source-review-2026-12-05.md`; không đổi mục tiêu mock/ngưỡng nội bộ thành chuẩn thi.

Đối chiếu lại SHA hiện hành: cả 31 file nội dung nguồn khớp snapshot của blueprint; SHA proposal, blueprint và content map khớp receipt `verification.json`. Receipt xác nhận 48 mục đã ánh xạ, 131 câu có anchor gốc, 72 câu chỉ là candidate tái dùng có điều kiện và 418 câu là sàn thêm có điều kiện; chưa câu nào được nghiệm thu Professional. Bản kế hoạch vẫn chờ duyệt, không áp dụng vào YAML, không seed/deploy. `validate` và `content:check` đạt sau cập nhật tài liệu nguồn.

## 2026-12-05 — blueprint Professional đã lập, chờ duyệt

[Blueprint/track point](professional-blueprint-and-track-points.md) gồm sáu bậc/chín domain, giữ năm chapter ID cũ, đề nghị 102 lesson và 198 giờ 30 học/thực hành riêng cho người đủ đầu vào. [Ánh xạ đầy đủ](professional-existing-content-map.md) có 48 mục và từng câu trong 131 câu cũ: 51 câu nền, 80 alignment candidate, tám candidate thuộc target trùng, còn 72 candidate tái dùng có điều kiện; chưa có câu nào được nhận là Professional đã nghiệm thu. Pool mục tiêu 490, sàn thêm có điều kiện 418 câu/68 multi. Có ngoại lệ cần duyệt: B1–B5 kiểm phần đã học, B6 full mock 60 câu/120 phút; 80% là mục tiêu nội bộ, không phải pass mark công bố.

Kiểm nguồn/ID giữ nguyên cả 31 file, 211 thẻ/131 câu/19 lesson; validate/content:check exit 0. Không áp dụng domain mới, câu/thẻ retire, thêm field YAML hoặc chạy platform/D1. Runtime còn phải kiểm được ghi rõ; Free Edition không mặc định phủ mọi feature. Các đề sửa cũ, 24 retire thẻ/16 target câu trùng và 18 stem vẫn chờ quyết định riêng. HSK blueprint cũng còn chờ duyệt, không coi lần tiếp tục goal là tự động duyệt kế hoạch. Không seed/deploy; toàn goal chưa hoàn tất.

## 2026-12-05 — đã đối chiếu guide Professional mới

[Guide được trang chứng chỉ liên kết ngày 09/10/2026](professional-exam-source-review-2026-12-05.md) có chín section, 60 câu tính điểm/120 phút. Trang giới thiệu còn bảng mười mục và FAQ 59 câu; đã ghi khác biệt thay vì trộn số. Hai nguồn GET 200; script kiểm tổng tỷ trọng 100%, phân bổ mock 60 câu và giữ toàn bộ 31 nguồn/211 ID thẻ/131 ID câu. Chưa đổi config Associate hoặc áp dụng đề thay stem; tiếp theo lập blueprint Professional để duyệt. Không seed/deploy.

## 2026-12-05 — đã chốt Professional

Người dùng chọn **Data Engineer Professional**, thay mục tiêu Associate hiện có. [Quyết định và phạm vi tiếp theo](target-decision-2026-12-05.md). Cần kiểm guide Professional rồi trình blueprint/track point; chưa đổi schema/domain/path hoặc tự duyệt 18 stem đang treo. Các ghi chú “chờ chọn chứng chỉ” bên dưới thuộc lịch sử. Không seed/deploy.

Hiện tại: **95 đề xuất câu hỏi hiệu lực, 18 stem chờ duyệt**, gồm 16 đề thay câu trùng. Xem [bảng chi tiết và old→new](duplicate-replacement-review.md). Chưa sửa YAML, ID hiện hành không đổi; chưa seed/deploy. Các số trong phần lịch sử bên dưới thuộc từng lô trước.

# Tiến độ review Databricks

## 2026-12-04 — đã review chi tiết đủ19 path guides

Đã đọc và ghi nhận xét từng guide của5 chapters/19 lessons,475 phút học.
Toàn bộ nguồn hiện có đã qua lượt review đầu: **5 learn/38 step/16 check,
12 library,211 thẻ,131 câu,19 path guides**. Chưa sửa/nghiệm thu theo bậc.
[Review từng guide và code proposals riêng](path-lecture-review.md).

Các khoảng trống đã kiểm: cả19 lessons dùng key-facts;0 guide links tới5 learn;
0 chapter-checkpoint IDs;15 library resources nhưng5 lessons không có link
library;6 domain trong path, thiếu troubleshooting trong khi bank vẫn có câu.
Direct GET40 URL unique đạt200, không broken internal/deck/domain refs.
[Link audit](practice/runtime-evidence/path-link-audit.json).

Actual worker functions đã chạy bằng Node24 với source và in-memory D1 adapter:
19 lesson domain filters lấy được10 câu/test không timer; troubleshooting cũng
có test10. Hai mock45unique/5400s/pass70, counts3/9/10/7/5/4/7 theo blueprint
rounding. Hai mock lần này overlap17IDs, không gọi là đề độc lập. toLesson trả
learn_id=NULL cho19 source rows; thêm guide link trên object tạm chứng minh cơ
chế liên kết sẵn có hoạt động, chưa sửa guide thật.
[Biên nhận](practice/runtime-evidence/path-exam-check.json).

Code UI path chưa có nút test theo lesson.domain; Today chọn weakest domain
của track. Vì vậy backend fixture không phải kiểm workflow browser hoặc chứng
minh đã có chapter assessment. Bổ sung links/nút test/timed stage requirements
là proposals riêng, chưa thêm fields hoặc sửa app.

Vẫn chờ target Associate/Professional và blueprint được duyệt,84 đề sửa câu
(2 stem),16 cặp trùng,24 retire proposals, knowledge edits và managed runtime
verification còn thiếu. Chưa duplicate-free hoặc nghiệm thu toàn track; không
sửa source/IDs, không seed/deploy lô review.

Kiểm cuối path: validate/content:check exit0;211 ID thẻ,131 ID câu và19 ID
lesson path giữ nguyên so với kiểm kê. Hash31 file nguồn giữ đầu lô, chỉ sửa
trình bày Auto Loader đã phát hành trước khác kiểm kê gốc và được ghi riêng.
[Ledger](practice/runtime-evidence/path-review-ledger.json).

## 2026-12-04 — đã đọc lượt đầu toàn bộ learn/library/cards/questions hiện có

Thêm hai library cuối, 66 thẻ platform/key-facts và 23 câu platform. Tổng có
nhận xét chi tiết: **5 learn/38 step/16 check, 12 library, 211 thẻ và 131 câu**.
Đây là first-pass review, chưa phải nội dung đã sửa/nghiệm thu. 19 path guides
vẫn chưa qua review chi tiết trong các lô này.
[Review platform/cost/exam](platform-cost-lecture-review.md),
[66 nhận xét thẻ](platform-card-review.md).

Đã kiểm lại trang chứng chỉ và guide đang liên kết: thông tin Associate trong
nguồn vẫn khớp, không tự đổi thành Professional hoặc coi người dùng đã chọn
Associate. 70% là ngưỡng app, không điểm đậu chính thức. Mục tiêu vẫn chờ chốt.

SQL billing đã chạy trên DuckDB fixture, chỉ thay catalog name vì system là
tên reserved của engine này. Signed corrections cho net100DBU; lọc ORIGINAL
sai thành120; ví dụ giá tự đặt cho thấy join chỉ SKU ra130 thay vì56USD khi
join đúng effective intervals. Không truy vấn Databricks account, không gọi
đó là đo chi phí thật hoặc chạy nguyên SQL trên Databricks.
[Biên nhận và limits](practice/runtime-evidence/billing-reference.json).

Tổng hiện hành **84 câu có đề sửa, 2 stem chờ duyệt, 0 đề áp dụng**. Đã ghi
16 cặp câu trùng quyết định và 24 đề gộp/retire thẻ, chỉ rõ front/ID/canonical.
[Bảng thẻ](card-retirement-review.md),
[registry câu](practice/runtime-evidence/effective-question-proposals.json).
Nếu duyệt đủ24, active211→187 nhưng key-facts còn17 dưới sàn25; cần xử lý
deck/path trong blueprint, không thêm filler hoặc tự chuyển deck làm đổi ID.

Vẫn còn review 19 path guides, chốt target/blueprint, sửa kiến thức, xử lý
trùng và thiết kế retirement bảo toàn lịch sử, bổ sung thực hành/kiểm runtime
chưa có. Không coi đã duplicate-free hoặc nghiệm thu toàn track. Chưa sửa
teaching source, code/schema, ID, seed hoặc deploy lô review.

Kiểm cuối: `npm run validate` và `npm run content:check` exit0. Script đối
chiếu đủ211 ID thẻ/131 ID câu: 0 thay đổi; 31 hash nguồn giữ đầu lô. Chỉ một
sửa trình bày Auto Loader từ bản phát hành trước khác kiểm kê gốc, có biên nhận
riêng. [Ledger](practice/runtime-evidence/platform-review-ledger.json).

## 2026-12-04 — thêm Spark SQL/Structured Streaming

Review thêm hai library, 31 thẻ Spark và 13 câu processing Q15–27. Tổng đã
có nhận xét chi tiết: **5/5 learn, 38/38 step, 16 check, 10/12 library,
145/211 thẻ và 108/131 câu**. Cả bốn bank ingestion/processing/governance/
productionizing đã được đọc; bank platform còn ngoài phạm vi.
[Review từng nhóm ví dụ/câu](spark-streaming-lecture-review.md),
[từng thẻ](spark-card-review.md).

Native Spark4.3/Java21 local[2] đã thực sự chạy SQL và file streaming. Callback
ghi sink rồi bị chủ động làm lỗi, restart cùng checkpoint replay batch0:
append sink4rows/sum600; guarded sink2rows/sum300. Đã kiểm joins có duplicate,
rank/timestamp tie, explode/outer, NULL/CASE, array index lỗi ANSI và higher-order
NULL propagation. Không dùng Delta Spark plugin, DBR, UC, Auto Loader hoặc Photon.
[Biên nhận](practice/runtime-evidence/spark-processing-reference.json).

Lượt đầu runtime assertions đi qua nhưng ghi JSON lỗi datetime; đã sửa helper
và chạy lại exit0, giữ log cũ. Không dùng lỗi serialization để nhận runtime đã
có receipt trước khi chạy lại. Fixture tạm đã dọn; dữ liệu dự án/D1 không đổi.

Các phần cần sửa gồm watermark one-sided/event-time guarantee, complete-mode
state, conditional exactly-once, foreachBatch partial commit/replay, skip cả
change commit, broadcast/physical shuffle scope và window tie policy. Đã thêm
10 đề explanation giữ ID: tổng **68 đề/2 stem chờ duyệt/0 đề áp dụng**.
Processing Q8/Q27 trùng quyết định explode, cộng thành 12 cặp đang chờ đề thay
cụ thể và duyệt old→new. Chưa nhận duplicate-free.

Còn ngoài phạm vi đọc chi tiết: 2 library, 66 thẻ, 23 câu platform và 19 path
guides. Nội dung đã đọc vẫn có sửa và kiểm managed runtime chưa hoàn tất.
Mục tiêu Associate/Professional, blueprint và các thay đổi ID tiếp tục chờ chốt.
Không seed/deploy lô review.

Kiểm cuối Spark: `npm run validate` và `npm run content:check` exit0; đủ 211 ID
thẻ/131 ID câu giữ nguyên so với kiểm kê ban đầu. Hash 31 file nguồn giữ như
đầu lô; sửa trình bày Auto Loader của bản phát hành trước vẫn ghi riêng khi
so với kiểm kê gốc. [Ledger](practice/runtime-evidence/spark-review-ledger.json).

## 2026-12-04 — thêm Jobs/CI/CD; đã đọc chi tiết cả 5 learn hiện có

Review thêm Asset Bundles (7 bước/3 check), hai library, 27 thẻ và 31 câu
productionizing. Tổng phạm vi đã có nhận xét: **5/5 learn, 38/38 step, 16 check,
8/12 library, 114/211 thẻ, 95/131 câu**. Đây là first-pass review, chưa phải
nội dung đã sửa/nghiệm thu. [Từng bước/câu](jobs-cicd-lecture-review.md),
[từng thẻ](jobs-card-review.md).

CLI Databricks 1.29.0 thật, đối chiếu checksum release, đã tái hiện lỗi
notebook_path ../src nằm ngoài bundle root theo layout của bài. Bản tạm sửa
path qua lỗi đó, nhưng validate tiếp tục thử workspace mkdirs và bị loopback
fixture từ chối ghi (405). Cả hai validate exit 1; không báo thành công.
`bundle schema` exit 0 và YAML qua schema vẫn không bắt lỗi path/runtime.
Không dùng credentials/workspace thật, không deploy/run/destroy tài nguyên.
[Biên nhận và giới hạn](practice/runtime-evidence/bundle-cli-reference.json).

Workflow bài học đặt auth env chỉ ở deploy step nên validate trước đó thiếu
auth trên clean runner. Cần sửa cả giải thích validate không thuần offline,
production SP là recommendation, dev defaults có overrides, và run-if exclusions.
Không áp dụng kiến thức/ID khi target/blueprint vẫn chờ duyệt.

Tổng hiện hành **58 câu có đề sửa, 2 stem cần duyệt, 0 đề đã áp dụng**. Thêm
3 cặp trùng (taskValues, file arrival, DROP ROW cross-bank), cộng thành 11 cặp
đang chờ đề thay cụ thể/old→new. Chưa nhận duplicate-free.
[Đề sửa](jobs-question-proposals.md).

Còn ngoài phạm vi đọc chi tiết: 4 library, 97 thẻ và 36 câu, cùng 19 path
guides chưa review kỹ trong các lô này. Toàn bộ phần đã đọc vẫn còn sửa và
kiểm thực hành managed runtime chưa hoàn tất. Mục tiêu Associate/Professional
và blueprint tiếp tục chờ chốt; không seed/deploy lô review.

Kiểm cuối lô Jobs: validate/content:check exit 0. Script đối chiếu lại đầy đủ
211 ID thẻ và 131 ID câu với kiểm kê ban đầu: 0 đổi ID; 31 file nguồn giữ hash
đầu lô, ngoại trừ sửa trình bày Auto Loader từ bản phát hành trước được ghi riêng
so với kiểm kê gốc. [Ledger hiện hành](practice/runtime-evidence/jobs-review-ledger.json).

## 2026-12-04 — bổ sung Unity Catalog/governance

Đã đọc/review từng bước của learn Unity Catalog (7 step/3 check), một library,
28 thẻ và toàn bộ 24 câu trong bank governance. Tổng phạm vi có nhận xét chi
tiết: **4/5 learn, 31/38 step, 13 check, 6/12 library, 87/211 thẻ, 64/131 câu**.
[Từng bước/câu và thực hành](governance-lecture-review.md),
[từng thẻ](governance-card-review.md).

Các điểm cần sửa: ALL PRIVILEGES có exclusions; volume write cần cả READ/WRITE;
REVOKE ở bảng không tự hủy inherited/group access; lineage có giới hạn coverage;
dynamic view có use case riêng; sharing không ngăn recipient lưu dữ liệu đã đọc.
Chưa sửa nguồn giảng dạy khi mục tiêu/blueprint và các quyết định vẫn chờ duyệt.

Đã chạy Delta native constraints trên fixture tạm: CHECK từ chối batch có -1,
version/committed rows không đổi; CHECK quantity >= 0 cũng từ chối NULL trên
engine này; policy OR IS NULL chấp nhận NULL; NOT NULL từ chối NULL; thêm CHECK
vào bảng có dữ liệu vi phạm thất bại. Không phải kiểm UC GRANT/mask/lineage/sharing
hoặc Databricks SQL. [Biên nhận](practice/runtime-evidence/delta-constraints.json).

Tổng hiện hành **37 câu có đề sửa, 2 stem cần duyệt đổi ID, 0 đề đã áp dụng**.
Thêm 4 cặp trùng quyết định governance, cộng ingestion thành 8 cặp đang chờ
đề thay cụ thể và duyệt. Không nhận duplicate-free.
[Registry hiện hành](practice/runtime-evidence/effective-question-proposals.json),
[bảng old→new đang chờ](question-review-id-map.md).

Ngoài phạm vi đọc chi tiết còn 1 learn/7 step, 6 library, 124 thẻ và 67 câu.
Các phần đã review vẫn có sửa và kiểm chứng managed runtime chưa làm; những
con số này không phải số nội dung đã nghiệm thu. Mục tiêu Associate/Professional
và blueprint tiếp tục chờ chốt. Không seed/deploy lô review này.

Kiểm cuối: `npm run validate` và `npm run content:check` đều exit 0; script
đối chiếu lại 211 ID thẻ/131 ID câu với kiểm kê ban đầu, 0 thay đổi. Cả 31 hash
nguồn giữ nguyên so với đầu lô; sửa trình bày Auto Loader đã phát hành trước
được ghi riêng. [Ledger](practice/runtime-evidence/governance-review-ledger.json).

## 2026-12-04 — bổ sung Lakeflow và rà câu trùng ingestion

Đã review thêm learn Lakeflow (7 bước, 3 check), một library, 29 thẻ
ingestion/pipelines và ingestion Q14–26. Tổng phạm vi đọc chi tiết: **3/5 learn,
24/38 step, 10 check, 5/12 library, 59/211 thẻ, 40/131 câu**.
[Từng bước/câu và giới hạn](pipeline-lecture-review.md),
[từng thẻ](pipeline-card-review.md).

Đã kiểm AST ví dụ `_metadata`: bản nguồn lỗi xuống dòng, bản đề xuất bọc ngoặc
parse được. Python block library parse được nhưng còn thiếu dependency để tự
chạy; chưa chạy Lakeflow. PySpark 4.3.0 đang cài không có các decorator expect.
Không coi kiểm import/AST hoặc native Delta của lô trước là nghiệm thu Lakeflow.

Thêm 11 đề explanation giữ ID, tổng **25 đề sửa/1 stem chờ duyệt**. Phát hiện
4 cặp trùng ý trong ingestion: Q2/Q17, Q7/Q15, Q6/Q24, Q9/Q26. Chưa đổi/xóa
câu; chưa có đề thay stem mới cho bốn cặp này. Chưa nhận duplicate-free.

Ngoài phạm vi đã review còn 2 learn/14 step, 7 library, 152 thẻ và 91 câu.
Mục tiêu Associate/Professional, blueprint, sửa kiến thức và kiểm chứng managed
runtime vẫn chưa chốt. Lô này không sửa nguồn giảng dạy hoặc ID, không seed/deploy.

Kiểm cuối lô: validate/content:check đều exit 0; đối chiếu đủ 211 ID thẻ và
131 ID câu với kiểm kê ban đầu, 0 thay đổi. Hash 31 file nguồn giữ nguyên so
với đầu lô (sửa trình bày Auto Loader từ bản phát hành trước ghi riêng).
[Ledger và bằng chứng](practice/runtime-evidence/pipeline-review-ledger.json).

## 2026-12-04 — review kiến thức chung Delta/ingestion

Đã đọc và ghi nhận xét từng bước cho 2/5 learn (17/38 step, 7 check), 4/12
library, từng thẻ của deck Delta (30/211 thẻ), và 27/131 câu hỏi. Chưa gán bậc
hoặc nghiệm thu nội dung: mục tiêu Associate/Professional vẫn chờ chốt.
[Review chi tiết](core-ingestion-review.md),
[30 nhận xét thẻ](core-delta-card-review.md).

Đã chạy native Delta bằng delta-rs 1.7.0/pyarrow 26.0.1 trên dữ liệu tự sinh:
MERGE thiếu guard chèn DELETE của key chưa tồn tại, stale update ghi đè bản mới,
và update đến trễ làm sống lại key đã xóa. Bản tham chiếu giữ version/tombstone
chặn các trường hợp đó và replay cùng version không update dòng. Đồng thời
kiểm orphan Parquet không có log action, snapshot cũ và classic checkpoint.
Đây là API native tái hiện nhánh xử lý, không phải chạy nguyên SQL bài viết
trên Databricks. Chưa kiểm thực tế Auto Loader, Unity Catalog hoặc DBR.
[Bằng chứng thực hành](practice/runtime-evidence/delta-merge-reference.json).

Có 14 đề sửa câu: 13 explanation giữ ID, một stem processing Q6 cần duyệt
đổi `s_d2975188bd2fdc0b` → `s_7921201046badef5` để loại giả định sai về
VACUUM. [Các quyết định đang chờ](question-review-decisions.md). Chưa áp dụng.

`npm run validate` và `npm run content:check` đều exit 0. Script đối chiếu
211 ID thẻ/131 ID câu: 0 thay đổi. Cả 31 file nguồn khớp kiểm kê, ngoại trừ
một sửa trình bày Auto Loader đã phát hành trước và có biên nhận riêng.
Lô này không sửa nguồn giảng dạy, seed hoặc deploy.

Ngoài phạm vi lô này còn 3 learn/21 step, 8 library, 181 thẻ và 104 câu;
các bài đã đọc vẫn còn sửa đề xuất và kiểm chứng runtime chưa hoàn tất.
Chưa audit hết trùng ý, chưa xử lý front Repair run, chưa lập blueprint/mốc
bậc đã duyệt. **Toàn track chưa hoàn tất.**

## 2026-12-04 — render và sửa cách trình bày

Đã render mọi bước của cả năm learn ở desktop/mobile/dark: 114 trạng thái duy
nhất; kiểm motion 5/5 bài và render 12 library qua 36 lượt. Phát hiện tràn ngang
toàn trang ở Auto Loader bước 3, đã tách chuỗi code nội tuyến thành các đoạn gọi
hàm ngắn. Chỉ đổi một body, không đổi ý kỹ thuật, blueprint hoặc ID.
[Báo cáo phạm vi, lỗi trước/sau và bằng chứng](render-review.md).

Lượt chạy cuối không lỗi hình học/JavaScript/tràn ngang trang; đã xem ảnh mobile
toàn trang bước lỗi và contact sheet Auto Loader. Đây là sửa trình bày độc lập
với việc chọn Associate/Professional; chưa sửa các phát hiện kiến thức hoặc tạo
ngân hàng mới. Mục tiêu chứng chỉ vẫn chờ trả lời, toàn track chưa nghiệm thu.

## 2026-12-04 — Bước 0

Đã kiểm kê toàn bộ nội dung nguồn: 7 deck/211 thẻ, 131 câu theo bảy domain thực tế,
12 library, 5 learn/38 step, 5 chapter/19 lesson/475 phút học. Đã lưu hash từng
file và ID hiện có trước khi sửa. [Bảng kiểm kê đầy đủ](inventory-review.md).

Thiếu ít nhất 149 câu so với mức sàn 40/domain của goal; CI/CD chưa có câu khó.
Một nhóm front trùng Repair run chưa xử lý, không có stem trùng chính xác.
Chưa audit hết trùng ý. Cả năm chapter thiếu checkpoint cuối, chưa có các mốc
bậc/mini-project và giờ thực hành riêng theo yêu cầu.

Đã đọc một số bài/đoạn và ghi [phát hiện ban đầu](initial-review-findings.md),
gồm điều kiện exactly-once/foreachBatch, watermark, quyền truy cập và ví dụ chưa
tự chạy được. Chưa sửa bài giảng hoặc tự coi toàn bộ library đã review.

Đã đối chiếu trang chứng chỉ và guide hiện được trang liên kết; direct GET đạt
41/41 URL tài liệu, hai host example không truy cập. Chưa chạy thực hành trên
Databricks hoặc render năm learn. Không seed/deploy lô review.

**Đang chờ chốt mục tiêu:** giữ Data Engineer Associate hay đổi Professional.
Đây là câu hỏi Bước 0 bắt buộc trong goal-objective.md. Sau khi chốt sẽ lập
blueprint/track point và trình duyệt trước khi sửa nội dung theo từng bậc.
Chưa nghiệm thu track, chưa gán bất kỳ bậc nào là hoàn tất.


## 2026-12-06 — áp dụng review an toàn ID cho Professional

Đã áp dụng 82 đề sửa explanation/options giữ stem, answer, type, difficulty và ID; registry còn 2 stem factual đang chờ cùng 16 stem thay để xử lý trùng ý. Đã lưu bản gốc và receipt `practice/runtime-evidence/professional-no-id-proposal-application.json`.

Đã sửa ví dụ `_metadata` nối dòng sai cú pháp trong deck ingestion; AST parse đạt, front/ID giữ nguyên, có backup/receipt `practice/runtime-evidence/metadata-example-fix.json`. Đã thay bài tổng quan Associate lỗi thời bằng bài Professional theo exam guide PDF ngày 2026-10-09; pass score được ghi là chưa công bố và bài luyện không được gọi là dự báo đậu.

Đã cập nhật track thành Professional WIP, 9 domain weights và mapping domain cho 131 câu legacy/19 lesson (0 ID đổi); thêm 10 câu mới B1 đã được nghiệm thu. 131 câu legacy chưa tính là Professional. Kiểm URL đạt 41/41 HTTP 200. Path audit đạt kiểm liên kết/nguồn nhưng thiếu lesson domain `monitoring` và chưa có liên kết lesson learn. Root `npm run validate` và `npm run content:check` đạt. Render đạt 114 trạng thái sơ đồ và 36 lượt library; 20 khối Python trong library parse được. Practice local Spark chưa chạy được vì môi trường thiếu PySpark/JDK. Chưa seed/deploy.


## 2026-12-06 — batch câu hỏi B1 data-modeling

Đã thêm và nghiệm thu 40 câu mới trong `questions/data-modeling.yaml` (24 easy, 14 medium, 2 hard; 34 single, 6 multi). Đã so toàn bộ 131 stem legacy, rà 20 cặp tín hiệu similarity cao nhất và thay các câu trùng mục tiêu; exact duplicate/ID collision = 0. B1 modeling đạt 40/40 theo phân bổ difficulty/type. Chi tiết từng quyết định và distractor ở `practice/b1-modeling-question-review.md`; receipt `practice/runtime-evidence/b1-modeling-question-review.json`.

Đã hoàn thành 12 lesson trong chapter B1 platform, gồm lesson modeling 6 bước, labs có số liệu, mini-project và `platform-checkpoint`; đã thêm path domain `monitoring`. Thêm checkpoint cuối cho cả năm chapter source hiện có. Path audit sau đó có 33 lesson/1.015 phút, đủ 9 domain, không unresolved và tất cả 46 URL ngoài trả HTTP 200. Render đủ 6 bài learn qua React desktop/mobile/dark: 132 trạng thái, 0 lỗi hình học, 0 page error. SQLite fixture xác nhận totals, point-in-time join, AOV và tái hiện fan-out join. `npm run validate` và `npm run content:check` đạt; tổng nguồn 2,061 câu. Còn 450 câu nếu không chấp nhận legacy, ánh xạ lại 5 chapter sang blueprint 9 chapter, 18 đề stem đổi ID và managed Spark runtime. Local Spark chưa chạy vì thiếu PySpark/JDK. Không seed/deploy.

Đã bổ sung `practice/check_b1_modeling_project.py`, chạy được bằng Python chuẩn + SQLite. Fixture tạo 50 orders/100 order lines/100 payment events/25 customers/50 version rows; kiểm totals 15.000 cent, AOV 300 cent, mỗi order khớp đúng một customer version. Test cũng tái hiện raw join nhân dòng (200 rows, line revenue tăng từ 15.000 lên 30.000 cent). Đây là kiểm chứng quyết định mô hình trên fixture cục bộ, không giả làm kiểm thử Databricks/Spark.

Render lại toàn bộ 6 learn hiện có: 132 trạng thái desktop/mobile/dark, 0 lỗi hình học, 0 lỗi trang; đạt. Path guide có 33 lesson/1.015 phút sau khi thêm 12 lesson B1, Monitoring và 4 checkpoint chapter. Root validate/content:check đạt sau cập nhật câu hỏi/path.

## 2026-12-06 — B2 ingestion: source và fixture đã bổ sung

Thêm 7 lesson trong chapter ingestion để đủ 12: landing contract, chọn pattern, schema nguồn/đích, replay/lifecycle, discovery/scale, provenance và mini-project. Bài đọc `professional-b2-ingestion-playbook.md` chứa phần giải thích chi tiết theo quy ước path lesson chỉ giữ guide ngắn. Thêm 40 câu B2 đúng difficulty 20/16/4, trong đó 6 multi để cùng 9 câu medium + 1 hard legacy candidate còn hợp lệ đạt mục tiêu 50 câu/8 multi. Không đổi ID câu cũ. Governance Q10 không tính candidate vì premise factual sai và migration ID còn chờ.

`check_b2_ingestion_questions.py`: so 40 câu mới với 171 câu Databricks DE hiện có; exact stem 0, collision 0; top 30 lexical similarity signals đã triage thủ công, khác mục tiêu học hoặc khác phạm vi ứng dụng. Tỷ lệ chữ không được coi là chứng minh ngữ nghĩa; cần xem lại nếu đổi sang active exam pool. `check_b2_legacy_question_ids.py` giữ nguyên ID cả 26 câu ingestion và 23 câu platform so với Git HEAD (0 old-only/new-only). `check_b2_ingestion_project.py` đạt local SQLite: 28 raw, lần replay thứ hai thêm 0, 24 clean + 2 duplicate + 2 invalid, giữ đủ 6 change events và provenance. Đây không phải kiểm thử Databricks/Auto Loader runtime.

Path/link audit đạt 40 lesson/1.190 phút, đủ 9 domain, 54 URL ngoài HTTP 200, 22 resource nội bộ, unresolved 0. Render bài đọc trên app thật đạt desktop/mobile/dark (3 trạng thái, không lỗi trang/overflow); 13 URL trích trong B2 questions/library trả HTTP 200. `npm run validate`, `npm run content:check` và scoped `git diff --check` đạt sau batch. Chưa seed/deploy; B2 runtime và Part 6 tổng thể chưa hoàn tất.




## 2026-12-07 — B3 Professional hoàn tất source và render hiện hành

- B3 đã bổ sung bốn learn diagram, sáu bài library chi tiết, năm deck × 25 thẻ và 109 câu mới. Nội dung đang nằm trong hai chapter source cũ (`processing` 15 lesson, `productionizing` 17 lesson); chưa tái cấu trúc chúng thành chapter/domain theo blueprint. Toàn path hiện có 77 lesson/2.150 phút, bảy chapter source, đủ chín domain.
- Câu hỏi B3 đạt quota chính xác: code-processing 58 (14/33/11, 12 multi), manipulation 51 (11/28/12, 9 multi). Single-answer positions đã cân bằng. So với 211 câu Databricks còn lại: exact/normalized duplicate 0, ID collision 0, 295 lexical candidates; đã ghi các quyết định semantic đại diện và giới hạn trong `b3-question-semantic-review.md`. Không khẳng định mọi tín hiệu lexical đã được duyệt ngữ nghĩa.
- SQLite latest-state fixture đạt: 6 event, replay thêm 0, stale version bị bỏ qua, tombstone giữ nguyên, không hồi sinh key đã xóa. Đây không phải kiểm thử Delta/AUTO CDC/Structured Streaming hoặc Databricks runtime.
- App thật: 10 learn diagram × desktop/mobile/dark, 192 trạng thái, geometry/page error 0; 21 library × desktop/mobile/dark, 63 trạng thái, passed. Path/link audit: 77 lesson, 2.150 phút, 66 external URLs, 55 internal resources, đủ domain. Root `npm run validate` và `npm run content:check` đạt sau B4.
- B4 đã mở với 16 lesson theo hai chapter governance/security, mini-project/checkpoint cho mỗi chapter, hai bài library chi tiết, 50 thẻ mới ở hai deck, và render bài đọc đạt. Exact front duplicate 0; ba lexical candidates đã được triage theo mục tiêu. Còn bank 81 câu và learn/runtime review; chưa nghiệm thu B4. Part 6 còn B4–B6, tổ chức lại chapter theo 9 domain, review legacy, 18 migration câu đổi ID chưa duyệt, một nhóm card trùng `Repair run` chờ quyết định riêng, và managed Databricks runtime chưa có bằng chứng. Không seed/deploy.


## 2026-12-07 ? B4 source foundation reviewed

- B4 adds 81 questions (Governance 39; Security and Compliance 42) with the planned difficulty/type quotas; exact normalized duplicate stems: 0; stable ID collisions: 0. Similarity candidates: 115; the focused semantic review records the remaining lexical-triage limits. One overlapping ABAC change-evidence question was rewritten as an unexpected-mask root-cause case before the final checker pass.
- Added 50 cards in two reviewed decks; exact duplicate fronts: 0; three lexical candidates were triaged as distinct objectives. Added two B4 diagram lessons and linked them from the corresponding path lessons.
- Current UI render: 12 learn diagrams, 234 presentations across desktop/mobile/dark, 0 geometry issues, [] page errors; library: 21 articles, 63 presentations, pass=True. Path audit: 77 lessons, 2150 minutes, 66 external links, 55 internal library links; pass=True.
- Root `npm run validate` and `npm run content:check` both completed successfully after B4 changes. No seed, commit, push, or deploy. B4 has no managed Databricks workspace runtime receipt; Part 6 remains open for B5?B6, chapter reorganization, legacy review/migrations, the remaining duplicate-card decision, and runtime evidence.


## 2026-12-07 ? B5 monitoring/optimization foundation

- Added 20 path lessons across Monitoring and Optimization; both chapters end with a mini-project followed by a checkpoint. Current path audit: 97 lessons / 2,650 minutes, all 72 external references return HTTP 200, 57 internal library references and 11 guide-to-learn links resolve.
- Added a detailed B5 monitoring/query-profile/cost lab, two learn diagrams, and 25-card B5 deck. Deck checker found 0 exact fronts and 0 lexical candidates above its threshold when compared with 386 earlier cards.
- Local deterministic benchmark generated 1,000,000 events across 10,000 device IDs, replayed three full scans and three indexed selections with identical outputs. This is a Python local reference only; it does not test Spark, Delta, Databricks query profiles, or billing.
- Current-source React render: 14 diagrams / 276 states, geometry=0, page errors=[]; 22 library articles / 66 states, passed=True. Root validate and content:check completed successfully.
- B5 is not complete: 101-question bank at the blueprint quotas and its semantic/runtime review remain. B6, 9-domain chapter reorganization, legacy migrations/card decisions, and any managed Databricks runtime evidence also remain. No seed, commit, push, or deploy.


## 2026-12-07 ? B5 question bank source review

- Added 48 Monitoring and 53 Optimization questions (101 total) at the blueprint difficulty/type quotas; answer positions are balanced.
- `check_b5_question_bank.py` compared against 401 existing Databricks questions: exact normalized duplicate stems 0, ID collisions 0, 193 lexical candidates stored for audit. Focused semantic review resolved the identified high-risk overlaps; string similarity is not treated as a semantic verdict.
- Replaced cross-stage overlaps in Monitoring Q3/Q36/Q37/Q45 and Optimization Q44; no prior question IDs were changed.
- Root `npm run validate` and `npm run content:check` pass after the bank update. B5 source bank is complete; B6, chapter reorganization, legacy migration/duplicate decisions, and managed Databricks runtime validation remain open. No seed/deploy.


## 2026-12-07 ? B6 foundation started

- Added the 14-lesson `debug-deploy-b6` chapter, including the B6 mini-project and chapter checkpoint; path inventory is now 111 lessons / 3,000 minutes across 10 source chapters.
- Added the detailed release/repair/tracing/regression lab and a release-evidence learn diagram. Actual React render passed for the diagram (11 states, 0 geometry issues/page errors) and lab (3 states).
- `npm run validate` passed after the B6 source was added. The 48-question B6 bank, its duplicate/difficulty review, fresh root content checks, and full current-source render remain pending; this does not complete B6 or the full Professional track. No seed/deploy.


## 2026-12-07 ? B6 question bank reviewed

- Added 48 `debug-deploy` questions with difficulty 5/23/20 and 8 multi-select items. Single-answer positions are balanced 10 each.
- Checker compared against 502 existing Databricks questions: exact normalized duplicate stems 0, ID collisions 0; high-risk semantic overlaps with B4/B5 were revised and decisions recorded in `b6-question-semantic-review.md`.
- B6 source content is now present across path, questions, lab, and learn diagram. Root checks and current-source link audit still need rerunning; managed runtime and full nine-domain restructure remain open. No seed/deploy.


## 2026-12-07 ? B6 source checks complete

- `npm run validate` and `npm run content:check` pass on 2,440 project questions; Databricks track source now has 550 questions, 111 path lessons / 3,000 minutes, 23 library articles, and 15 learn diagrams.
- Path/link audit passes: 111 lessons, 73 unique external URLs, 57 internal resources, 11 guide-to-learn links, and no missing path domains.
- B6 render passes: 11 diagram states with 0 geometry/page errors; lab article renders in desktop/mobile/dark (3 states). Full-track completion remains false: chapter/domain restructuring, legacy review decisions, and managed Databricks runtime evidence remain.


## 2026-12-07 ? Nine-domain path reorganization

- Regrouped all 111 lessons from 10 source chapters into the nine Professional exam-domain chapters. Each lesson kept its existing domain and ID; ID-set receipt reports 111 preserved, 0 added, 0 removed.
- Path/link audit passes with 111 lessons, 73 external URLs, 57 internal resources, no missing domains. Root validate and content:check pass after regrouping.
- The old chapter groupings are documented in `professional-path-nine-domain-migration.md`. Remaining full-track work includes legacy duplicate/migration review, complete detailed library/learn review, and managed Databricks runtime evidence.


## 2026-12-07 ? Full Databricks UI render after nine-domain regrouping

- All current learn diagrams rendered: 15 diagrams, 291 desktop/mobile/dark states, geometry issues 0, page errors 0; pass=True.
- All 23 library articles rendered in desktop/mobile/dark (69 states); pass=True.
- Current source hashes are recorded in the receipts and `lecture-review-validation.json`. Remaining work is legacy duplicate/migration decisions, detailed content review issues from the current inventory, and managed Databricks runtime validation.


## 2026-12-07 ? Final chapter-key compatibility pass

- Code review found seed upserts chapter rows but does not delete stale rows. The nine regrouped domain chapters therefore reuse existing chapter keys; the newly created, never-seeded B6 key is removed from source. Lesson IDs remain unchanged.
- After this adjustment, `npm run validate`, `npm run content:check`, and the 111-lesson path/link audit pass. Full current-source React render passes for 15 learn diagrams / 291 states and 23 library articles / 69 states.


## 2026-12-07 ? Library usability review pass

- Inventory found missing explicit ?when not to use? guidance in many legacy articles and no practical example in several. Added topic-specific use boundaries across the current 23-article library and worked examples where absent; did not change article IDs or replace existing sections.
- Re-rendered all 23 articles in desktop/mobile/dark: 69 states, passed. This is a usability/content-structure pass; the ledger still correctly marks a full technical/factual review of every library and learn item as incomplete.
