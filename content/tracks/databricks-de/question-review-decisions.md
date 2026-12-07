<!-- current-duplicate-proposals -->

**Trạng thái source ngày 2026-12-06:** đã áp dụng 82 sửa explanation/options, giữ stem và ID. Chưa áp dụng migration stem; **18 thay đổi old-to-new đang chờ duyệt** (2 sửa vấn đề sự thật + 16 câu thay để xử lý trùng ý), xem [bảng đề xuất](duplicate-replacement-review.md). Năm explanation đã áp dụng thuộc các câu được đề xuất thay sau này; nếu migration được duyệt, phải thay chúng cùng lúc. ID audit và root validation đạt; trùng ngữ nghĩa còn mở. Chưa seed/deploy. Tổng trong các lô bên dưới là lịch sử, không phải số còn chờ hiện tại.

# Quyết định sửa câu hỏi Databricks — đang chờ duyệt

## Historical Platform batch: tổng hiện hành 84 đề, 2 stem, 16 cặp trùng

Đã đọc 23 câu platform, hoàn tất lượt đọc đầu của toàn bộ 131 câu hiện có.
Thêm [16 đề sửa](platform-question-proposals.md), tất cả giữ stem/ID/answer/
type/difficulty; Q1 và Q3 sửa một option kèm explanation, 14 câu khác chỉ
explanation. Tổng **84 câu có đề sửa/2 stem chờ duyệt/0 đề áp dụng**.
[Registry hiện hành](practice/runtime-evidence/effective-question-proposals.json).

Bốn cặp mới: platform Q5/Q20, Q12/Q22, governance Q9/platform Q16 và platform
Q3/productionizing Q24. Tổng 16 cặp cần đề thay cụ thể cho câu sau và bảng
old→new được duyệt trước áp dụng. Riêng platform Q16 còn có “any UC-enabled
compute” quá tuyệt đối; cần giải quyết trong đề thay, chưa tạo một bản stem
tạm chỉ để sau đó bỏ lại khi dedup.

Hai stem concrete đang chờ vẫn chỉ processing Q6/governance Q10, bảng
[old→new](question-review-id-map.md) không đổi. 84 đề hiện hành chưa bao gồm full
replacement stems cho 16 cặp trùng. Một số câu trong cặp đã có đề explanation
tạm; khi thay stem phải supersede đề cũ, không áp lại sau bản thay. Chưa duyệt.
Các mục tổng bên dưới là lịch sử từng lô, không phải trạng thái hiện hành.

## Bổ sung Spark: tổng hiện hành 68 đề, 2 stem

Đã đọc processing Q15–27, thêm 13 câu, tổng 108/131 câu. Có
[10 đề explanation mới](spark-question-proposals.md), giữ mọi field khác và ID.
Tổng năm lô: **68 câu có đề sửa/2 stem chờ duyệt/0 đề áp dụng**.
[Registry hiện hành](practice/runtime-evidence/effective-question-proposals.json)
là bản hợp nhất, không dùng các con số tổng lịch sử bên dưới thay số hiện hành.
Bảng old→new hai stem vẫn không đổi.

Thêm cặp processing Q8/Q27 cùng quyết định explode: đề giữ Q8, thay Q27 sau
khi có đề cụ thể và duyệt old→new. Tổng 12 cặp đang chờ, chưa nhận trùng ý đã
xử lý. Các đề explanation của câu được thay sau này phải được supersede.

## Bổ sung Jobs/CI/CD: tổng hiện hành 58 đề, 2 stem

Đã đọc thêm 31 câu productionizing, tổng 95/131 câu. Có
[21 đề sửa](jobs-question-proposals.md), tất cả giữ stem/ID/answer/type/difficulty;
Q5 và Q25 còn sửa một option, 19 câu khác chỉ explanation. Chưa áp dụng.

Tổng bốn lô: **58 câu có đề sửa, 2 stem cần duyệt, 0 đề áp dụng**.
[Registry hiện hành](practice/runtime-evidence/effective-question-proposals.json)
ghi cả old/proposed/changed_fields. Bảng old→new hai stem vẫn là
[question-review-id-map.md](question-review-id-map.md); không có stem Jobs mới.

Thêm 3 cặp trùng: productionizing Q10/Q16, Q11/Q20 và ingestion Q20 /
productionizing Q2. Giữ câu đầu, cần đề thay cụ thể và duyệt old→new cho câu
sau trước sửa. Tổng hiện là 11 cặp cần xử lý; các cặp cross-bank không tính
hai lần, chưa nhận whole-track duplicate-free. Câu CDC-SCD2 productionizing
Q7 giữ vì kiểm cả history model ngoài ordering của ingestion Q21.

## Bổ sung governance: trạng thái hiện hành

Đã review thêm 24 câu governance, tổng 64/131 câu. Có
[12 đề sửa governance](governance-question-proposals.md): Q4 sửa option quá
rộng và explanation (giữ ID), Q10 sửa stem/explanation về sharing (đổi ID cần
duyệt), 10 câu khác chỉ explanation. Giữ answer/type/difficulty cho cả 12.

Tổng ba lô: **37 câu có đề sửa/2 stem chờ duyệt/0 đề áp dụng**. Registry
`effective-question-proposals.json` và
[bảng old→new](question-review-id-map.md) là trạng thái hiện hành; các mục tổng
của lô trước bên dưới ghi lại thời điểm từng lô, không thay con số hiện hành.

Q10 đang hứa “không sao chép vào hệ thống đối tác”; chia sẻ read-only không
ngăn recipient đọc và lưu dữ liệu. Đề đổi thành không cần duy trì exported
replica riêng cho partner. Đây là làm rõ ranh giới kỹ thuật ảnh hưởng tính đúng,
không tự coi được duyệt từ các lần đổi ID ở track khác.

Thêm 4 cặp governance Q4/Q14, Q6/Q20, Q12/Q21, Q11/Q23; đề giữ câu đầu,
thay câu sau bằng tình huống khác sau khi có đề cụ thể và phê duyệt old→new.
Cộng ingestion là 8 cặp đang chờ; chưa có đề thay stem cho các cặp này và chưa
đổi/xóa câu. Các đề explanation của câu được thay sau này phải được supersede,
không áp lại sau bản stem mới. Chưa nhận duplicate-free hoặc đổi target/domain.

## Bổ sung Lakeflow: tổng hiện hành

Đã đọc thêm ingestion Q14–26; tổng 40/131 câu đã có nhận xét. Có thêm
[11 đề explanation](pipeline-question-proposals.md), giữ mọi field khác và ID.
Tổng hai lô: **25 câu có đề sửa, 1 stem cần duyệt đổi ID, 0 đề đã áp dụng**.
Bản hiện hành hợp nhất tại
[effective-question-proposals.json](practice/runtime-evidence/effective-question-proposals.json).

Phát hiện bốn cặp trùng quyết định: Q2/Q17 (COPY retry), Q7/Q15 (AvailableNow),
Q6/Q24 (inferColumnTypes), Q9/Q26 (discovery). Đề nghị giữ câu đầu của mỗi cặp;
cần lập đề thay cụ thể cho câu sau và bảng old→new trước khi xin duyệt đổi ID.
Hiện chưa có đề thay stem cho bốn câu này, chưa áp dụng, không nhận duplicate-free.
Nếu sau này duyệt thay stem thì các đề explanation của câu đó phải được thay thế
trong registry hiện hành, tránh áp bản cũ sau bản mới.

## Lô đầu: Delta/ingestion

Lô Delta/ingestion đã đọc 27 câu: ingestion Q1–13 và processing Q1–14.
Đây là review phần kiến thức chung, chưa chốt Associate/Professional hoặc
blueprint. Chưa áp dụng bất kỳ đề sửa nào; không seed/deploy lô này.

## Giữ ID: 13 đề chỉnh explanation

Ingestion Q1, Q2, Q4, Q5, Q6, Q8, Q9, Q13; processing Q2, Q5, Q7, Q12,
Q14. Giữ nguyên stem, options, answer, type và difficulty. Các sửa đề xuất
làm rõ điều kiện bảo đảm xử lý, phiên bản runtime, retention và phạm vi API;
không coi các câu này đã nghiệm thu trước khi sửa và kiểm lại.

Xem [toàn văn 14 đề sửa](core-ingestion-question-proposals.md) và
[bản cũ/đề xuất có máy đọc](practice/runtime-evidence/core-ingestion-question-proposals.json).

## Processing Q6: cần duyệt đổi stem/ID

| ID cũ | ID đề xuất | Lý do |
|---|---|---|
| `s_d2975188bd2fdc0b` | `s_7921201046badef5` | Tuổi snapshot 10 ngày không đủ kết luận VACUUM đã xóa file cần đọc. Làm rõ file đã obsolete hơn 7 ngày và thực sự bị VACUUM xóa. |

Đây là sửa giả định ảnh hưởng tính đúng của đáp án, không chỉ chỉnh câu chữ.
Giữ options/answer/type/difficulty; thay stem và explanation như đề xuất.
Chưa có phê duyệt thay ID này. Các phê duyệt đổi câu của data-eng/en/fr/de
trước đó không bao gồm câu Databricks này.

## Hiện trạng đã kiểm

Script [record_core_ingestion_review.py](practice/record_core_ingestion_review.py)
đối chiếu toàn bộ 211 ID thẻ và 131 ID câu với kiểm kê ban đầu: **0 ID thay đổi**.
Nguồn thẻ/câu giữ nguyên hash. Một sửa trình bày Auto Loader đã phát hành trước
được ghi riêng; lô review này không sửa nguồn giảng dạy.

Không dùng quyết định đang chờ để tự đổi front “Repair run”, xóa thẻ, thay domain,
đổi mục tiêu chứng chỉ hoặc chạy migration.
