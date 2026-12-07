<!-- supplemental-grammar-review -->

## 2026-12-05 — đã thay Writing theo duyệt

Đã áp dụng đề bảng tái chế thay câu Internet thiếu biểu đồ: `s_f842602ff68d6580` → `s_b83d033683a3e736`, giữ essay/difficulty 2. [Báo cáo, kiểm ID và render](approved-writing-table-review.md). Toàn track vẫn 295 câu; so đầu lô chỉ đúng một ID đổi theo duyệt, 294 ID còn lại giữ nguyên. Worker kiểm rubric delegation qua stub, UI nhập essay sáu chế độ đạt; validate/content:check exit 0. Không seed/deploy. Các dòng “Writing chờ duyệt” bên dưới thuộc lịch sử trước quyết định này; ngoại lệ Writing đã xử lý ở nguồn, còn nguồn ngoài chưa xác minh và nghiệm thu toàn diện.

Đã đối chiếu thêm **16 điểm ngữ pháp trong năm bài library** với chín trang British Council đọc được qua web. [Phạm vi và giới hạn](supplemental-grammar-review.md). GET trực tiếp tám URL bổ sung: 0/8 trả200; không thay kết quả 15/30 cũ. Đề Writing sau đó được duyệt và áp dụng ngày 2026-12-05; xem cập nhật bên dưới.

# Tiến độ review

## 2026-12-06 — nghiệm thu follow-up Part 2

Rà lại 51 bài library hiện hành sau các lượt tách nội dung: sửa văn bản tiếng Việt
bị mất dấu ở một số tiêu đề/đoạn giới thiệu và khôi phục khoảng trắng bị dính trong
các hướng dẫn, ví dụ và bảng số liệu. Quét lại nguồn không còn mẫu chữ bị thay bằng
`?`. Semantic similarity scan mới có 11 cặp trên ngưỡng 0.12; đã đọc từng cặp và
ghi lý do giữ riêng ở [library-similarity-review.md](library-similarity-review.md).
Không có đoạn trùng nguyên văn dài từ 160 ký tự.

Render nguồn hiện hành: 51/51 bài trên desktop, mobile và dark mode (153 trạng thái),
không lỗi trang/tràn; 12 sơ đồ có 252 trạng thái render/motion và không lỗi hình học.
Hash render khớp toàn bộ 51 bài và 12 learn source. `check_content_structure.py`
đạt 15 form/200 ID, 8 checkpoint, 1.350 phút học, 180 link nội bộ; không thiếu
reading ở thẻ từ vựng. ID audit đạt: 562 thẻ, 295 câu, 54 lesson; bảy ID cũ trong
baseline đổi theo migration đã duyệt, không ID mất ngoài manifest. Tám migration
khác nằm ngoài baseline window và được kiểm bằng hash stem/source hiện tại; không
được tính như delta của snapshot. `scripts/seed.mjs --check` và
`scripts/content-report.mjs --check` đều đạt. Không seed/deploy.

Sáu URL trả 403 trong lần GET trực tiếp vẫn được ghi là chưa xác nhận do access
control; các đối chiếu nội dung chọn lọc và bằng chứng HTTP nằm trong source review.
26 đề xuất copyedit stem sẽ đổi ID vẫn chưa được áp dụng; chờ quyết định riêng, bank
không đổi stem ngoài các migration đã duyệt. Kết luận hiện tại: không còn duplicate
đã xác nhận trong scope review; exact/semantic scan không thể chứng minh tuyệt đối
rằng mọi câu có thể có đều khác nhau.

## 2026-12-06 — sửa hai URL PDF IELTS đã lỗi thời

Đối chiếu trang chính thức IELTS, thay URL 404 của Writing Band Descriptors và Guide for Test Takers bằng URL CDN hiện được IELTS liên kết. Cả hai GET trả 200, `application/pdf`. Rà lại toàn bộ 36 URL hiện tại: 20 trả 200, 16 còn chưa xác nhận do chặn truy cập hoặc timeout. Bằng chứng: `source-audit.md` và `practice/runtime-evidence/2026-12-06-source-recheck-canonical/source-links.json`. Sửa ba tham chiếu trong learn; không đổi lesson/card/question ID; chưa seed/deploy.

Render lại toàn bộ sơ đồ EN sau cập nhật: 12/12 bài, 84/84 bước desktop, 84/84 mobile, 12/12 dark-mode cuối bài và 12/12 animation đạt; không có lỗi trang, tràn hoặc sai trạng thái so với YAML. Bằng chứng: `practice/runtime-evidence/2026-12-06-source-repair-render/render-results.json` (DOM/render kiểm trực tiếp, không ghi ảnh, fixture không ghi D1).

## 2026-12-06 — xác minh lại timeout URL bằng Node fetch

GET trực tiếp thêm một lượt cho cả 36 URL; đọc một chunk phản hồi rồi hủy stream. 10 URL timeout ở client trước thực ra trả HTTP 200. Tổng hiện tại **30/36 HTTP 200**; chỉ 5 URL Cambridge Grammar và trang AWL Wellington còn trả 403 trong môi trường này. Chúng được ghi “chưa xác nhận do chặn truy cập”, không coi là nguồn hỏng. Bằng chứng: `practice/runtime-evidence/2026-12-06-source-recheck-node-final/source-links.json`.

## Bổ sung 2026-12-04 — đối chiếu nội dung10 nguồn từng bị chặn GET

Đã đọc được10/15 URL qua dịch vụ tra cứu web và ghi rõ claim nào hỗ trợ bài
local, claim nào ngoài phạm vi. Gồm4 LearnEnglish, Wellington AWL,3 trang
TakeIELTS và2 PDF plan/map. 5 trang Cambridge vẫn chưa đọc được. Đây không là
một lượt GET mới: giữ nguyên kết quả direct15/30 và toàn bộ bằng chứng Chrome cũ.
[Bảng đối chiếu](source-content-review.md).

Không đổi teaching source,562 ID thẻ/295 ID câu hoặc URL; Writing Internet cũ
và đề thay vẫn chờ duyệt. Chưa nghiệm thu EN hoặc nhận mọi nguồn đã xác minh.
Không seed/deploy lô kiểm nguồn.

Kiểm cuối lô: validate/content:check exit0;562 ID thẻ/295 ID câu giữ nguyên,
hash teaching source không đổi. Lượt GET và Chrome cũ cũng giữ nguyên, không
ghi đè bằng kết quả web retrieval.

## Cập nhật 2026-12-04

Đã kiểm lại 30 URL: GET trực tiếp vẫn đạt 15/30; Chrome kiểm riêng 15 URL còn lại
gặp challenge 403 hoặc lỗi HTTP/2, chưa xác nhận thêm URL 200. Bằng chứng mới và
giới hạn nằm trong [source-audit.md](source-audit.md); không kết luận nguồn đã chết.

Đã lập đề thay cụ thể cho Writing ID `s_f842602ff68d6580`, dự kiến chuyển sang
`s_b83d033683a3e736`; chưa áp dụng vì đang chờ duyệt ngoại lệ giữ ID. Đề và lý do
trong [question-review-decisions.md](question-review-decisions.md). Chưa nghiệm thu
toàn track hoặc coi mọi nội dung tương tự là đã được loại bỏ.

## Cập nhật 2026-12-06

Lượt GET mới vẫn là 15/30 HTTP 200; 30 URL và SHA-256 trùng lượt 2026-12-04. Chỉ mục tìm kiếm chính thức trả trích đoạn cho năm URL Cambridge trước đây chưa đọc được, cho phép đối chiếu claim có giới hạn. Mở trang trực tiếp vẫn lỗi/403; không coi đây là xác nhận HTTP 200 hay đọc toàn trang. [Báo cáo claim và giới hạn](source-content-review.md#update-2026-12-06-cambridge-search-index-excerpts), [bằng chứng](practice/runtime-evidence/2026-12-06-cambridge-search-review.json).

Đề Writing `s_f842602ff68d6580` → `s_b83d033683a3e736` đã được duyệt và áp dụng vào teaching source ngày 2026-12-05; [báo cáo kiểm ID và render](approved-writing-table-review.md). Những câu “chờ duyệt” trong mục lịch sử 2026-12-04 mô tả trạng thái tại thời điểm đó. Track EN chưa nghiệm thu toàn diện; còn cần rà semantic duplicate toàn bộ và đối chiếu thêm claim ngoài năm trang trên. Chưa seed/deploy.

## Cập nhật shortlist semantic 2026-12-06

Rà 12 cặp điểm cao/domain trong candidate scan stem-only: xác nhận cặp vocabulary #3/#26 trùng cùng collocation `put pressure on public services`, grammar #10/#27 trùng cùng quy tắc phủ định `would rather`, và cặp grammar hai thì khác nhau #84/#90. Đã viết đề thay và tính ID dự kiến, chưa sửa bank/chưa seed vì cần duyệt từng old→new. Candidate scan có 506 cặp vượt ngưỡng; 458 cặp còn lại chưa được đọc thủ công. [Bảng cặp và đề thay](semantic-duplicate-review.md).

Phần nội dung EN đã được đưa lên từ commit `d0f148b`; bản phát hành `b74da4c` vừa
xử lý câu Reading cũ qua `active=0`, giữ ID/lịch sử. Đợt review tiếp theo này chỉ
sửa báo cáo/đề xuất và kiểm nguồn, không seed/deploy. Các ghi chú “chưa seed” dưới
đây mô tả thời điểm của các đợt review trước bản phát hành.

## Lịch sử review phần cốt lõi

Data-eng đã sửa nội dung chính bậc 1–5, review 53 bài đồng bộ và ghi upstream-fixes.
Ba cặp câu hỏi gốc trùng ý đã thay một câu mỗi cặp theo duyệt, có bảng old→new.
Được phép sửa trực tiếp bài đồng bộ;
không push sang repo gốc, không seed/deploy.

English đã triển khai phần cốt lõi năm bậc: **562 thẻ, 295 câu hỏi, 54 lesson path,
29 library, 12 learn**. Giữ ID gốc: 537 thẻ, 83/84 câu, 28 lesson, 12 library và
12 learn; một ID câu được thay theo duyệt, không có thay đổi ngoài danh sách. Thêm 25 thẻ, 200 quiz, 11 essay chuyên dạng, 26 lesson và 17 library.
Đã rà 84 câu gốc; sửa distractor/rubric/explanation, thay một stem Reading theo
duyệt để loại câu trùng ý. Manifest và script kiểm old→new đã có; chưa seed.

Kiểm hiện hành: 12 sơ đồ/180 trạng thái, 29 bài/87 trạng thái UI, sáu SVG tải đúng
hash; audio sample chính thức phát hết 64.13 giây ở tốc độ 1. Script kiểm 15 form,
200 ID, tám checkpoint, 98 link library và reading của toàn bộ thẻ lexical đều đạt.
`npm run validate` và `npm run content:check` đều exit 0. Chưa seed/deploy.

Nguồn HTTP còn 15/30 URL chưa xác nhận trực tiếp do 403/timeout; ghi riêng trong
source-audit.md. Writing cũ index 3 bị loại khỏi nghiệm thu vì thiếu hình/mốc chưa rõ.
Tiếp theo review rồi sửa fr theo A1 → A2 → B1 → B2, sau đó zh → de và track chuyên môn.
Đây là tiến độ từng track, chưa hoàn tất goal toàn bộ repository.


## B? sung r? c?u h?i v? c?u ch? ? 2026-12-06

?? ??i chi?u th? c?ng th?m 14 c?p ?ng vi?n tr?n c?c domain grammar, reading v? vocabulary. Nh?ng c?p g?n nhau ???c t?ch theo k? n?ng ???c ?o; v? d? grammar #4/#28 l?n l??t h?i tr?t t? ??o ng? sau *Hardly* v? li?n t? trong c?p *Hardly/Scarcely ... when*. Reading #31/#36/#40 l?n l??t h?i s? li?u tr?c ti?p, di?n ??t l?i trung th?nh v? ph?p suy lu?n t? l?ch 10+20+30 ph?t. Kh?ng x?c nh?n th?m c?p tr?ng trong m?u n?y; ph?n audit to?n bank v?n ch?a ho?n t?t.

S?a l?i kho?ng tr?ng/c?u ch? ? options v? explanation c?a vocabulary #65 v? reading #50; gi? nguy?n stem, n?n kh?ng ??i ID. `npm run validate` ??t sau s?a. Ch?a seed/deploy.


## B? sung scan semantic v? l?i stem ? 2026-12-06

Scan th? hai ???c l?u trong `practice/secondary_semantic_scan.py`; 69 c?p ???c xem th? c?ng (20 c?p x?p h?ng 13?32 trong m?i domain grammar/reading/vocabulary v? to?n b? 9 ?ng vi?n writing). Kh?ng t?m th?m c?p tr?ng ngo?i c?p grammar #10/#27 ?? ghi ? b?o c?o ch?nh. ??y l? ranking kh?c, kh?ng tr? v?o 458 ?ng vi?n ch?a xem c?a scan ??u.

Ph?t hi?n 11 stem Reading/Vocabulary c? l?i d?nh kho?ng tr?ng ho?c c?n l?m r?. B?ng hi?n t?i/proposed v? old?new IDs n?m trong `question-copyedit-approval.md`. Ch?a s?a c?c stem n?y v? ch?ng ??i ID; ?ang ch? duy?t. `full_track_review_complete` v?n false.


## S?a c?u ch? ng?n h?ng c?u h?i ? 2026-12-06

?? l?m r?/s?a l?a ch?n v? gi?i th?ch ? 20 c?u: Reading #46?48, #50?60; Vocabulary #61, #63, #65, #67?69. Kh?ng ??i stem, th? t? ho?c ch? s? ??p ?n. So v?i HEAD tr??c l? n?y, c? 179 c?u trong hai file gi? nguy?n stem ID v? answer index. B?ng ch?ng: `practice/runtime-evidence/2026-12-06-question-copyedit-check.json`. `npm run validate` v? `npm run content:check` ??u ??t; ch?a seed/deploy.


## 2026-12-06 — phục hồi lỗi mã hóa trong 20 câu đã copyedit

Rà sâu phát hiện một lỗi ở lô copyedit trước: một số options/explanations tiếng Việt đã bị thay ký tự dấu bằng `?`, dù stem và đáp án còn nguyên. Đã viết lại các trường options/explanation ở Reading #46–48, #50–60 và Vocabulary #61, #63, #65, #67–69 bằng UTF-8; giữ nguyên stem, thứ tự lựa chọn, answer index và ID. Bằng chứng đối chiếu với HEAD: `practice/runtime-evidence/2026-12-06-question-encoding-repair.json`. `npm run validate` và `npm run content:check` đều đạt sau khi sửa. Lượt này không seed/deploy. Lỗi này cho thấy validate cú pháp không đủ để bảo đảm câu hỏi hiển thị đúng; tiếp tục review trực quan/nội dung trước nghiệm thu.


## 2026-12-06 — mở rộng đối chiếu cặp ứng viên EN

Lượt secondary TF-IDF được mở rộng để lưu top 80/domain và rà đến rank 80 ở Grammar/Reading; toàn bộ 47 Vocabulary và 9 Writing candidates cũng đã được sàng lọc ở mức stem/mục tiêu học. Tổng cộng 216 cặp; không phát hiện cặp trùng mới. Các cặp Reading dùng chung passage nhưng hỏi dữ kiện/kỹ năng riêng. Đây không thay thế audit options/explanations và không làm giảm 458 ứng viên chưa rà của scan chính. Bằng chứng: `practice/runtime-evidence/2026-12-06-secondary-semantic-scan/`; `full_track_review_complete` vẫn false.


### Tiếp tục sàng lọc semantic — ranks 81–100

Đã xem thêm 20 cặp mỗi domain Grammar và Reading. Không xác nhận cặp trùng mới; các nhóm cùng passage kiểm tra dữ kiện/kỹ năng tách biệt (ví dụ ngày họp, sức chứa chưa nêu, vật cần mang, thời lượng và phí). Lượt secondary hiện bao phủ 256 cặp ứng viên, chưa audit mọi options/explanations; scan chính còn 458 ứng viên chưa rà độc lập.


### Tiếp tục sàng lọc semantic — ranks 101–120

Đã xem thêm 20 cặp mỗi domain Grammar và Reading; không có cặp trùng mới. Ghi chú một nhóm gần nhau về quy trách nhiệm hành động: dangling participial modifier so với vai chủ ngữ trong câu hỏi gián tiếp — có liên hệ nhưng là hai cấu trúc và nhiệm vụ khác nhau. Secondary pass hiện đã sàng lọc 296/403 cặp theo stem/mục tiêu; scan chính và kiểm tra options/explanations toàn diện vẫn còn mở.


### Tiếp tục sàng lọc semantic — ranks 121–140

Đã xem thêm 20 cặp mỗi domain Grammar và Reading; không phát hiện trùng mới. Trong nhóm thông báo câu lạc bộ, nhiều ứng viên dùng chung câu “không nêu số người tối đa”, nhưng từng câu hỏi yêu cầu dữ kiện khác (địa điểm, ngày, vật cần mang, phí, thời lượng) hoặc phân loại thông tin không được nêu. Secondary pass hiện bao phủ 336/403 cặp ứng viên; vẫn chưa thay thế scan chính hoặc audit chi tiết options/explanations.


### Hoàn tất screening lượt secondary candidates

Đã sàng lọc toàn bộ 403/403 cặp của secondary stem-only ranking: Grammar 147, Reading 200, Vocabulary 47, Writing 9. Lượt này không phát hiện cặp trùng mới. Đây chỉ là so sánh prompt/mục tiêu học; không đọc chi tiết options/explanations cho toàn bộ candidates và không xử lý 458 candidates còn lại của primary scan. Vì vậy `fully_duplicate_free` và `full_track_review_complete` vẫn false.


## 2026-12-06 — kiểm chứng lại hướng dẫn Listening theo format IELTS hiện hành

Rà lại bài `learn/listening-maps-mcq-traps.yaml` theo nguồn chính thức: IELTS thông báo rời format hoàn toàn trên giấy từ giữa 2026 nhưng lịch cụ thể khác theo thị trường; Listening trên máy có khoảng 30 phút + 2 phút rà cuối, paper practice lưu trữ có 10 phút chuyển đáp án; Writing on Paper chỉ áp dụng riêng phần Writing ở thị trường được chọn. Đã bổ sung ví dụ phân biệt thời gian mock trên máy với paper archive và gắn nguồn trong lesson note. Bằng chứng: `lecture-review-validation.json` / `latest_official_fact_recheck`. Chưa seed/deploy.


## 2026-12-06 — hoàn thiện bài overview band descriptors

Đã đối chiếu cấu trúc bốn kỹ năng, quy tắc rounding và rubric Speaking/Writing với nguồn IELTS chính thức. Bài trước liệt kê tiêu chí nhưng chưa hướng dẫn cách dùng descriptor để chẩn đoán; đã bổ sung ví dụ phân biệt Task Response với Coherence and Cohesion, giải thích Pronunciation không đòi xóa accent, dẫn PDF descriptors và thêm hai check về mốc .75 cùng tiêu chí Pronunciation. Lesson ID `ielts-overview-bands` được giữ nguyên. Bằng chứng chi tiết trong `lecture-review-validation.json` / `latest_band_descriptor_review`. Chưa seed/deploy.


## 2026-12-06 — rà sâu ba lesson ngữ pháp/từ vựng

Đã rà từng bước, ví dụ và checks của `conditionals-hedging`, `grammar-complex-sentences` và `collocations-paraphrasing`. Sửa các chỗ mất khoảng trắng sau dấu câu làm ví dụ/giải thích khó đọc; bổ sung một câu check paraphrase thực hành, bắt buộc giữ mức độ chắc chắn, phạm vi, đối tượng và thời gian. Giữ nguyên cả ba lesson ID. Bằng chứng trong `lecture-review-validation.json` / `latest_learn_detail_review`. Chưa seed/deploy.


## 2026-12-06 — review ba lesson Writing theo từng bước

Đã rà toàn bộ 7 bước và 3 câu tự kiểm của `task2-paragraph-peel`, `writing-task1-overview`, `writing-task2-structure-cohesion`. Sửa các từ dính liền và khoảng trắng dấu câu trong PEEL; làm rõ đây là khung luyện, không phải quy tắc chấm IELTS cố định, và ví dụ Riverside là giả định chứ không phải dữ liệu hiệu quả. Với Task 1, kiểm lại bảng giả định: A tăng 80 điểm phần trăm, B và C cùng tăng 55; câu overview phù hợp với các mốc. Lesson cấu trúc Task 2 đã đủ cách phân tích đề, giữ lập trường, phát triển đoạn, liên kết và tự rà; không cần sửa thêm. Rà front check trên cả 12 lesson phát hiện “Câu nào đúng?” trùng giữa collocation và grammar; đã làm rõ stem collocation hỏi cụm “___ a decision”, giữ nguyên options/đáp án. Giữ nguyên các lesson ID. `npm run validate`, `npm run content:check` và `git diff --check` đạt; chưa seed/deploy. Chi tiết ở `lecture-review-validation.json` / `latest_writing_detail_review`.


## 2026-12-06 — review bốn lesson Reading/Speaking theo từng bước

Rà đủ 7 bước và 3 câu tự kiểm của `reading-matching-headings`, `reading-skim-scan-tfng`, `speaking-part2-story`, `speaking-parts-frameworks`. Sửa các chỗ dính từ; thay check Matching Headings trừu tượng bằng đoạn ngắn có distractor chỉ khớp một chi tiết; làm rõ False cần mâu thuẫn cùng thuộc tính còn Not Given không được suy từ hành vi sang sở thích. Bài Speaking Part 2 có dàn ý từ khóa 1 phút nối với ví dụ kể chuyện; nhấn mạnh đây là minh họa, transcript không đo thời lượng/phát âm. Gắn nguồn IELTS chính thức cho dạng câu hỏi và thời gian thi.

Kiểm tra toàn bộ 12 lesson EN: 84 bước, 36 câu tự kiểm (một lesson có 4 checks, một lesson 5), ID lesson giữ nguyên, không còn front check trùng chính xác. Rà sơ đồ phát hiện hai bước liền nhau từng không đổi trạng thái ở IELTS overview và PEEL; đã thêm node/edge hợp lý để biểu diễn việc rà mẫu lỗi và quan hệ luận điểm đoạn với thesis. Đã render đủ 84 bước trên desktop và 84 bước trên mobile; sau chỉnh sơ đồ render lại 42 trạng thái của ba lesson bị ảnh hưởng. Không lỗi trang/API, không tràn ngang toàn trang; vùng cuộn ngang trên mobile đưa node thesis ra màn hình. Manifest: `practice/runtime-evidence/2026-12-06-learn-browser-render.json`; ảnh tạm ở TEMP, không đưa vào repo. `npm run validate`, `npm run content:check`, `git diff --check` đạt; chưa seed/deploy. Chi tiết sẽ nằm trong `lecture-review-validation.json` / `latest_reading_speaking_review`.

## 2026-12-06 — review chi tiết semantic EN, secondary ranks 141–150

Đã đọc cả stem, options, đáp án và explanation của 10 cặp Grammar + 10 cặp Reading. Không xác nhận thêm cặp trùng; các cặp cùng thông báo/biểu đồ hỏi dữ kiện hoặc phép suy luận riêng. Sửa câu chữ không đổi stem/ID ở Grammar #73/#84 và Reading #45/#62. Đối chiếu lại toàn track: baseline IDs được giữ ngoài đúng hai câu thay theo manifest đã duyệt; không có ID mất ngoài danh sách. Bằng chứng và giới hạn ở `semantic-duplicate-review.md` và `practice/runtime-evidence/2026-12-06-postreview-id-audit.json`. `npm run validate`, `npm run content:check`, `git diff --check` đạt. Còn ba cặp trùng đã xác nhận chờ quyết định, primary scan chưa rà hết và một số stem dính chữ còn chờ duyệt; chưa seed/deploy.

## 2026-12-06 — review chi tiết semantic EN, Reading ranks 151–160

Đã đọc đủ prompt, lựa chọn, đáp án và giải thích của 10 cặp Reading. Không có cặp trùng mới; đánh dấu một near-overlap về cùng ý “lợi ích xe điện phụ thuộc nguồn điện”, nhưng một câu hỏi suy luận còn câu kia chọn heading. Sửa explanation Reading #63 để phân biệt tỷ trọng với số chuyến tuyệt đối; giữ stem, lựa chọn và ID. Ghi thêm năm đề stem copyedit old→new (tổng cộng tám đề mới trong hai batch); chưa đổi ID khi chưa duyệt. Xem `semantic-duplicate-review.md` và `question-copyedit-approval.md`. Chưa nghiệm thu toàn EN; primary scan và ba cặp đã xác nhận còn mở. Không seed/deploy.


## 2026-12-06 — xác nhận ID sau đợt rà nội dung hiện hành

Chạy lại đối chiếu toàn track với baseline và manifest migrations đã duyệt sau các chỉnh sửa lesson/question không đổi stem. Kết quả: 537/537 card IDs gốc trong tổng số 562, 28/28 lesson IDs gốc trong tổng số 54, 12/12 learn IDs và 12/12 library IDs gốc còn nguyên; 82/84 question IDs gốc còn nguyên, hai ID bị thay đúng theo manifest được duyệt; không có ID bị mất ngoài manifest. Exact normalized front/stem vẫn bằng 0. Bằng chứng: `practice/runtime-evidence/2026-12-06-postreview-id-audit.json`. Điều này chỉ xác minh identity và exact match; không chứng minh semantic duplicate-free. Ba cặp EN đã xác nhận khác vẫn chờ quyết định; primary candidates chưa rà hết. Không seed/deploy.


## 2026-12-06 — review chi tiết semantic EN, Reading ranks 161–170

Đọc đủ 10 cặp gồm stem, lựa chọn, đáp án và explanation; không xác nhận cặp trùng mới. Các hàng cùng format/cụm từ nhưng hỏi kỹ năng hoặc dữ kiện khác. Không sửa câu nguồn trong batch này. Một số hàng lặp câu hỏi đã thấy ở rank trước nên số lượng là hàng trong ranking, không phải câu hỏi duy nhất. Primary scan và quyết định thay stem vẫn còn mở; không seed/deploy.


## 2026-12-06 — review chi tiết semantic EN, Reading ranks 171–200

Đã đọc đủ 30 cặp Reading ranks 171–200, cả options, đáp án và explanation; không xác nhận cặp trùng mới. Một số cặp lặp cùng notice/ngữ cảnh nhưng hỏi dữ kiện hoặc tác vụ đọc khác nhau. Ghi thêm bảy stem copyedit có lỗi dính chữ; tổng 15 đề xuất mới trong hai đợt bổ sung, 26 stem đang chờ duyệt nếu tính cả danh sách 11 trước. ID đề xuất mới đã được tính và dò collision; không sửa stem. EN vẫn chưa nghiệm thu semantic toàn bank. Không seed/deploy.


## 2026-12-06 — đối chiếu bổ sung theo task, options và đáp án

Chạy thêm một ranking theo prompt, options, đáp án và explanation; bỏ phần passage chung trước khi rank Reading. Các cặp gần nhất được đọc thủ công: #30/#31 bổ sung hai dạng chủ ngữ trong present simple (I + bare form; Lan + -s), không phải cùng một dạng cần thay; #49/#56 lần lượt kiểm tra tạo bị động và tránh thêm tác nhân không có căn cứ; Vocabulary #12/#24 kiểm tra hai bộ collocation khác nhau; Reading #68/#70 tính mức tăng và mức giảm tương đối. Không xác nhận cặp trùng mới ngoài ba cặp đã ghi. Đây là mẫu xếp hạng, không phải bằng chứng đã đọc hết 458 ứng viên primary.


## 2026-12-06 - full-field follow-up from task-level ranking

Reviewed ten Grammar and nine Reading pairs with complete prompts, choices, answers and explanations; no new duplicate was confirmed in that batch. Then reviewed the remaining leading Vocabulary candidates and Writing prompts. Two new semantic duplicates were found: Vocabulary #9/#20 (both test attribute X to Y) and Grammar #5/#60 (both test whose + noun identification). Grammar #60 was replaced only after the user approved the corrected old-to-new IDs; Vocabulary #9 remains unchanged pending approval. Reading #50/#57 are a near overlap around restrictive/non-restrictive relative clauses, but one asks the learner to interpret the comma contrast while the other selects a sentence for a stated subgroup; kept as complementary pending broader review. Writing prompts in the ranked sample are distinct. Exact-stem and ID collision checks are zero; full-bank semantic duplicate-free remains unproven. No seed/deploy.


## 2026-12-06 - applied approved Grammar #62 replacement

The task-level scan produced another confirmed duplicate: Grammar #17/#62 both test `which` in a non-defining relative clause. After approval, replaced #62 with a word-form task on `punctually`, recorded old-to-new `s_94fa51f8afcbf2d6` -> `s_a00b28ba17b76746`. Source-only; no seed/deploy. A further full-field scan batch (Grammar/Reading ranks 31-45) found no other duplicate; close pairs in Reading reuse passages but ask distinct evidence, inference, reference, or calculation tasks. See `semantic-duplicate-review.md`.


## 2026-12-06 - applied approved Reading #33 replacement

The next full-field Reading batch found a duplicate pair: #33 and #37 both asked where printed copies were available. After approval, #33 now asks for the total registration-email count, keeping #37 for the location fact. Recorded `s_e0bc80180995bb26` -> `s_db6030bc0e8f0737`; evidence is in `practice/runtime-evidence/2026-12-06-approved-reading-location-dedupe.json`. Reviewed remaining task-level candidate ranks 31-66 with complete fields; no further duplicate was confirmed in that batch. Source only; no seed/deploy.


## 2026-12-06 - completed current task-level candidate set

Full-field review is complete for the current ranking of 132 pairs: Grammar 36, Reading 65, Vocabulary 8, Writing 23. Four additional duplicates were confirmed (#9/#20 Vocabulary, #5/#60 and #17/#62 Grammar, #33/#37 Reading); three approved changes are applied, and #9/#20 is awaiting approval. No other duplicate was confirmed in this candidate set. The separate primary scan still has 458 candidates without full-field review, so whole-track semantic duplicate-free status is not yet proven. No seed/deploy.


## 2026-12-06 - current EN source URL recheck

Fresh direct GET checked 36 unique path/library/learn URLs: 18 returned HTTP 200, and 18 remain unconfirmed due to access controls or timeout. This is an HTTP access result only; it does not prove page content supports each lesson claim or that an unconfirmed URL is unavailable. Evidence: `practice/runtime-evidence/2026-12-06-source-recheck-current/source-links.json`. Browser content recheck could not run because Python Playwright is absent; previous selective content review remains on record.


## 2026-12-06 — Assessment map and lesson copy review

The structure audit found three IDs in EN-B2-GATE that had already changed through user-approved question replacements. Updated `assessment-map.md` to use the current IDs while preserving type, domain, and difficulty. All 15 forms and 200 mapped questions now resolve to current IDs. Evidence: `practice/runtime-evidence/2026-12-06-assessment-map-id-repair.json`.

Reviewed and corrected clarity/spacing issues in several lesson files, including IELTS overview, conditionals and hedging, Task 1 data examples, Listening timing, and Reading heading strategy. Lesson IDs were preserved. Rechecked all current lesson YAML through `seed.mjs --check`.

Fresh browser render of the current React diagrams covered all 12 lessons: 84/84 desktop steps, 84/84 mobile steps, and 12 dark-mode final states (180 states total). The run reported zero geometry issues, page errors, source/state mismatches, or page overflow; all 12 diagrams animated. The browser used a fixture for the content API and performed no D1 writes. Evidence and screenshots: `practice/runtime-evidence/2026-12-06-render-recheck/`. The refreshed structural audit passed and is recorded in `practice/runtime-evidence/2026-12-06-current-content-structure-audit.json`.

The mobile review confirms wide diagrams can be explored by horizontal scrolling and include pan-right steps where needed. This checks rendered layout, not physical-device behavior or full accessibility conformance.


## 2026-12-06 ? EN current stem-scan follow-up

Re-ranked current question YAML and full-field reviewed 19 new Grammar/Reading/Vocabulary candidates from ranks 13?20; five pairs were already reviewed. No new duplicate confirmed. Current candidate snapshot: 399 (143/200/47/9 by domain). The old 458-unreviewed figure belongs to a prior 506-candidate snapshot and is no longer a valid current remainder. Whole-bank semantic uniqueness remains unproven; no IDs or question source changed. Evidence: `semantic-duplicate-review.md` and `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-13-20.json`. No seed/deploy.


## 2026-12-06 ? EN stem-scan ranks 21?30

Full-field reviewed 24 new current Grammar/Reading/Vocabulary candidates and rechecked six pairs already reviewed. No new semantic duplicate. Combined with the previous batch, 43 new candidates were fully reviewed; whole-bank uniqueness remains unproven. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-21-30.json`. No source question or ID change; no seed/deploy.


## 2026-12-06 ? EN stem-scan ranks 31?35

Reviewed 15 candidate pairs in full. Found one new semantic duplicate, Vocabulary #49/#68; proposed old-to-new and replacement wording are recorded, but the new ID change is not applied pending approval. Grammar #10/#27 also remains a known unresolved pair. No question source changed. Evidence is linked from `semantic-duplicate-review.md`. No seed/deploy.


## 2026-12-06 ? EN stem-scan ranks 36?45

Reviewed 30 current Grammar/Reading/Vocabulary candidates in full; one pair was previously reviewed. No new duplicate was confirmed and no question source or ID changed. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-36-45.json`. No seed/deploy.


## 2026-12-06 ? EN stem-scan ranks 46?50

Reviewed 12 available candidates in full; one was the already-confirmed Grammar #84/#90 pair. No new duplicate found. Source questions and IDs unchanged. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-46-50.json`. No seed/deploy.


## 2026-12-06 ? EN stem-scan ranks 51?55

Reviewed ten Grammar/Reading candidates in full; one rechecked a previously reviewed pair. No new duplicate. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-51-55.json`. No question source or ID change; no seed/deploy.


## 2026-12-06 ? EN stem-scan ranks 56?65

Reviewed 20 Grammar/Reading candidates in full; three were rechecked from earlier review. No new duplicate. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-56-65.json`. No source question or ID changed; no seed/deploy.


## 2026-12-06 ? EN stem-scan ranks 66?75

Reviewed 20 Grammar/Reading pairs in full; two rechecked earlier comparisons. No new duplicate. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-66-75.json`. No source question or ID change; no seed/deploy.


## 2026-12-06 ? EN stem-scan ranks 76?85

Reviewed 20 Grammar/Reading pairs in full; three were rechecked from previous reviews. No new duplicate. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-76-85.json`. No source question or ID changed; no seed/deploy.

## 2026-12-06 ? EN stem-scan ranks 86?95

Reviewed 20 Grammar and Reading candidates in full; 0 had earlier pair-level evidence and were rechecked. No new semantic duplicate was confirmed. Same-passage Reading candidates test distinct retrieval, vocabulary, heading, or evidence-inference operations; Grammar candidates share related forms but require different transformations or interpretations. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-86-95.json`. No question source or ID changed; no seed/deploy.

## 2026-12-06 ? EN stem-scan ranks 96?105

Reviewed 20 Grammar and Reading candidates in full; none repeated an exact previously documented pair. One new semantic overlap was identified: Grammar Q13/Q77 test the same mixed-conditional target; recommendation and old?proposed ID mapping are recorded in question-review-decisions.md pending approval. Corrected spacing in three existing Reading items? options/explanations without changing any stem or ID. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-96-105.json`. No seed/deploy.

## 2026-12-06 ? EN stem-scan ranks 106?115

Reviewed 20 Grammar and Reading candidates in full; 0 repeated exact pairs were rechecked. No new semantic duplicate was confirmed. Repeated-passage Reading pairs test separate detail retrieval, reference resolution, heading choice, discourse function, or evidence limits; Grammar pairs test different structures or reasoning targets. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-106-115.json`. No question source or ID changed; no seed/deploy.

## 2026-12-06 ? EN stem-scan ranks 116?125

Reviewed 20 Grammar and Reading candidates in full; 0 repeated exact pairs were rechecked. No new semantic duplicate was confirmed. Reading items reusing passages ask for different details, reference resolution, modality, headings, or evidence classification; Grammar items target distinct structures and interpretations. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-116-125.json`. No question source or ID changed; no seed/deploy.

## 2026-12-06 ? EN stem-scan ranks 126?135

Reviewed 20 ranked Grammar and Reading candidates in full; 0 exact pairs were previously reviewed. No new duplicate appeared among these ranked pairs. A supplemental cross-rank check found one confirmed overlap: Grammar #85/#95 both test the subject of an introductory participle. Proposed copyedit/replacement with old?new IDs is in `question-review-decisions.md` and awaits approval; no question source or ID changed. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-126-135.json`. No seed/deploy.

## 2026-12-06 ? EN Grammar 136?143 / Reading 136?145

Reviewed 18 ranked pairs across the final Grammar ranks and Reading ranks 136?145; 0 exact pairs had prior evidence. One Grammar duplicate was confirmed: Q12/Q20 both test be used to + gerund. The keep/replace recommendation and old?new ID mapping are pending approval. No question source or ID changed; no seed/deploy. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-136-145.json`.

## 2026-12-06 ? EN Reading ranks 146?155

Reviewed 10 Reading candidates in full; 0 exact pairs had previous evidence. One duplicate was confirmed: Q82/Q99 use the same Writing record and repeat the same completion/comparability lesson. Proposed keep/replace and old?new mapping are pending approval; no source question or ID changed. Other same-passage tasks assess separate details or calculations. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-146-155.json`. No seed/deploy.

## 2026-12-06 ? EN Reading ranks 156?165

Reviewed ten Reading candidates in full; 0 exact pairs had earlier evidence. No new duplicate was confirmed. The candidates separate scoring scope from rubric thresholds, source retrieval from evidence classification, absolute counts from relative change, and initial performance from completion or transfer. The previously identified #82/#99 duplicate remains approval-pending and was not reclassified. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-156-165.json`. No source change, ID change, seed, or deploy.

## 2026-12-06 ? EN Reading ranks 166?175

Reviewed ten Reading candidates in full; 0 exact pairs had earlier evidence. No new duplicate was confirmed. The pairs separate evidence classification, percentage calculations, completion/time records, transfer, and confounder inference. The previously identified #82/#99 duplicate remains approval-pending and is not counted again. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-166-175.json`. No source/ID change; no seed/deploy.

## 2026-12-06 ? EN Reading ranks 176?185

Reviewed ten current Reading-ranking pairs in full; 0 exact positional pairs had evidence in the current follow-up ledger. No new duplicate was confirmed. Several pairs concern related assessment/data literacy but ask for separate decisions: score retrieval versus score conversion, source-measure selection versus claim scope, and logged completion versus per-task rubric thresholds. Prior independent-ranking reports contain related reviews but are not pair-mapped to this current snapshot. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-176-185.json`. No source/ID change; no seed/deploy.

## 2026-12-06 ? EN Reading ranks 186?195

Reviewed ten current Reading-ranking pairs in full; 0 exact positional pairs were already in the current follow-up ledger. No new duplicate was confirmed. Shared chart or passage contexts test distinct calculations, source details, evidence boundaries, or task-completion criteria. The earlier #82/#99 replacement proposal remains pending and was not counted again. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-186-195.json`. No source/ID change; no seed/deploy.

## 2026-12-06 ? EN Reading ranks 196?200

Reviewed all five remaining Reading candidates in the current ranking; 0 exact pairs had previous evidence in the current follow-up ledger. No new duplicate was confirmed. The shared club notice, chart and process contexts test different source details, calculations, or evidence-preserving decisions. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-196-200.json`. No source/ID change; no seed/deploy.

## 2026-12-06 ? EN Vocabulary full-field current ranking

Reviewed all 47 Vocabulary candidates in full. No new duplicate; three known pending duplicate decisions (#3/#26, #9/#20, #49/#68) were rechecked, with no source/ID change. See `practice/runtime-evidence/2026-12-06-stem-scan-full-field-vocabulary.json`. No seed/deploy.

## 2026-12-06 ? EN Writing full-field current ranking

Reviewed all nine Writing candidates in full; no duplicate prompt found. Full prompt/rubric evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-writing.json`. No source/ID change; no seed/deploy.

## Consolidated EN status — 2026-12-06

This section supersedes older candidate counts and HTTP snapshots above; dated entries remain as historical records. Current question bank: 295 items. The refreshed stem-based ranking has 399/399 candidate pairs full-field reviewed; the current task/options/answer/explanation ranking has 133/133 pairs full-field reviewed (Grammar 36, Reading 66, Vocabulary 8, Writing 23). A fresh normalized exact check found no duplicate stems or full-question payloads. These checks do not prove semantic uniqueness outside their candidate sets.

The latest reconciliation records the mixed-conditional group Grammar #13/#19/#77 and proposes replacements for #19 and #77; the expanded old→new approval list is in `question-review-decisions.md`. Other duplicate replacements and ID-changing copyedits remain pending their scoped approvals. No unapproved question ID or source edit has been applied.

Current unauthenticated direct GET evidence is 30/36 HTTP 200, with six 403 responses (five Cambridge pages and Wellington AWL). Official search-index excerpts identify those pages and support selected claims; this is not a direct HTTP 200 or full-page content check. Evidence: `practice/runtime-evidence/2026-12-06-source-recheck-node-final/source-links.json` and `source-content-review.md`.

`full_track_review_complete` remains false. No seed or deploy was run.

## 2026-12-06 — tách lab B2 dài thành ba bài nối tiếp

`b2-evidence-and-paragraph-lab` dài 2,196 từ, vượt chuẩn đọc 400–900 từ trong `content/README.md`. Tách nội dung thành ba bài nối tiếp: đọc bằng chứng (704 từ), chọn cấu trúc câu/họ từ (726), rồi đoạn đề xuất và mini-project (900). Giữ slug hiện có làm bài đầu; hai bài mới có slug riêng. Các section authored được chuyển, không chép trùng; thêm liên kết giữa bài, curriculum và lesson B2 tương ứng.

Render tại thời điểm đó: 31 bài ở desktop/mobile/dark, 93/93 trạng thái đạt, không tràn ngang, không page error; sáu hình Task 1 tải đúng và hash khớp file nguồn. Fixture render được bổ sung response `D1Usage` trạng thái unconfigured vì UI nay gọi API đó; không ghi DB. Bằng chứng: `practice/runtime-evidence/2026-12-06-b2-split-render/article-render-results.json`; before/after/hash bài: `practice/runtime-evidence/2026-12-06-b2-library-split.json`.

## 2026-12-06 — tách hai lab B3 dài

Lab B3 phản biện (1,721 từ) được chia thành ba bài: đọc bằng chứng (693), phát triển claim và đoạn mẫu (637), rồi thực hành/mini-project (553). Lab đảo ngữ/tường thuật (1,578 từ) được chia theo chủ đề: đảo ngữ (643) và tường thuật + bài tập (897). Các section được chuyển, không lặp; slug ban đầu của mỗi lab được giữ làm bài đầu/chủ đề chính. Thêm URL hai bài mới vào lesson B3 và curriculum; không đổi ID câu hỏi, thẻ hay lesson.

Render toàn bộ 34 bài ở desktop/mobile/dark đạt 102/102 trạng thái; 0 page error, 0 tràn ngang, cả 6 hình Task 1 tải và hash khớp. Bằng chứng: `practice/runtime-evidence/2026-12-06-en-library-render/article-render-results.json`; before/after/hash từng đợt: `practice/runtime-evidence/2026-12-06-b3-library-split.json`, `2026-12-06-b3-grammar-split.json`.

Kiểm lại sau split: exact duplicate article groups = 0; link library nội bộ 119 URL đều tồn tại; validate, content:check và `check_content_structure.py` đạt. Chưa seed/deploy. Các bài library khác vượt 900 từ còn ở vòng review sau; xem kiểm kê từ trong thư mục library.

## 2026-12-06 — tách bài câu điều kiện theo mục tiêu

Bài câu điều kiện (1,271 từ) được chia thành bài khung cơ bản (717 từ) và bài vận dụng trong lập luận, ngoại lệ, bài tập có đáp án (631 từ). Giữ slug `conditionals` cho bài khung; bài mới `conditionals-in-context-and-practice` được nối vào lesson B3 và curriculum. Các section được chuyển nguyên, không đổi ID thẻ/câu/lesson. Bằng chứng: `practice/runtime-evidence/2026-12-06-conditionals-library-split.json`.

Render hiện tại sau các lần tách: 41 bài × desktop/mobile/dark = 123 trạng thái, đạt; 0 page error, 0 tràn ngang, sáu SVG Task 1 tải đúng và hash khớp. Bằng chứng: `practice/runtime-evidence/2026-12-06-en-library-current/article-render-results.json`. Validate, content:check và `check_content_structure.py` chạy lại sau split. Không seed/deploy.


## 2026-12-06 — tách bài Speaking Part 1–2 và Part 3

Tách `speaking-parts-1-3` thành bài Part 1–2 và bài mới `speaking-part-3-pronunciation-lab`; giữ nguyên lesson ID, card ID và source article slug. Hai bài lần lượt có 798 và 646 từ, hướng dẫn phần tự thu/tự rà và nêu giới hạn không thể suy điểm phát âm từ transcript. Cập nhật `path.yaml` và `curriculum.md`. Lượt render khi hoàn tất split Speaking có 36 bài × desktop/mobile/dark = 108 trạng thái, 0 lỗi trang và 0 tràn ngang. Bằng chứng split và lượt render hiện hành ở `practice/runtime-evidence/2026-12-06-speaking-library-split.json` và `2026-12-06-en-library-current/article-render-results.json`. Chưa seed/deploy.

## 2026-12-06 — tách bài tổng quan thì và bài tự luyện

Tách `tenses-overview` thành phần tổng quan/chọn thì (504 từ) và `tenses-in-context-and-practice` (900 từ) về mệnh đề thời gian, lỗi thường gặp và bài tập có đáp án. Nối cả hai vào lesson `tenses-review` và cập nhật ánh xạ Bậc 1 trong curriculum; lesson/card/question ID không đổi. Sửa dính khoảng trắng ở ví dụ `since 2018`. Render hiện tại: 37 bài × desktop/mobile/dark = 111 trạng thái, 0 lỗi trang, 0 tràn ngang; 6 SVG tải và khớp hash. Chưa seed/deploy.

## 2026-12-06 — tách bài mạo từ nền tảng và ngữ cảnh

Giữ slug `articles-a-an-the` cho countability, a/an và the xác định (437 từ); chuyển phần mạo từ zero, cách nói khái quát/cụ thể, lỗi thường gặp và bài tập có đáp án sang `the-and-zero-article-in-context` (868 từ). Lesson `articles-practice` liên kết cả hai theo đúng thứ tự; cập nhật ánh xạ Bậc 1. Lượt render khi hoàn tất split có 38 bài × desktop/mobile/dark = 114 trạng thái đạt.

## 2026-12-06 — tách bài đọc B1 và dự án email

Giữ `b1-learning-and-editing-lab` cho đọc hiểu thông báo Riverside và glossary (606 từ), thêm `b1-email-writing-and-editing-project` cho mẫu sửa câu, tiêu chí email, tự chấm và gợi ý khi kẹt (620 từ). Lesson `b1-project` dẫn tuần tự cả hai. Trong bài email, mẫu hỏi sức chứa là câu hỏi chưa có đáp án; câu hỏi về thứ Ba được nêu là dữ kiện đã có trong thông báo. Lượt render sau split có 39 bài × desktop/mobile/dark = 117 trạng thái đạt.

## 2026-12-06 — tách bảng lỗi khỏi bài thực hành tự sửa

Giữ `vietnamese-learner-mistakes` làm bảng tra các nhóm lỗi (783 từ), chỉnh phát biểu quá rộng về người học Việt và làm rõ ví dụ giới từ theo ngữ cảnh. Thêm `b1-error-log-and-self-edit-lab` (703 từ) với quy trình 5 bước, hai đoạn mẫu có giải thích, nhật ký lỗi và giới hạn của tự nghe. Lesson `learner-errors` liên kết cả bài tra cứu và thực hành. Render hiện tại: 40 bài × desktop/mobile/dark = 120 trạng thái đạt. Chưa seed/deploy.

## 2026-12-06 — tách đọc line graph khỏi bài mẫu

Giữ `b4-task1-line` cho prompt, hình, bảng số liệu, kiểm tra đơn vị/xu hướng và cách nhóm claim (475 từ); chuyển model, bản dịch tiếng Việt, sửa lỗi phần trăm/điểm phần trăm và bài tự chấm sang `b4-task1-line-model-and-practice` (844 từ). Cả hai dùng chung bộ dữ liệu giả định; script xác nhận A +80, B/C +55 điểm phần trăm và render xác nhận SVG tải đúng hash. Lesson `task1-lesson` dẫn lần lượt cả hai. Render hiện tại: 41 bài × desktop/mobile/dark = 123 trạng thái đạt. Chưa seed/deploy.
## 2026-12-06 — tách bài Writing Task 2 Bậc 4

Opinion và Outweigh nay có ba bước riêng: hướng dẫn dạng đề, bài mẫu kèm dịch tiếng Việt,
rồi bài tự sửa/thực hành. Outweigh được làm rõ phép cân theo phạm vi, tác động và khả năng
giảm thiểu; bài tập nhắc không suy ra số liệu chi phí hay phát thải. Path B4 liên kết đủ sáu
bài mới/cập nhật. Render hiện hành sau phần tách B5 bao phủ 46/46 bài và 138/138
trạng thái desktop/mobile/dark; không lỗi trang hay tràn. Bằng chứng:
`practice/runtime-evidence/2026-12-06-en-library-current/article-render-results.json`.
`npm run validate`, `npm run content:check` và `check_content_structure.py` đạt. Chưa seed/deploy.

## 2026-12-06 — tách hồ sơ audio Bậc 5

Bài B5 ban đầu gộp Writing, Listening, Speaking và nghiệm thu trong 1.242 từ. Đã tách
phần Listening/Speaking và bundle sang `b5-listening-speaking-evidence.md`; hai bài hiện
lần lượt 647 và 753 từ. Path thêm tài liệu ở các lesson Listening, Speaking, mini-project
và checkpoint. Rà nguồn trực tiếp: trang British Council hiện có sample Plan/Map, answer
key và transcript; mở PDF xác nhận đúng bộ ba câu 1H/2A/3C. Thông tin rollout format IELTS
được ghi với thời điểm 5/3/2026 và caveat lịch tùy thị trường; không hứa mọi điểm thi có
Writing on Paper. Chưa seed/deploy.

## 2026-12-06 — thay các cặp trùng ngữ nghĩa đã xác nhận

Theo quyết định người dùng cho phép thay một câu mỗi cặp, đã thay 10 câu thuộc các
nhóm Grammar #10/#27, #84/#90, #13/#19/#77, #85/#95, #12/#20; Vocabulary #3/#26,
#9/#20, #49/#68; Reading #82/#99. Nhóm ba mixed conditional giữ #13, thay #19 và #77
bằng hai kỹ năng khác. Type/difficulty được giữ; ID old→new có trong
`question-review-decisions.md` và manifest. Đã cập nhật `assessment-map.md` cho các ID
thực sự được form tham chiếu.

ID audit hiện có 295 câu, không collision hoặc exact stem duplicate, đủ 10 old→new,
partner giữ còn tồn tại, type/difficulty giữ nguyên, không còn old ID trong assessment
map. Hai scan sau thay có 387 stem candidates và 128 task-level candidates; full-field
review các cặp liên quan và cặp mới trong ranking không phát hiện thêm trùng. Độ similarity
không chứng minh toàn bank không trùng; `fully_duplicate_free` vẫn false. Kết quả cuối:
`npm run validate`, `npm run content:check` và `check_content_structure.py` đạt; thư viện
render hiện hành đạt 46/46 bài và 138/138 trạng thái. Chưa seed/deploy.

## 2026-12-06 — rà lại 26 đề xuất sửa stem

Đọc lại stem, lựa chọn, đáp án và explanation hiện tại cùng 26 đề xuất old→new. Sửa ba explanation chỉ về khoảng trắng/cách diễn đạt trong Vocabulary #60/#62/#66; stem và ID giữ nguyên. Cải thiện hai bản nháp trước khi xin duyệt: Reading #66 bỏ đáp án “5” bị lộ trong stem và ghi rõ `dry and roll` là một node kết hợp; Reading #71 hỏi đúng yêu cầu mà các lựa chọn đang mô tả. 15/15 ID trong file JSON khớp chính xác stem mới, không collision; cả 26 old ID vẫn có, proposed IDs không có trong bank. Các stem nguồn vẫn chờ duyệt vì thay stem làm đổi ID. Bằng chứng: `practice/runtime-evidence/2026-12-06-question-copyedit-followup.json`; bảng chi tiết và đề xuất mới ở `question-copyedit-approval.md` và `question-copyedit-proposals-2026-12-06.json`. Không seed/deploy.


## 2026-12-06 — đối soát trạng thái ID câu hỏi EN

Manifest và source YAML xác nhận 10 thay thế trùng ngữ nghĩa đã được duyệt và áp dụng; bản đối soát mới tính lại old/new ID, partner, type và difficulty đều đạt. 26 đề xuất sửa stem trong `question-copyedit-approval.md` vẫn chưa duyệt; tính lại hash cho từng stem xác nhận cả 26 ID hiện tại còn nguyên, không áp dụng thay đổi. Validation JSON cũ đã được đồng bộ lại: các mapping đã duyệt không còn bị ghi là pending; semantic-duplicate-free toàn kho vẫn chưa được chứng minh ngoài phạm vi candidate scans. Bằng chứng: `practice/runtime-evidence/2026-12-06-current-question-id-reconciliation.json`. Không seed/deploy.


## 2026-12-06 — tách các bài library EN còn vượt 900 từ

Năm bài còn dài được chia theo mục tiêu học: Task 1 khung (672 từ) và số liệu/tự kiểm (530); Task 2 prompt/khung (521) và descriptor/tự sửa (689); mệnh đề quan hệ cấu trúc (614) và ý nghĩa/thực hành (539); linking devices (448) và dùng/sửa trong ngữ cảnh (539); dạng Reading cơ bản (532) và completion/matching/bằng chứng (461). Giữ slug bài gốc; các phần mới nối về bài chính và lesson hiện có. Thêm bài tự chọn dấu phẩy với dữ kiện hai trong năm báo cáo, tránh bài mới quá ngắn. Không đổi card/question ID hoặc nội dung bank.

Render toàn bộ 51 library × desktop/mobile/dark = 153/153 trạng thái, không page error/tràn; 6 hình Task 1 tải và hash khớp. `check_content_structure.py` đạt: 200 form IDs, 8 checkpoint, 1.350 phút học, 180 internal links, không thiếu lexical reading. `npm run validate` và `npm run content:check` exit 0. Hiện 51 bài nằm trong khoảng 400–900 từ. Không seed/deploy.


## 2026-12-06 ? ki?m l?i c?u tr?c v? render th? vi?n EN tr?n app hi?n h?nh

`check_content_structure.py` ??t: 15 form, 200 c?u ???c map v?o form, 8 checkpoint, 1.350 ph?t h?c, 180 li?n k?t th? vi?n, kh?ng thi?u lexical reading; 12 learn/180 tr?ng th?i s? ?? v? 51 library/153 tr?ng th?i. Render l?i 51 b?i qua React/Markdown/DOMPurify/CSS ? desktop/mobile/dark ??t 153/153, hash ngu?n hi?n t?i kh?p, kh?ng l?i trang/tr?n ngang; c? s?u SVG Task 1 ???c t?i v? hash x?c nh?n. Receipt: `practice/runtime-evidence/2026-12-06-current-library-render/article-render-results.json`; c?u tr?c: `practice/runtime-evidence/2026-12-06-current-structure/content-structure.json`. Kh?ng ghi DB, seed ho?c deploy.


## 2026-12-06 — applied approved stem copyedits

User approved all 26 proposed EN stem copyedits. Applied the exact reviewed new stems while preserving question type, difficulty, options, keyed answer and explanation. Recorded all old→new IDs in `practice/runtime-evidence/approved-question-migrations.json` and `practice/runtime-evidence/2026-12-06-approved-copyedit-migrations.json`; before snapshots are retained separately. ID audit confirms 0 unapproved removals. Root validate/content:check and EN content-structure checks pass. No seed/deploy.
