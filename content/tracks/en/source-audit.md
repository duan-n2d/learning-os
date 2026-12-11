<!-- supplemental-grammar-review -->

Đã đối chiếu thêm **16 điểm ngữ pháp trong năm bài library** với chín trang British Council đọc được qua web. [Phạm vi và giới hạn](supplemental-grammar-review.md). GET trực tiếp tám URL bổ sung: 0/8 trả200; không thay kết quả 15/30 cũ. Năm URL Cambridge được rà claim có giới hạn từ trích đoạn chỉ mục ngày 2026-12-06; xem phần dưới. Không sửa nguồn/ID trong lượt bổ sung này; Writing được duyệt và áp dụng ngày 2026-12-05.

# Kiểm nguồn tiếng Anh

## Kiểm lại GET ngày 2026-12-06

Lượt GET trực tiếp vẫn xác nhận **15/30 URL trả HTTP 200**. So với 2026-12-04, URL set và mọi status giữ nguyên; SHA-256 đầu ra giống nhau. 15 URL còn lại là chưa xác nhận HTTP 200, không phải kết luận nguồn đã chết. [Kết quả GET](practice/runtime-evidence/2026-12-06-source-recheck/source-links.json) · [So sánh](practice/runtime-evidence/2026-12-06-source-recheck/recheck-summary.json).

## Bổ sung ngày 2026-12-06: đối chiếu trích đoạn Cambridge qua chỉ mục tìm kiếm

Chỉ mục tìm kiếm chính thức hiện trả trích đoạn của cả năm URL Cambridge, đủ để rà có giới hạn một số claim được gắn nguồn. Mở trực tiếp trang vẫn thất bại và GET vẫn 403; vì vậy không đánh dấu các URL là đã xác nhận HTTP 200 hay đã đọc toàn trang. [Bảng đối chiếu claim và giới hạn](source-content-review.md#update-2026-12-06-cambridge-search-index-excerpts) · [Bằng chứng](practice/runtime-evidence/2026-12-06-cambridge-search-review.json).

Kết quả rà chọn lọc: trích đoạn hỗ trợ các quy tắc cốt lõi về conditional, modal passive, vị trí đại từ trong separable phrasal verb, cấu trúc reported speech và when trong mệnh đề thời gian tương lai. Trích đoạn trang grammar chưa xác minh riêng *look into*; mục từ Cambridge bổ sung hỗ trợ cách dùng `look into it`, nhưng không phải phân tích cú pháp toàn diện. Không có chỉnh sửa teaching source hoặc đổi ID.

## Đối chiếu nội dung qua dịch vụ web (2026-12-04), không thay kết quả GET

Đã mở và đối chiếu phạm vi claim chọn lọc ở10/15 URL từng không xác nhận HTTP200:
4 trang LearnEnglish, trang AWL Wellington,3 trang TakeIELTS và2 PDF của task
plan/map. 5 trang Cambridge vẫn chưa đọc được. Bảng claim/local-file/giới hạn
nằm trong [source-content-review.md](source-content-review.md).

Không chạy lại hoặc ghi đè GET/Chrome cũ; **lượt GET gần nhất vẫn15/30 đạt200**.
Web retrieval đọc được nội dung không cung cấp bằng chứng10 status200 trực tiếp
mới, không chứng minh tất cả phát biểu trong track hoặc thực hành người học.
Lượt rà ngày 2026-12-04 không thay teaching source, URL hoặc ID. Writing được duyệt và áp dụng ngày 2026-12-05. Không seed/deploy.

## Kiểm lại ngày 2026-12-04

GET trực tiếp vẫn xác nhận 15/30 URL trả HTTP 200. Đã kiểm thêm đúng 15 URL còn
lại bằng Chrome headless với context mới, không đăng nhập: 6 trang
Cambridge/Wellington trả 403 với tiêu đề `Just a moment...`; 9 URL British Council
gặp `ERR_HTTP2_PROTOCOL_ERROR`. Không có URL mới được xác nhận 200 trong lượt
trình duyệt này. Lỗi giao thức không chứng minh trang đã bị xóa, và trang challenge
không phải nội dung cần đọc. Không thay nguồn bằng URL phỏng đoán hoặc ghi đã kiểm
được chỉ vì tìm thấy tên nguồn.

Bằng chứng mới giữ riêng để không ghi đè lượt cũ:

- [GET trực tiếp](practice/runtime-evidence/2026-12-04-source-recheck/source-links.json).
- [Điều hướng trình duyệt](practice/runtime-evidence/2026-12-04-source-recheck/browser-source-links.json).

Hai lượt này kiểm khả năng truy cập HTTP, không thay cho việc đối chiếu nội dung
của từng nhận định. Danh sách cần kiểm thủ công vẫn là 15 URL trong bảng dưới.

Kiểm thêm HTTP/1 bằng cùng Chrome, chỉ thay giao thức để phân biệt lỗi HTTP/2
với khả năng truy cập nguồn: 10 URL trả 403 (6 Cambridge/Wellington và 4
LearnEnglish), 5 URL TakeIELTS timeout. Không xác nhận thêm URL 200; không đăng
nhập hoặc xử lý challenge. [Bằng chứng HTTP/1](practice/runtime-evidence/2026-12-04-source-recheck/browser-http1-source-links.json)
giữ riêng với hai lượt trên. Kết quả này không cho phép kết luận URL đã bị xóa;
các trang 403 vẫn cần kiểm từ môi trường có thể truy cập nội dung.

## Lượt đã ghi trong review B5

GET trực tiếp lượt hiện tại: 15/30 URL trả HTTP 200. Bảng dưới gồm 15 URL chưa xác
nhận HTTP 200 do 403 hoặc timeout, không kết luận chúng đã chết. URL giữ nguyên,
không thay bằng đường dẫn đoán. Chi tiết máy đọc: practice/runtime-evidence/b5/source-links.json.

Một số nguồn Cambridge/British Council/AWL xem được qua tìm kiếm hoặc trang web
chính thức; điều đó không đổi kết quả HTTP của lượt GET. Audio sample được kiểm
riêng trong trình duyệt và đã phát hết, không đồng nghĩa mọi trang nguồn đều 200.

| URL | GET hiện tại |
|---|---|
| https://dictionary.cambridge.org/grammar/british-grammar/conditionals-if | 403 |
| https://dictionary.cambridge.org/grammar/british-grammar/passive-forms | 403 |
| https://dictionary.cambridge.org/grammar/british-grammar/phrasal-verbs-and-multi-word-verbs | 403 |
| https://dictionary.cambridge.org/grammar/british-grammar/reported-speech-indirect-speech | 403 |
| https://dictionary.cambridge.org/grammar/british-grammar/when | 403 |
| https://learnenglish.britishcouncil.org/free-resources/grammar/a1-a2-grammar/articles-a-an-the | timeout |
| https://learnenglish.britishcouncil.org/free-resources/grammar/b1-b2/relative-clauses-defining-relative-clauses | timeout |
| https://learnenglish.britishcouncil.org/free-resources/grammar/c1/emphasis-cleft-sentences-inversion-auxiliaries | timeout |
| https://learnenglish.britishcouncil.org/free-resources/grammar/english-grammar-reference/present-perfect | timeout |
| https://takeielts.britishcouncil.org/blog/ielts-on-paper-vs-computer-how-to-choose | timeout |
| https://takeielts.britishcouncil.org/prepare/ielts-free-practice-mock-tests/academic/listening | timeout |
| https://takeielts.britishcouncil.org/prepare/ielts-free-practice-mock-tests/academic/speaking | timeout |
| https://takeielts.britishcouncil.org/sites/default/files/%5Bdownloads%5D/ielts-listening-computer-delivered-plan-map-diagram-labelling-answer-key.pdf | timeout |
| https://takeielts.britishcouncil.org/sites/default/files/%5Bdownloads%5D/ielts-listening-computer-delivered-plan-map-diagram-labelling-transcript.pdf | timeout |
| https://www.wgtn.ac.nz/lals/resources/academicwordlist/sublist | 403 |

Nguồn sự thật đã dùng: IELTS format/descriptors và thông báo test delivery 2026;
British Council format/practice; Cambridge grammar; Victoria University of Wellington
AWL family/headword PDF. Ví dụ, model và fixture là bản gốc giả định, không sao chép
đề thi thật, audio, transcript hoặc bài nói của thí sinh nguồn. Không coi HTTP 200
là xác minh một claim; nội dung được đối theo chủ đề và giới hạn trong bài.


## Current direct URL recheck - 2026-12-06

Rechecked 36 unique current EN path/library/learn URLs using a fresh direct GET and read at most one body byte. Eighteen returned HTTP 200; eighteen remain unconfirmed due to 403/access controls or timeouts. A 200 status confirms only that the URL responded, not that its contents support every lesson claim. The unresolved status does not mean the source is dead. Evidence: `practice/runtime-evidence/2026-12-06-source-recheck-current/source-links.json`. A fresh browser content pass could not run because the Python Playwright package is not installed; earlier selective content review remains separately recorded.


## Official IELTS search-index cross-check - 2026-12-06

A search restricted to the official IELTS domain indexed both the Writing Band
Descriptors PDF and the Guide for Test Takers at the URLs listed in the current
lesson sources. The excerpts support the document identity and selected high-level
claims, but do not settle the conflicting direct-GET 404 statuses or constitute a
full PDF/content fetch. Keep the source URLs unchanged pending a successful direct
fetch or canonical link retrieved from an official page. Evidence: `practice/runtime-evidence/2026-12-06-ielts-official-source-index-review.json`.

## Official IELTS PDF link repair - 2026-12-06

The official [IELTS score-resource page](https://ielts.org/organisations/ielts-for-organisations/understanding-ielts-scoring/resources-for-setting-your-ielts-scores) links to the Writing Band Descriptors PDF, and the official [IELTS test page](https://ielts.org/take-a-test) links to the Guide for Test Takers. Following those page links produced these current CDN URLs:

- Writing descriptors: `https://ielts.org/cdn/ielts-downloadable-assets/ielts-guidance-and-support/ielts-guides/ielts-writing-band-descriptors.pdf`
- Test taker guide: `https://ielts.org/cdn/ielts-downloadable-assets/ielts-guidance-and-support/ielts-guides/ielts-guide-for-test-takers.pdf`

Direct GET of both returned HTTP 200 and `application/pdf`. Updated three learn-note references; lesson IDs and question/card IDs are unchanged. The refreshed inventory confirms **20/36 current URLs return HTTP 200**; 16 remain unconfirmed due to Cambridge/Wellington access controls or British Council timeouts. Evidence: `practice/runtime-evidence/2026-12-06-source-recheck-canonical/source-links.json`. This checks availability and document identity only, not every claim in the PDFs.

## Fresh direct GET after timeout recheck - 2026-12-06

A second client rechecked all 36 URLs and read one response chunk before cancelling each stream. Ten URLs that had timed out with the prior Python client returned HTTP 200 with Node `fetch`; five British Council HTML pages, two Take IELTS PDFs, and one guide PDF were among the confirmed responses. The two IELTS PDFs repaired above also remained HTTP 200. **30/36 URLs now return HTTP 200.** The five Cambridge Grammar pages and Wellington AWL page still return 403 in this environment; these are access-control responses, not evidence that the sources are removed. Selected claim reviews remain separately documented. Evidence: `practice/runtime-evidence/2026-12-06-source-recheck-node-final/source-links.json`.

URLs still needing a direct check from another network/browser:

- https://dictionary.cambridge.org/grammar/british-grammar/conditionals-if
- https://dictionary.cambridge.org/grammar/british-grammar/passive-forms
- https://dictionary.cambridge.org/grammar/british-grammar/phrasal-verbs-and-multi-word-verbs
- https://dictionary.cambridge.org/grammar/british-grammar/reported-speech-indirect-speech
- https://dictionary.cambridge.org/grammar/british-grammar/when
- https://www.wgtn.ac.nz/lals/resources/academicwordlist/sublist
