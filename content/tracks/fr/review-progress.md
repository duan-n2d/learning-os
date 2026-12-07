# Tiến độ fr

## 2026-12-06 — follow-up review thư viện và nghiệm thu source hiện hành

Đọc kết quả semantic similarity trên toàn bộ 61 bài: hai cặp trên ngưỡng được giữ
riêng vì dạy hai bước/kỹ năng khác nhau; không có đoạn trùng nguyên văn từ 160 ký tự.
Phân tích theo từng bài và lý do giữ ở [library-similarity-review.md](library-similarity-review.md).

Sửa khoảng trắng bị dính trong dấu câu/số liệu của 42 bài (208 vị trí), chỉ là
copyedit trình bày; không đổi stem, front, slug, ID, đáp án hay mục tiêu dạy. Receipt
split gốc chứng minh nội dung nguồn được giữ trước đợt copyedit; kiểm hiện tại xác
nhận lại 19 cặp phần chính/phần nối, hash section, 40 liên kết path, 0 phần lặp và
61 bài nằm trong dải 487–900 từ. Xem `practice/runtime-evidence/library-split-check.json`.

Render lại toàn bộ 61 bài trên ứng dụng: desktop/mobile/dark đạt 183 trạng thái,
không lỗi trang, tràn ngang hoặc lỗi ảnh; 16 sơ đồ/246 trạng thái và 16 motion check
đạt. Hash source khớp từng file hiện tại. `check_card_review.py` xác nhận đủ 623 thẻ
gốc được review, 0 front ID gốc mất; `check_a1_structure.py`, `check_a2_structure.py`,
`check_b1_structure.py`, `check_b2_structure.py` và `check_library_split.py` đạt.
Direct GET 36/36 URL hiện dùng trả HTTP 200; không coi HTTP 200 là xác minh toàn bộ
nội dung nguồn. `scripts/seed.mjs --check` và `scripts/content-report.mjs --check`
đều đạt, exact duplicate article groups = 0. Không seed/deploy.

**Còn quyết định riêng:** Writing Q1/Q5 là cặp có khả năng trùng cùng nhiệm vụ kể
chuyến đi. Đề xuất old→new nằm trong `question-semantic-review.md`; chưa đổi stem/ID
do chưa có duyệt riêng. Các review khác của FR đã xong; plan tiếp tục sang ZH trong
khi mục này chờ quyết định.

## 2026-12-06 — hoàn tất xác nhận khả dụng URL hiện dùng

Thay PDF Jyväskylä trả 503 bằng tài liệu công khai của George Washington University về discours indirect. Quét lại đủ 36 URL duy nhất đang được path/library/learn dùng: 36/36 trả HTTP 200, đọc một chunk rồi hủy stream; không coi đây là xác minh toàn bộ nội dung nguồn. Bằng chứng: `practice/runtime-evidence/2026-12-06-source-recheck/final-source-links.json`. FEI vẫn có thể trả challenge body, không được tính là đã xác minh nội dung. Chưa seed/deploy.

## 2026-12-06 — render lại bài sau khi thay nguồn *dont*

Bài `relatives-dont-et-reference-b1` render lại trên app thật ở desktop, mobile và dark mode; cả 3 trạng thái không lỗi trang, không tràn ngang, nội dung hiện đủ. Bằng chứng/hash hiện tại: `practice/runtime-evidence/2026-12-06-source-update-render/article-render-results.json`. Bộ kiểm render được cập nhật để mock đúng schema endpoint liên kết nội dung; chỉ là fixture GET, không ghi D1. `validate`, `content:check` và `git diff --check` đạt sau cập nhật. Chưa seed/deploy.

## 2026-12-06 — kiểm URL hiện dùng

Quét 36 URL duy nhất của path/library/learn bằng GET trực tiếp, đọc một response chunk rồi hủy stream: 35 trả status200; giáo trình Jyväskylä về discours indirect trả503 và còn cần kiểm thủ công. Thay link Portail linguistique du Canada về *dont* (403) trong bài bằng fiche chính thức OQLF tương ứng; URL mới trả200, có nội dung phân biệt *dont/que*, `de`, `en` và đại từ sở hữu. Status200 chỉ xác nhận phản hồi HTTP; các trang FEI vẫn có thể trả challenge body và không được xem là nội dung đã kiểm. Bằng chứng ở `source-audit.md` và `practice/runtime-evidence/2026-12-06-source-recheck/after-oqlf-repair.json`.

Đã review/sửa nội dung và bài mẫu A1→A2→B1→B2. Toàn track:24 deck/763 thẻ,
268 câu,73 lesson/11 chapter,61 library,16 learn. Không seed/deploy.

| Bậc | Lesson / focus | Thực hành dự kiến | Quiz không lặp ID | Gate |
|---|---|---|---:|---|
| A1 | 21 /525 phút | khoảng25 giờ | 66 | 30câu/40phút,21/30 |
| A2 | 26 /650 phút | khoảng35 giờ | 78 | 30câu/45phút,21/30 |
| B1 | 13 /325 phút | khoảng25 giờ | 54 | 30câu/50phút,21/30 |
| B2 | 13 /325 phút | khoảng30 giờ | 54 | 30câu/55phút,21/30 |

Mỗi chapter kết thúc checkpoint12câu/15phút,đạt9/12. Mỗi bậc có project nối
tiếp,đạt≥6/8,không nhóm0 và đủ hồ sơ;quiz không bù sản phẩm thiếu. Tổng focus
1825phút/30giờ25 và115giờ thực hành là kế hoạch cho artifact,không lời hứa đủ
giờ để từ0 đạt CEFR. App chưa tự lọc bậc;form chọn thủ công theo ID.

B2 đủ9 library,45 thẻ,hai learn,54 quiz/một essay. Thư mẫu293 từ giữ báo giá
cũ24/2 và cập nhật25/2: A46€ vượt6€,B30€ thiếu2chỗ,C34€ đủ tiền/chỗ nhưng chưa
biết lịch/phòng. Không có phương án nào đã xác nhận đầy đủ. Đã tính lại ngân
sách,khả năng chứa,lịch,agenda90phút và các biên rubric bằng fixture giả định.

Đã tách19 bài A1/A2 vượt khung thành19 bài chính+19 phần nối tiếp,thêm40 liên
kết path mà không thêm phiên học. Hash ghép lại chứng minh không cắt nội dung
gốc sau chuẩn hóa xuống dòng. Mọi61 library hiện400–900 nhóm từ,mọi24 deck
có25–60 thẻ. Năm động từ A1 thiếu được thêm vào fr-verbs-1,giữ20 ID gốc.

Kiểm ID giữ623 thẻ/31 lesson/15 library/12 learn gốc,85/87 câu;đúng hai thay
thế được duyệt là ngoại lệ duy nhất. Không trùng front/stem chuẩn hóa;review
tương đương ý được ghi riêng,không suy từ exact-match rằng mọi paraphrase khác.

Render hiện hành:16 learn/246 trạng thái/motion16 bài,61 library/183 trạng
thái;hash và phủ viewport/bước được kiểm. Nghe/nói cần người học làm và được
đánh giá riêng,chưa có kết quả thi/ghi âm người học hoặc AI grading trong đợt
này. FEI có trang chặn đọc tự động,không tính challenge HTTP200 là tài liệu.

Tiếp theo zh→de rồi các track chuyên môn. Giới hạn và bằng chứng chi tiết trong
lecture-review-validation.json,source-audit.md và practice/runtime-evidence/.

## 2026-12-06 — semantic review ngân hàng câu hỏi FR

Quét cả 268 câu qua bốn domain; có 8 cặp candidate trong domain và 5 cặp cross-domain; đọc lại 13 cặp với stem, options/đáp án và explanation. Mười hai cặp là tác vụ khác hoặc bài đối chiếu có thao tác khác; cặp Writing #1/#5 có khả năng lặp cùng nhiệm vụ kể lại chuyến đi. Đề xuất thay Q5 old→proposed s_d38076486a021b1a → s_9f074050fc06af29; chưa đổi YAML vì thay stem sẽ đổi ID, đang chờ duyệt riêng. Xem question-semantic-review.md và practice/runtime-evidence/question-semantic-candidates.json. Candidate scan không chứng minh uniqueness toàn diện. Không seed/deploy.
# 2026-12-06 — dọn đoạn meta lặp trong thư viện và render lại toàn bộ

Rà lại các bài sau khi tách 19 bài dài: bỏ một câu meta được sinh lặp ở 19 bài nối tiếp và đổi nhãn link chung thành tiêu đề đúng của bài đích. Không bỏ nội dung giảng; `check_library_split.py` tái dựng đủ 19 nguồn chuẩn hóa, 0 teaching text bị mất, giữ 61 bài và 40 liên kết mới tới path. Quét đoạn văn chuẩn hóa dài từ 10 từ trở lên trên toàn bộ 61 bài hiện có 0 nhóm lặp chính xác. Đây không phải bằng chứng rằng mọi cặp nội dung tương tự về ngữ nghĩa đã được đọc lại đầy đủ.

Render trên app thật cho 61/61 bài ở desktop, mobile và dark mode đạt 183/183 trạng thái; không có lỗi trang, tràn trang hay lỗi tải ảnh. `check_current_render.py` xác nhận hash nguồn và toàn bộ learn/library hiện tại. `npm run validate`, `npm run content:check` đều exit 0; content check ghi nhận 0 nhóm bài trùng chính xác. Chi tiết và giới hạn ở `library-overlap-review.md`. Một cặp câu Writing Q1/Q5 vẫn chờ quyết định riêng; không sửa stem hay ID trong đợt này. Không seed/deploy.
