## 2026-12-07 ? ??i chi?u ?? c??ng DP-600 c? hi?u l?c 19/10/2026

??i chi?u Microsoft Learn study guide b?n ti?ng Anh ?ang c? hi?u l?c: Maintain 25?30%, Prepare 45?50%, Semantic models 25?30%. Tr?ng s? n?i b? 27/47/26 v?n n?m trong kho?ng ch?nh th?c. Ma tr?n t?ng objective t?i deck/library/learn v? c?c l? h?ng c?n ki?m ti?p ? [current-exam-outline-audit-2026-12-07.md](current-exam-outline-audit-2026-12-07.md). ?ng vi?n thi?u c?n ki?m b?ng n?i dung th?t: Visual query editor; OneLake integration t?ch Eventhouse/model; file-level control; PBIP v? reusable assets; DAX window/information functions. ??y m?i l? mapping ngu?n, ch?a ph?i review k? thu?t/nghi?m thu.

Kh?ng s?a deck/c?u/path/ID, kh?ng seed/deploy. C?n r? ng? ngh?a 11 c?m deck + 10 c?m question; ??i chi?u t?ng objective b?ng ngu?n Microsoft hi?n h?nh; b? sung coverage ch? sau khi x?c nh?n thi?u. Fabric live workspace v?n ch?a ???c ki?m.

# Tiến độ review Microsoft DP-600 Fabric Analytics Engineer

## 2026-12-04 — đối chiếu các cụm trùng ý và sửa xung đột proposal

Đã ghi quyết định pending cho [11 cặp thẻ và 10 cụm câu](semantic-duplicate-review.md), kèm từng keeper/archive ID nguồn. Giữ một Query Insights, impact, date-table prerequisites, Files/Tables, SQL RLS, model-column OLS, aggregation, V-Order, VACUUM-retention, OneLake-availability và RT hub; keeper còn cần sửa factual caveat, không nhận back hiện hành đạt chỉ vì được chọn. Nếu duyệt archive đủ11, source target291→280; lifecycle/OneLake/performance còn24/24/22 nên phải xử lý khoảng thiếu thật khi blueprint được duyệt, không bù thẻ lặp.

[Bảy proposal câu cụ thể](dedup-question-proposals.md) thêm bốn source questions và thay ba bản cũ vẫn gần trùng sau clarification. Registry hiện hành **91 câu nguồn duy nhất/21 stem**, không đếm chồng superseded versions. [Old→new mới](dedup-id-map.md) ghi rõ ba ID proposal trước bị thay. SQL predicate reference cho user EU/APAC total150; naïve JOIN mapping trùng cho250. Delta receipt đã kiểm trước được tái dùng với hash; không rerun vô cớ. DAX VAR/BLANK/model-role union dựa docs, chưa chạy DAX/Fabric.

[Review code archive](archive-code-review.md) xác nhận suspended card vẫn xuất hiện ở deck API/UI, DELETE cascade history, bỏ YAML không tự là retirement. Chỉ đề xuất cơ chế giữ IDs/history; chưa sửa app/schema/migration. `validate` và `content:check` exit0; 51 source hashes giữ nguyên,291 thẻ/148 câu/29 path source IDs không đổi. Gate Bước0 vẫn chưa được duyệt; không seed/deploy, không nhận đã hết trùng toàn track.

## 2026-12-04 — review 29 guide path và kiểm hàm tạo đề

[Nhận xét riêng từng lesson](path-lecture-review.md) đã gắn với đủ **29/29 guide**, giữ nguyên bốn chapter và mọi ID/guide/minutes/deck/domain nguồn. Có 29 resource library tồn tại, 73 external URL duy nhất GET200; không có checkpoint ID và không có resource `/learn/`. Các khoảng thiếu gồm prerequisite Python/SQL/M/Git/identity, bài quá tải, mốc năng lực và giờ thực hành riêng; còn phải xử lý qua blueprint được duyệt.

Hàm worker hiện hành chạy với source fixtures và DB adapter in-memory: ba short test/domain đều chọn10, không timer; hai mock đều40 unique IDs/6000 giây, domain11/19/10, pass70 nội bộ. Hai đề ghi ở lượt này giao11 IDs; không coi đó là tỷ lệ cố định hoặc đề độc lập. Kiểm history priority và domain lỗi400 đạt. **Không phải browser/live D1/learner assessment**. Hai lesson mock khai25 phút mâu thuẫn cấu hình100: chỉnh riêng hai slot này cho tổng725→875 phút, chưa gồm chữa bài/setup/practice; chưa áp dụng sửa minutes.

`validate`/`content:check` exit0; 51 source hashes giữ nguyên, 291 thẻ/148 câu và29 path IDs không đổi. Toàn bộ learn/library/card/question/path có **first-pass notes**, chưa phải đã sửa/đạt. Còn87 đề sửa/16 stem, thẻ trùng,237 thẻ thiếu example, rà trùng semantic và Fabric/DAX runtime. Đã hỏi duyệt Bước0 DP-600 để lập BLUEPRINT theo gate của goal-objective.md; **chưa nhận duyệt**, không coi câu hỏi gửi thành approval. Không seed/migration/deploy lô này, full_track_review_complete=false.

## 2026-12-04 — đọc xong nguồn learn/library/card/question hiện có

Lô cuối đọc **3 library, 81 thẻ và 23 câu**; [nhận xét từng bài/câu](remaining-content-review.md), [81 nhận xét từng thẻ](remaining-card-review.md). Cộng dồn lần đọc đạt **8/8 learn, 57/57 step, 24 check, 22/22 library, 291/291 thẻ, 148/148 câu**. Đây là first-pass có phát hiện pending, **không phải đã sửa xong/nghiệm thu**. Path 29 guide chưa được review hoàn tất; blueprint/track point vẫn chờ gate.

Official Microsoft Kusto.Language 12.4.1 parse/bind **20 ca**: trong 13 source snippets/đáp án, 12 không error, một code block ghép hai query có hai lỗi; đã kiểm hai query tách riêng nhưng chưa sửa library. Parser còn chấp nhận một biểu thức không đúng yêu cầu rolling range, nên không dùng parse success để nhận data correctness. Không chạy Kusto cluster/Fabric. Native Spark 4.3.0 kiểm count NULL=1 khác rate=0.25, NaN không phải NULL và empty rate=null; session stop/fixture dọn. 18 URL primary GET 200, kèm hash/thời điểm.

Có [18 đề sửa mới](remaining-question-proposals.md), gồm [một stem mới](remaining-id-map.md); tổng **87 đề sửa/16 stem pending**. Phát hiện một cặp thẻ Query Insights trùng mục tiêu, đề giữ Warehouse #22/ID `s_5262bb2060237467`, archive performance #16/ID `s_9669ba781ea597e9` sau duyệt. Toàn bộ nguồn còn **237 thẻ thiếu example**; inventory riêng đã ghi, không nhận schema pass là chất lượng nội dung đạt. Rà trùng ý toàn track chưa hoàn tất.

`validate` và `content:check` exit 0. Đối chiếu 51 source hashes và snapshot kiểm kê: **291 thẻ/148 câu giữ nguyên nội dung/ID**. Chưa áp dụng sửa kiến thức, chưa seed/migration/deploy lô này. Full_track_review_complete vẫn false; còn path/duplicate review, sửa được duyệt và Fabric/DAX runtime chưa kiểm.

## 2026-12-04 — review bảo mật và vòng đời

Đã đọc thêm **2 learn/15 step/6 check, 5 library, 51 thẻ và 39 câu Maintain**. [Nhận xét từng bước/bài/câu](security-lifecycle-review.md), [51 nhận xét thẻ](security-lifecycle-card-review.md). Phát hiện cần sửa gồm Region/UPN mapping không hợp nghĩa, quyền cộng dồn, giới hạn Test as role, nhầm paired-target ID với cùng ID giữa stage, và nhầm label classification với protection access-control policy. Mốc thay đổi quyền Git/pipeline ngày 28/02/2027 được ghi là tương lai, không nhận đang enforced ngày review này.

Tái dùng lab data-eng không sửa nguồn: **PostgreSQL 16.15** thực thi row filtering, 12 permission-denied checks và owner/FORCE/BYPASSRLS; cluster tạm, TCP tắt, đã stop/dọn. **Git native** trong repo tạm không remote tái hiện conflict/abort/revert; không push repo dự án. Đây là reference runtime, **chưa chạy Fabric T-SQL/OneLake, DAX, Entra hoặc XMLA**. 20 URL Microsoft GET 200, có thời điểm/hash; một lần thử sai đường dẫn private PostgreSQL runtime thất bại trước initdb được giữ receipt riêng trước lần đạt.

Cộng dồn **8/8 learn, 57/57 step, 24 check, 19/22 library, 210/291 thẻ, 125/148 câu** có lần đọc và phát hiện. [24 đề sửa mới](security-lifecycle-question-proposals.md) gồm sáu [stem old→new cần duyệt](security-lifecycle-id-map.md); tổng **69 đề sửa/15 stem pending**. `validate` và `content:check` exit 0; 51 source hashes giữ nguyên so lô trước, toàn bộ **291 thẻ/148 câu giữ nguyên nội dung và ID** so snapshot kiểm kê. Còn ba library, 81 thẻ và 23 câu ngoài coverage; còn rà trùng ý toàn track, sửa được duyệt, blueprint/track point và thực hành Fabric chưa kiểm. Không seed/deploy lô này; full_track_review_complete vẫn false.

## 2026-12-04 — review Direct Lake, refresh và performance

Đã đọc thêm **1 learn/7 step/3 check, 4 library, 52 thẻ và 24 câu**. [Nhận xét từng bước/bài và phạm vi kiểm](storage-refresh-review.md), [52 nhận xét thẻ](storage-refresh-card-review.md). Có lỗi factual về tình huống 2 tỷ dòng/F64 và mô tả VACUUM không còn snapshot nào tham chiếu; các claim RAM/ETL, refresh/freshness và security cần điều kiện cụ thể. Tài liệu Microsoft về một số tương tác SQL RLS/OLS có mô tả chưa thống nhất, đã ghi điểm cần test thay vì đoán.

Lab **delta-rs 1.7.0/pyarrow 26.0.1** thực hiện compaction 12→1 active file, giữ 12 dòng/tổng 78; pinned snapshot so latest, VACUUM riêng fixture và hai bảng ghi tuần tự. **11 ca M thật** qua PQTest/Mashup đạt, minh họa biên partition, late update/delete/date movement và aggregation không additive. Đây không phải Fabric/Direct Lake/DAX runtime; không nhận đã kiểm V-Order, folding nguồn hoặc refresh service. Fixture đã dọn; 14 URL primary GET 200 với hash/thời điểm.

Cộng dồn **6/8 learn, 42/57 step, 18 check, 14/22 library, 159/291 thẻ, 86/148 câu** có lần đọc và ghi phát hiện. [18 đề sửa mới](storage-refresh-question-proposals.md), gồm bốn [stem old→new cần duyệt](storage-refresh-id-map.md); tổng **45 đề sửa/chín stem pending**. `validate` và `content:check` exit 0. Script so với snapshot kiểm kê: toàn bộ **291 thẻ/148 câu giữ nguyên nội dung và ID**; hash toàn bộ nguồn bằng lô trước. Còn 2 learn/15 step, 8 library, 132 thẻ và 62 câu chưa thuộc coverage này. Chưa áp dụng sửa kiến thức hoặc blueprint, chưa nghiệm thu toàn track; không seed/deploy lô này.

## 2026-12-04 — review medallion, modeling, M và DAX context

Đã đọc thêm **2 learn/14 step/6 check, 4 library, 56 thẻ và 26 câu**. [Nhận xét từng bước, thư viện và giới hạn](modeling-context-review.md); [nhận xét 56 thẻ](modeling-context-card-review.md). Những điểm cần sửa gồm bronze không bảo đảm rebuild mãi, grain/bridge/filter path, Distinct không mặc định giữ dòng đầu, folding không là chuỗi cờ local đơn giản, và DAX rewrite phải giữ semantics.

Đã chạy **12 ca M thật** qua Microsoft PQTest 2.160.2/Mashup 2.160.29.0, executable Authenticode Valid/Microsoft; dùng literal tables và credential path riêng. Sáu test modeling/SCD2 data-eng tái dùng đạt, không sửa source data-eng. SQL reference kiểm tập Blue∩Red khác filter Red, joint-account total không additive và shipping ở line/order grain. **Chưa chạy DAX hoặc Fabric semantic model**, không dùng SQL reference để nhận đã kiểm engine DAX.

Cộng dồn **5/8 learn, 35/57 step, 15 check, 10/22 library, 107/291 thẻ, 62/148 câu** có lần đọc/ghi phát hiện. Có [14 đề sửa mới](modeling-context-question-proposals.md), ba [stem old→new cần duyệt](modeling-context-id-map.md); tổng 27 đề sửa/năm stem pending. `validate` và `content:check` exit 0; hash mọi nguồn vẫn bằng lô trước, nên toàn bộ 291 thẻ/148 câu vẫn giữ nội dung/ID. Còn ba learn/22 step, 12 library và các bank/deck ngoài phạm vi. Chưa áp dụng sửa kiến thức, chưa nghiệm thu toàn track, không seed/deploy lô này.

## 2026-12-04 — review nền tảng và ingestion, kiểm Spark cục bộ

Đã đọc/review **3/8 learn, 21/57 step, 9 check, 6/22 library, 51/291 thẻ và 36/148 câu**. [Nhận xét từng bài, phần thiếu và phạm vi kiểm](foundation-ingestion-review.md); [51 nhận xét thẻ](foundation-ingestion-card-review.md). Phát hiện đáng sửa: mọi workload không phải đều ghi Delta, trial không mặc định F64/đầy đủ, shortcut identity/cache có điều kiện, T-SQL không phải toàn bộ SQL Server surface, cast/dedup/join có thể làm hỏng dữ liệu.

Spark 4.3.0/JRE 21 cục bộ tái hiện cast ANSI lỗi trước filter, dropDuplicates không giữ latest, dimension trùng khóa làm doanh thu **19→31**. Bản kiểm dùng try_cast/quarantine/version window cho O1=12/O3=5/O5=2; dimension unique cho VN=17/Unknown=2. Đây là lab reviewer, chưa chạy Fabric, Delta writer/MERGE hoặc Warehouse T-SQL. 14 URL Microsoft GET trực tiếp đều HTTP 200, không dùng status để chứng minh mọi factual claim.

Có [13 đề sửa câu](foundation-ingestion-question-proposals.md), hai [stem old→new cần duyệt](foundation-ingestion-id-map.md): prepare-1 Q3 làm rõ identity path; prepare-2 Q24 thay câu gần trùng NOT ENFORCED bằng bài fan-out join. Chưa áp dụng sửa nội dung/taxonomy. Script đối chiếu toàn bộ **291 thẻ/148 câu: 0 sửa nội dung, 0 đổi ID**; nguồn khác chỉ có sáu sửa trình bày đã phát hành riêng trước đó. `validate` và `content:check` exit 0; Spark stop/fixture dọn, không seed/deploy lô này. Còn năm learn/16 library và phần bank/deck ngoài phạm vi; blueprint/track point và nghiệm thu toàn track chưa hoàn tất.

## 2026-12-04 — render và sửa trình bày

Đã kiểm toàn bộ learn/library hiện có và sửa các lỗi trình bày đo được. Đạt 171 trạng thái sơ đồ, 8 kiểm motion và 66 lượt library. Giữ nguyên ID; validate/content:check đạt. [Phạm vi và bằng chứng](render-review.md).

Chưa review hoàn tất kiến thức/thực hành hoặc nghiệm thu bậc. Blueprint vẫn chờ duyệt; không seed/deploy.

## Mốc kiểm kê ban đầu

Đã hoàn tất kiểm kê nguồn Bước 0 ngày 2026-12-04. Có 291 thẻ, 148 câu, 22 library và 8 learn. Xem [kiểm kê đầy đủ và khoảng thiếu](inventory-review.md).

Chưa sửa nội dung/ID, chưa review theo bậc hoặc nghiệm thu toàn track. Chờ duyệt kiểm kê trước khi lập blueprint/track point theo goal-objective.md. Không seed/deploy.
