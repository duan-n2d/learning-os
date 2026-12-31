## 2026-12-07 - Approved AI question migration and verification

Applied the 109 approved old-to-new question replacements across 8 AI question banks. The current assessment map and runtime scope pools now reference the new IDs; all 13 chapter checkpoints, six mandatory stage gates, and optional Graph scope retain their existing boundaries. The migration report lists each bank, question number, old ID, and new ID.

The post-migration audit compared all 350 questions with the preserved preimage: 109 IDs changed as approved, 241 questions remained equivalent, zero ID collisions, zero normalized duplicate stems, and 316 scope bindings checked. `validate` and `content:check` passed; Worker tests passed 68/68; offline practice tests passed 7/7; typecheck and production build passed. The SQLite migration test confirms old rows are deactivated without removing existing exam questions or answers, and repeated migration is safe.

Migration `0012_retire_superseded_ai_eng_questions.sql` is prepared but not applied. D1 still has its pre-migration question rows until a separately authorized seed/deploy. Full-track acceptance remains false while semantic re-review and remaining card semantic review are open. Historical proposal files and hash-bound receipts were preserved.

<!-- partial-publication-2026-12-05 -->

## 2026-12-07 — đối chiếu runtime checkpoint scope

Phần ghi chú lịch sử “runtime checkpoint chưa enforce map” không còn mô tả đúng
toàn bộ app hiện tại. `content/assessments/scopes.json` có **19 scope** cho track
AI (checkpoint chapter, mốc bậc và Graph tùy chọn); `worker/assessment.ts` kiểm
prerequisite, câu active đúng ID/domain/type/difficulty và không bù câu ngoài
phạm vi. Tạo đề scope lưu snapshot để chấm không phụ thuộc bank thay đổi sau đó.
Nút ôn domain ngay từ lesson vẫn là test ngẫu nhiên domain và có thể gồm kiến thức
học sau; nó khác đề mốc scope chính xác. Đã kiểm bằng Python/PyYAML: 19/19 scope
tham chiếu câu và lesson path hiện hành; số ứng viên/đề chọn khớp manifest. Bộ
Worker test tương ứng có sẵn trong `tests/second-brain.test.mjs`, nhưng không chạy
được ở máy này vì thiếu `node`/`npm`. Chưa seed/deploy.

Part 10 vẫn mở: 29 nhóm semantic candidate và 67 cặp trong cross-bank ledger có
52 duplicate, 10 distinct, 5 cần sửa phép đánh giá; 39 target trùng bổ sung và
3 target phép đánh giá chưa có đề thay đầy đủ. Không áp dụng proposal hay đổi ID.

## Ph?t h?nh m?t ph?n ng?y 2026-12-05

?? commit/push/deploy `30a0f24`: 8 b?i library (6 m?i, 2 s?a) c?ng giao di?n H?i AI tr?n Exam/Focus. Ph?m vi ch?nh x?c ? [release manifest](../../../docs/releases/2026-12-05-feedback.json); [CI/deploy th?nh c?ng](https://github.com/duan-n2d/learning-os/actions/runs/47516331967). Production ?? ki?m 20 ca study UI v? 48 l??t hi?n th? b?i b?ng fixture API; ki?m D1 th?t x?c nh?n ?? 8 body, th?m ??ng 6 b?i, kh?ng x?a ID c? v? kh?ng ??i ID th? seed. Kh?ng g?i model th?t trong browser tests. ?? backup D1 ri?ng tr??c seed.

C?c thay ??i cards/questions/path/learn ?ang ch? v?n ch?a ph?t h?nh; to?n track ch?a ho?n t?t. C?c ghi ch? ?kh?ng seed/deploy? b?n d??i l? ph?m vi t?ng l? curriculum tr??c ??y. Reader l?ch s? hi?n h?nh l? `practice/check_teaching_review_chain_v9.py`: b?o to?n UI hash theo Git revision, ki?m UI release hi?n t?i; ch?a ch?y l?i to?n b? UI curriculum sau release. B?n ??c v8 v? receipt c? ???c gi? nguy?n.

<!-- cards-first-pass-current -->

## 2026-12-05 — B5: oneOf/anyOf và MCP stdio thật

Đã review rồi thêm [bài MCP](library/mcp-schema-alternatives.md) và hai phiên25 phút; hiện82 path lesson,44 library,30 learn. [Báo cáo](kernel-mcp-oneof-review-01.md):103 ca JSON Schema, ba file code hiển thị chạy, client/server MCP thật nhận7 request/3 business execution/4 reject; counter1,2,2,2,2,2,3 được đối chiếu stderr server. SDK2.3.0 thương lượng protocol2026-07-28; trang Tools tham chiếu revision2025-11-25, không nhận kiểm mọi spec/latest.

[Map19](question-draft-assessment-map-19.md) có85 nháp chưa áp dụng; [catalog10](question-kernel-draft-progress-10.json) ghi14 target kernel đã viết/dạy,24 chưa viết. Agents28 giữ single/mức2; runtime checkpoint chưa enforce map. Chain phase26 kiểm94 source file, giữ350 câu/324 thẻ,80 lesson cũ và84 nháp trước. Validate/content:check đạt; không seed/deploy, chưa nghiệm thu toàn track.

Render mới6 article,6 Focus,3 viewport schema/server/client và6 câu; Worker grading10 probes. UI là API fixture riêng, không dùng làm bằng chứng MCP; launcher mobile vẫn có thể che feedback. Các số84/25/25 phía dưới là lịch sử.

## 2026-12-05 — B4: read khác grant_read

Đã review rồi thêm [bài ngắn](library/read-versus-share-rights.md) và một phiên25 phút; hiện80 path lesson,43 library,30 learn. [Báo cáo](kernel-share-rights-review-02.md):64 tổ hợp cấp quyền (56 deny/8 allow),45 lookup action/object, snapshot thu hồi và self-grant được kiểm. Policy lab cho phép chủ động self-grant nên bài nói rõ chưa bảo đảm separation of duties; bản trước giữ ở phase01, bản cuối phase02.

[Map18](question-draft-assessment-map-18.md) có84 nháp chưa áp dụng; [catalog09](question-kernel-draft-progress-09.json) ghi13 target kernel đã viết/dạy,25 chưa viết. Các target kernel safety đã có nháp/bài chuẩn bị, chưa duyệt thay stem hoặc nghiệm thu toàn track. Chain phase25 kiểm93 source file, giữ350 câu/324 thẻ và83 nháp trước. Validate/content:check đạt; không seed/deploy.

Render mới6 bài,3 Focus,1 viewport,6 câu nháp; Worker grading10 probes. Launcher mobile vẫn có thể che feedback; không nghiệm thu accessibility/mọi vùng bấm. Các số83/26/24 phía dưới là lịch sử.

## 2026-12-05 — B4: injection trace trước/sau outbox

Đã review rồi thêm [bài ngắn](library/injection-gate-traces.md) và một phiên25 phút, không nối dài bài injection85 phút. Hiện79 path lesson,42 library,30 learn. [Báo cáo](kernel-injection-trace-review-01.md):240 ca gate,4 field lạ,2 nhánh sai thứ tự bị bắt;23 probes Worker multi và6 lượt UI checkbox. Bài đọc6 lượt, Focus3 lượt, một viewport phần đầu. Launcher mobile vẫn che feedback; không nghiệm thu mọi vùng bấm.

[Map17](question-draft-assessment-map-17.md) có83 nháp; RAG20 giữ dạng multi/mức3 và ánh xạ B4 safety, không đưa kiến thức mới vào mốc RAG B3. [Catalog08](question-kernel-draft-progress-08.json) ghi12 target kernel đã viết/dạy,26 chưa viết; các target kernel rag đã có nháp, chưa áp dụng hoặc duyệt stem. Chain phase24 kiểm92 source file; giữ350 câu/324 thẻ và82 nháp trước. Validate/content:check đạt; không seed/deploy, chưa nghiệm thu toàn track.

[Đề xuất code riêng](platform-code-proposals-2026-12-05.md) ghi launcher mobile và coercion của hàm chấm multi; chưa sửa code ngoài track hoặc kiểm API route/D1. Các số82/27/23 phía dưới là lịch sử.

## 2026-12-05 — B3: event lệch thứ tự và gate chunk phiên bản

Đã review rồi bổ sung phần Python replay trong [bài ingest](library/ingestion-acl-freshness.md), tái dùng đoạn tombstone của data-eng, không bắt học SQL trước B4. Thêm một phiên25 phút; hiện78 path lesson,41 library,30 learn. Bài ingest40→55 phút đọc, thực hành mới25–40 phút riêng. [Báo cáo](kernel-rag-replay-review-01.md): ba khối code chạy, hai khối cũ giữ byte;42 chuỗi giao nhận,5 conflict,7 event sai và6 hoán vị đối chiếu code CDC dùng chung, không sửa file data-eng.

[Map16](question-draft-assessment-map-16.md) có82 nháp chưa áp dụng; [catalog07](question-kernel-draft-progress-07.json) ghi11 target kernel đã viết/dạy,27 chưa viết. RAG26 đề xuất difficulty1→2 và ID mới, **chưa duyệt hoặc đổi câu đang dùng**. Chain phase23 kiểm91 source file, giữ350 câu/324 thẻ và81 nháp trước. Validate/content:check đạt; không seed/deploy, chưa nghiệm thu toàn track.

Render mới6 bài,3 Focus,1 viewport phần mới,6 câu nháp; Worker grading10 probes. [Ảnh câu mobile](practice/runtime-evidence/kernel-rag-replay-review-01/draft-1-mobile.png) vẫn có launcher che một phần feedback; không tuyên bố mọi vùng bấm/accessibility đạt. Các số81/28/22 phía dưới là lịch sử.

## 2026-12-05 — B4: query plan và tenant trước aggregate

Đã review rồi thêm [bài thực hành](library/sql-plans-and-tenant-boundaries.md) cùng hai lesson 25 phút; hiện 77 path lesson, 41 library, 30 learn, giữ nguyên 75 lesson cũ. [Báo cáo](kernel-sql-boundaries-review-01.md): hai khối Python chạy trên SQLite thật, 204 cặp query/ngày/tenant, 48 ca policy với 45 deny trước SQL. Lần kiểm plan cache thất bại được giữ lại; bài cuối dùng chuẩn bị statement mới sau thay DDL.

[Map15](question-draft-assessment-map-15.md) có 81 nháp chưa áp dụng; [catalog06](question-kernel-draft-progress-06.json) ghi 10 target kernel đã viết/dạy, 28 chưa viết. Bốn target kernel SQL đã có nháp/bài chuẩn bị qua hai lô, chưa duyệt thay câu hoặc nghiệm thu toàn track. Chain phase22 kiểm 91 source file, giữ full payload/ID của 350 câu và 324 thẻ, 79 nháp trước không đổi. Validate/content:check đạt; không seed/deploy.

Render mới: bài và Focus mỗi loại sáu lượt, hai viewport phần ví dụ, câu nháp 12 lượt; Worker grading 20 probes. **Giới hạn quan sát:** [ảnh câu2 mobile](practice/runtime-evidence/kernel-sql-boundaries-review-01/draft-2-mobile.png) cho thấy launcher chat che một phần feedback; chỉ ghi đề xuất sửa code riêng, chưa sửa ngoài track. Không tuyên bố nghiệm thu mọi vùng bấm/accessibility. Các số 79/30/21 phía dưới là lịch sử.

## 2026-12-05 — B4: mã chuỗi và result bag

Đã review rồi thêm [bài thực hành ngắn](library/sql-result-contracts.md) và hai lesson 25 phút trước mốc SQL; giữ nguyên 73 lesson cũ, hiện 75 lesson, 40 library, 30 learn. [Báo cáo](kernel-sql-results-review-01.md) ghi chạy SQLite thật trong bộ nhớ, hai khối Python hiển thị, 7.225 cặp bag, bảy ca sai schema, tám biến đổi số 0 đầu; bài/Focus mỗi loại sáu lượt render, hai viewport phần ví dụ, câu hỏi 12 lượt, Worker grading 20 probes.

[Map14](question-draft-assessment-map-14.md) hiện có 79 nháp chưa áp dụng. [Catalog05](question-kernel-draft-progress-05.json) ghi tám target kernel đã viết/dạy, 30 chưa viết; chưa phải toàn bộ việc còn lại của goal. Chain phase21 kiểm toàn bộ 90 source file; receipt/helper cũ và 77 nháp trước giữ nguyên. Full payload/ID của 350 câu và 324 thẻ không đổi. Validate/content:check đạt; không seed/deploy, chưa nghiệm thu toàn track. Các số 77/32/20 phía dưới là lịch sử.

## 2026-12-05 — RAG: đơn vị nguồn và điều kiện của claim

Đã bổ sung [bài đọc hai phiên](library/evidence-units-and-conditions.md) và hai lesson B3 trước mốc RAG, mỗi phiên 25 phút; thực hành riêng ước lượng 35–50 phút. Hiện 39 library, 73 path lesson, giữ nguyên 71 lesson cũ và 30 learn. [Báo cáo và giới hạn](kernel-rag-evidence-review-02.md): hai khối Python, 4.686 ca metric, 44 tổ hợp điều kiện; bài đọc sáu lượt render, Focus sáu lượt và hai viewport phần ví dụ. Bằng chứng chấm/UI của hai câu nháp được tái dùng sau đối chiếu hash, không ghi là chạy lại.

[Map13](question-draft-assessment-map-13.md) có 77 nháp chưa áp dụng; [catalog04](question-kernel-draft-progress-04.json) ghi sáu target kernel đã viết/dạy, 32 chưa viết. Chain giảng dạy có 20 pha, kiểm toàn bộ 89 source file bằng reader v2; không sửa receipt/helper cũ. Toàn bộ 350 câu và 324 thẻ đang dùng, cùng 75 nháp trước, giữ nguyên. Validate/content:check đạt; không seed/deploy, chưa nghiệm thu toàn track. Các số 75/34/19 phía dưới là lịch sử.

## 2026-12-05 — mô-đun sampling và nháp thứ 75

Đã bổ sung top-p vào bài attention/context: bảng cộng dồn, dấu bằng, tie, chuẩn hóa và code Python thuần. [Báo cáo lô](kernel-nucleus-prerequisite-review-01.md). Chạy hai khối code hiển thị, 2.860 ca biên, sáu input sai; bài đọc và câu nháp mỗi loại sáu lượt render. Đề nghị thay LLM14 bằng bài tính tiền tố tối thiểu, chưa áp dụng. Hiện 75 nháp, bốn target kernel có bài chuẩn bị, 34 target chưa viết; Map12 chỉ ánh xạ nháp. Chain giảng dạy có 19 pha. Giữ toàn bộ ID live và 74 nháp trước; validate/content:check exit 0; không seed/deploy. Các số 74/35/18 ở các mục trước là lịch sử.

## Trạng thái mới nhất: profile đủ350 câu, chưa áp dụng thay câu

Cập nhật sau [bổ sung nền tảng17](kernel-foundations-prerequisite-review-01.md) và
[chuẩn bị SQL18](ledger-reading-clarification-01.md): ba nháp Foundations36/43/49 đã có mô-đun chuẩn bị
trong hai bài hiện có. Chạy ba khối Python mới, giữ/chạy lại bốn khối cũ,47 kiểm tra biên và18 Library presentations
qua hai lần sửa; thêm bốn viewport đầu phần. Phần SQL chỉ bổ sung lời giải thích, không đổi code hoặc chạy lại47 ca.
[Map11](question-draft-assessment-map-11.md) có74 hàng đề nghị,ba hàng graph tùy chọn; chưa áp dụng câu hỏi
hoặc lọc chapter ở runtime. Catalog kernel02 giữ3 target đã viết/dạy và35 chưa viết. Bài đọc tăng55 phút,
thực hành mới ước lượng60–95 phút,quỹ thời gian formal path còn cần đối soát. ID live giữ nguyên;chưa seed/deploy.
Các ghi chú thiếu bài chuẩn bị ở dưới là lịch sử trước hai đợt sửa này.

### Tạm hoãn theo yêu cầu: chọn API miễn phí cho AI assistant

Ghi nhận ngày 2026-12-05: dùng [Free LLM API Hub](https://freellmapihub.com/find/#use=chat&card=no&phone=no&commercial=no&train=no&openai=yes)
để tìm nhà cung cấp, xử lý sau phần giáo trình hiện tại. Trang là danh mục, không phải endpoint inference.
Khi quay lại: đối chiếu điều khoản miễn phí và dữ liệu ở nguồn chính thức; kiểm lựa chọn “Yes, no training” nếu cần;
chọn model rồi chạy thử chat tiếng Việt, JSON và chấm bài; tính quota theo mọi request/retry; thiết kế chế độ
chỉ dùng miễn phí để tránh fallback sang model tính phí. Code hiện có Gemini/Groq/OpenRouter/Workers AI.
Chưa cấu hình key, thêm provider, gọi model hoặc sửa cơ chế fallback trong lô ghi chú này.

Đã viết [ba nháp nền tảng mới](question-kernel-replacement-drafts-01.md) cho Foundations36/43/49.
Hiện có **74 nháp đủ stem/options/answer/explanation**:71 nháp cũ và3 nháp mới. Trong38 target bổ sung,
3 đã có nháp và35 còn chưa viết. Ba nháp mới có22 native boundary checks,30 Worker grading probes
và18 UI presentations;chưa đủ bài chuẩn bị để đưa vào checkpoint thật. Ảnh mobile ghi nhận chat bubble
che một phần feedback câu3;không tuyên bố mọi pixel/tương tác đạt. Live350/ID vàbài giảng giữ nguyên.
Các số71/38 bên dưới là trạng thái trước khi viết ba nháp này.

[Graph08](question-projected-kernel-review-08.md) đã đọc30 câu cuối, ghi28 cặp trong bank và16 cross-bank.
Tổng350/350 câu có profile và327 cặp được ghi riêng;không phải full pair audit.
[Chốt scope01](question-projected-scope-review-01.md) đề nghị thaySQL31/Agents28, giữLLM25/LLM27;
hai lần đọc lại không cộng cặp mới. Không còn scope link mở trong ledger này.
Hiện có71 nháp đầy đủ chưa áp dụng và38 target mới chưa có nháp/ID mới. Chín target mới thuộc Graph tùy chọn.
Không được gọi109 vị trí tiềm năng là109 đề đã viết. Câu live/ID và71 nháp giữ nguyên.
Các checksGraph08 đạt;chuỗi16 đợt bài giảng giữ nguyên. Phát hành riêng `bbfed04` đã đưa14 bài lên production,
không bao gồm thay câu,thẻ hoặcpath đang review. Đợt review hiện tại không seed/deploy.
Các mục “hiện hành” bên dưới là lịch sử của từng đợt;không dùng chúng thay số mới nhất ở đây.

Hiện hành: [kernel Agents06](question-projected-kernel-review-06.md) đã đọc50 câu Agents/MCP,
ghi34 cặp trong bank và12 cross-bank. Tổng270/350 câu có profile,còn80 câu LLMOps/Graph;227 cặp duy nhất,
không phải full pair audit. Thêm5 target Agents17/22/26/43/49,canonical đề nghịRAG14/Agents1/Agents7/Safety40/Agents34.
Tổng17 target mới ngoài71 đề đã viết,chưa có nháp/ID mới. Agents28↔LLM27 làscope-review mới,còn4 scope links mở.
Giữ riêngAgents45/LLM39 vì coverage429 khác injectableclientseam. Live350,71 proposal vàbài giảng giữ nguyên,chưa seed/deploy.

Hiện hành: [review kernel Safety05](question-projected-kernel-review-05.md) đã đọc40 câu Safety,
30 cặp trong bank và10 cross-bank. Tổng220/350 câu có profile,còn130 câu;181 cặp duy nhất đã ghi quyết định,
không phải full pair audit. Thêm target Safety15 trùng RAG6,nâng tổng target mới ngoài71 đề lên12,chưa viết đề thay.
Chốt SQL32/Safety6 distinct:audience/log access khác timingredact,giữ receipt scope cũ vàghi resolution mới.
Scope links mở giảm4→3;lần chốt lại không cộng thành cặp mới. Live350,71 proposal vàbài giảng giữ nguyên,chưa seed/deploy.

Hiện hành: [review kernel SQL04](question-projected-kernel-review-04.md) đã đọc40 câu Text-to-SQL,
ghi27 cặp trong bank và10 cross-bank. Tổng180/350 câu có profile,còn170 câu;141 cặp duy nhất được ghi riêng,
không phải full pair audit. Thêm3 target SQL16/20/35,canonical đề nghị giữSQL6/RAG6/SQL12.
Cộng thành11 target mới ngoài71 đề đã viết,chưa có đề thay/ID mới. SQL31↔LLM25 vàSQL32↔Safety6 làscope-review,
chưa gán duplicate chắc chắn;Safety6 mới làspot check,không cộng thành profile toànbankSafety.
Câu live/ID,71 proposal vàbài giảng giữ nguyên;chưa seed/deploy. Scope links mở hiện4,không nhân thànhtarget count.

Hiện hành: [review kernel RAG03](question-projected-kernel-review-03.md) đã đọc50 câu RAG,
ghi31 cặp trong bank và10 cross-bank. Tổng140/350 câu có profile,còn210 câu;104 cặp duy nhất được ghi quyết định,
không phải full pair audit. Thêm4 target RAG20/26/28/37,canonical đề nghị giữ14/33/8/27.
Cộng với foundations/LLM thành8 target mới ngoài71 đề đã viết,chưa có đề thay/ID mới cho8 target.
RAG31 nối cùng scope manifest LLM34↔foundations18,cần đối chiếu LLMOps trước chốt.
Câu live,71 proposal vàbài giảng giữ nguyên;chưa seed/deploy. Catalog15 ledger42 không đại diện mọi target phát hiện sau đó.

Hiện hành: [review kernel LLM02](question-projected-kernel-review-02.md) đã đọc thêm40 câu LLM basics,
27 cặp trong bank và9 cặp với foundations có quyết định riêng. Cộng90/350 câu có profile,còn260 câu chưa profile.
Thêm target LLM14 trùng điều khiển temperature củaLLM3;gộp với3 target foundations của đợt01 thành4 target mới ngoài71 đề.
LLM34 có scope-review với foundations18,cần đối chiếu LLMOps;chưa tự gọi duplicate chắc chắn.
53 quyết định cặp trong bank/10 cross-bank của hai đợt không là full pair audit. Câu live/ID/bài giảng và71 proposal giữ nguyên.
Chưa viết đề thay cho4 target mới,chưa seed/deploy;catalog15 ledger42 vẫn là snapshot đúng phạm vi cũ.

Hiện hành: [profile foundations sau projection71](question-projected-kernel-review-01.md) đã đọc50/50 câu,
ghi26 quyết định cặp trong bank và1 spot check chéo bank. Tìm thêm3 target36/43/49 ngoài ledger42 cũ:
36 trùng cơ chế idempotency của13;43/49 trùng group-disjointness của31. Chưa có đề thay mới/ID đề xuất cho3 target.
Inventory giả định350 câu đã snapshot;live350 và71 proposal cũ giữ nguyên. Còn300 câu chưa có profile ở lượt review này,
không nhận đã so đủ1.225 cặp foundations hay61.075 cặp toàn projection. Full duplicate-free vẫn false.
Ledger42/catalog15 đủ nháp/prerequisite chỉ là phạm vi lịch sử đó,không chứng minh toàn bank hết trùng.

Hiện hành: [năm module safety07 đã dạy/kiểm](cross-bank-safety-prerequisite-review-07.md),
5 block Python mới/42 ca biên/5 transfer đạt;10 block cũ giữ nguyên,12 presentation Library và5 viewport module đạt.
Ảnh dài SQL có phần hiển thị lặp được ghi giới hạn,không dùng nó chứng nhận mọi pixel cuối trang.
[Map09](question-draft-assessment-map-09.md) có71/71 đề xuất,3 graph tùy chọn;
[catalog15](question-cross-bank-draft-progress-15.json) ghi42/42 target thêm có đề vàchủ đề chuẩn bị.
71 đề chưa duyệt/áp dụng,350 câu live giữ nguyên;chưa seed/deploy đợt review này.
Ledger42 hết target thiếu nháp/prerequisite,nhưng semantic toàn bank,quota khó,giờ path/runtime filter,
card/factual-stem decisions vàreview các phần còn lại chưa hoàn tất. Các đoạn còn5 chủ đề thiếu bên dưới là lịch sử.

Hiện hành: [nháp safety07](question-cross-bank-drafts-07.md) hoàn thành năm target cross-bank cuối:
redirect hop,UTF-8 citation,ZIP quota,SQLite ATTACH vàACL NULL. Native5 oracle/35 ca biên đạt,
Worker grade50 probe vàExam30 presentation đạt;đã xem5 ảnh mobile,sửa text overflow có lưu bản trước.
[Catalog14](question-cross-bank-draft-progress-14.json) có42/42 target bổ sung đầy đủ nháp,
tổng71 đề xuất chưa duyệt/áp dụng.37 chủ đề bổ sung đã dạy,năm chủ đề mới chưa có module chuẩn bị;
Map08 vẫn chỉ66 nháp trước.350 câu live vàID giữ nguyên,chưa seed/deploy đợt này.
“Không còn target thiếu nháp” chỉ cho ledger42,không có nghĩa full track/semantic toàn bank đã xong.

Hiện hành: [sáu module safety06 đã dạy và chạy](cross-bank-safety-prerequisite-review-06.md),
6 block Python mới/55 ca biên/6 fixture chuyển từ nháp đạt;7 block cũ giữ nguyên,12 presentation Library đạt.
Đã xem thêm6 viewport module vì ảnh full-page PII có đoạn hiển thị lặp;DOM có1 article/mỗi heading mới1 instance,
chưa kết luận nguyên nhân ảnh dài hoặc nghiệm thu mọi pixel/hit target.
[Map08](question-draft-assessment-map-08.md) có66/66 đề xuất,3 graph tùy chọn;
[catalog13](question-cross-bank-draft-progress-13.json) ghi37/42 target bổ sung có đề và37 chủ đề đã dạy.
Còn5 target safety chưa có đề;66 đề chưa duyệt/áp dụng,350 câu live giữ nguyên. Chưa seed/deploy đợt review này.
Tổng đọc hai bài tăng95 phút,practice mới90–140 phút;khung giờ path chưa đối soát toàn bộ.
Các đoạn “sáu chủ đề mới chưa dạy/map07” bên dưới là lịch sử trước transition này.

Hiện hành: [nháp safety06](question-cross-bank-drafts-06.md) bổ sung sáu đề có oracle riêng,
46 ca biên, 60 probe hàm grade và 36 presentation Exam. Tổng **66 đề thay chưa duyệt/áp dụng**;
[catalog12](question-cross-bank-draft-progress-12.json) ghi **37/42 target bổ sung có nháp**, còn5 target safety.
31 chủ đề bổ sung đã có phần chuẩn bị; sáu chủ đề mới chưa dạy. Map07 vẫn chỉ bao phủ60 nháp trước.
350 câu hiện hành và ID giữ nguyên; chưa seed/deploy đợt này. Các đoạn catalog11/còn11 bên dưới là lịch sử.
Safety dự kiến8/25/7 nếu áp dụng mọi đề, còn thiếu1 câu khó so quota; toàn track/chống trùng ngữ nghĩa chưa nghiệm thu.

Hiện hành: [bốn chủ đề ops05 còn lại đã có bài chuẩn bị](cross-bank-ops-remaining-prerequisite-review-05.md):
partition complete-through,OTel unsampled context,per-case RNG vàoutbound approval.Bốn block mới chạy thật,
6 block cũ giữ nguyên;33 ca biên/4 transfer đạt,24 presentation Library đạt vàđã xem4 ảnh mobile.
[Map07](question-draft-assessment-map-07.md) có60/60 proposal hiện có,3 graph tùy chọn;[catalog11](question-cross-bank-draft-progress-11.json)
ghi31/42 target thêm đã có đề vàchủ đề chuẩn bị.Cả8 ops05 đã được dạy qua core+remaining transitions;
còn11 target safety chưa có đề đầy đủ,không bao gồm các quyết định card/factual stems/quota/semantic còn lại.
Không áp dụng60 proposed ID,350 câu/324 thẻ/ID bài hiện hành không đổi.App chưa cưỡng chế chapter hoặc map toàn350 câu.
Teaching chain14 transition:24 source bài giảng đổi/64 giữ nguyên;validate/content:check vàNode350/60 đạt.
Bốn bản bài mới chưa commit/seed/deploy.Reading tăng80 phút,practice70–120 phút là ước lượng tách riêng,
chưa nhận khung giờ bậc đã khớp.Các cờ còn4 đề thiếu chuẩn bị/map56 dưới đây là lịch sử trước phần này.

### Lịch sử trước phần chuẩn bị ops05 còn lại

Hiện hành: [hai bài B6 đã dạy bốn chủ đề core của lô ops05](cross-bank-ops-core-prerequisite-review-05.md):
TTL,billing chargeability/unknown,standardization theo mix vàkappa.Bốn block mới/40 ca biên/4 transfer fixture đạt;
3 block cũ giữ nguyên.12 presentation Library đạt,đã xem2 ảnh mobile;validate/content:check vàNode350/60 đạt.
[Map06](question-draft-assessment-map-06.md) có56/60 proposal,3 graph tùy chọn;[catalog10](question-cross-bank-draft-progress-10.json)
ghi31/42 target thêm đã có đề,27 đã có chủ đề chuẩn bị.Còn4 đề ops15/33/46/9 thiếu chuẩn bị và11 safety target chưa có đề.
Không áp dụng stem/ID,app chưa lọc chapter hoặc map toàn350 câu.Teaching chain13 transition vẫn23 source đổi/65 giữ,
324 ID thẻ/350 ID câu/ID bài không đổi.Quota khó vàsemantic toàn bank chưa nghiệm thu.
Hai bản bài mới chưa commit/seed/deploy.Reading tăng60 phút,practice55–90 phút là ước lượng tách riêng;
khung giờB6/66 lesson chưa hiệu chỉnh.Phần rubric mới ghi rõ B6,B3/B4 chỉ đọc section được chỉ định.
Các cờ cả8 đề thiếu prerequisite/map52 ở dưới là lịch sử trước phần core này.

### Lịch sử trước phần chuẩn bị core LLMOps05

Hiện hành: [lô05 có8 nháp LLMOps](question-cross-bank-drafts-05.md) phủ hết targetops còn lại trong ledger,
gồm6 duplicate+2 scope revision.8 oracle/50 ca biên đạt,OpenTelemetrySDK vàSQLite thật;
80 probe body Worker/48 presentation fixture đạt,đã xem8 ảnh mobile.Ảnh cuối vẫn có chat che explanation.
[Catalog09](question-cross-bank-draft-progress-09.json) ghi31/42 target thêm đã có đề,còn11 đều safety duplicate;
23 đã có bài chuẩn bị,8 ops mới chưa đủ. Tổng60 proposal chưa duyệt/áp dụng;map05 vẫn52 hàng.
350 câu hiện hành và52 proposal cũ giữ nguyên;Node350/60 không collision hoặc exact normalized stem trùng mới.
Validate/content:check đạt,teaching chain12 transition/88 source không đổi trong lô đề này.
Projection ops vẫn5/20/25;agent thiếu3 khó,RAG1,SQL2 theo quota cũ.Chưa nghiệm thu semantic toàn bank.
Lô05 chưa sửa bài giảng,bank/app,chưa commit/seed/deploy.11 target nói trên không bao gồm factual stem,
card migration và các phần review/chuẩn bị còn lại.Các đoạn số52/19 bên dưới là lịch sử trước lô05.

### Lịch sử trước lô đề LLMOps05

Hiện hành: [ba bài B5 đã dạy phần chuẩn bị cho lô agent/MCP04](cross-bank-agent-prerequisite-review-04.md).
Sáu block mới chạy thật,gồm hai file MCP stdio trong bài;5 block cũ giữ nguyên,40 ca biên/5 transfer fixture đạt.
18 presentation Library đạt,đã xem3 ảnh mobile;MCP server bài tập đã dừng. [Map05](question-draft-assessment-map-05.md)
hiện52 proposal/3 graph tùy chọn;[catalog08](question-cross-bank-draft-progress-08.json) ghi23/42 target thêm đã có đề+bài chuẩn bị,
còn19 chưa có đề đầy đủ. Không áp dụng52 stem/ID,app chưa lọc chapter hoặc mapping toàn350 câu.
Teaching chain12 transition:23 source bài giảng đổi/65 giữ nguyên;324 ID thẻ/350 ID câu/ID bài không đổi.
Validate/content:check và Node350/52 đạt;quota dự kiến vẫn thiếu3 khó agent,1 khó RAG,2 khó SQL theo mục tiêu cũ.
Ba bản bài mới chưa commit/seed/deploy.Reading tăng110 phút,practice95–160 phút là ước lượng tách riêng;
chưa nhận bảng giờB5 đã khớp. Những cờ năm đề thiếu prerequisite/map47 dưới đây là lịch sử trước lô này.

### Lịch sử trước phần chuẩn bị agent/MCP04

Hiện hành: [lô04 gồm năm đề agent/MCP](question-cross-bank-drafts-04.md) đã có đề/oracle đầy đủ,
MCP stdio thật qua3 trang/cursor lỗi,thread/event loop vàSQLite thật;5 oracle/37 ca biên đạt.
50 probe chấm body Worker và30 presentation fixture đạt;đã xem5 ảnh mobile,ảnh cuối vẫn có chat che explanation.
350 câu giữ nguyên,native/Node xác nhận52 proposed ID không va chạm. [Catalog07](question-cross-bank-draft-progress-07.json)
ghi23/42 target thêm đã soạn,còn19 (17 duplicate+2 scope);18 đã có bài chuẩn bị,năm agent mới chưa đủ.
Map04 vẫn47 hàng,không tự mở thành52. Projection agent5/23/22 thiếu3 khó,RAG thiếu1,SQL thiếu2 theo quota cũ;
chưa áp dụng difficulty hoặc nghiệm thu semantic toàn bank. Validate/content:check đạt;server fixture đã dừng.
Lô04 chưa sửa bài giảng,bank hoặcapp,chưa commit/seed/deploy. Tên mốc MCP đề xuất đã sửa thành
`agents-mcp-checkpoint`,giữ bản trước và chạy lại bằng chứng;không thay stem/ID. Phần dưới là lịch sử.

### Lịch sử trước lô đề agent/MCP04

Hiện hành: [ba bài đã bổ sung phần chuẩn bị của lô RAG/LLM03](cross-bank-rag-prerequisite-review-03.md).
Bốn block mới+một cosine sửa chạy thật,7 block cũ khác giữ nguyên;49 ca biên và5 lượt chuyển fixture đề đạt.
18 presentation Library đạt,đã xem3 ảnh mobile. Finite guard trong bài hiện đã chặn NaN/infinity và phân biệt
zero vector với cosine0; receipt cũ tái lập gap của phiên bản trước, không sửa lại lịch sử để nhận đã chặn sẵn.
[Map04](question-draft-assessment-map-04.md) có47 proposal/3 optional;[catalog06](question-cross-bank-draft-progress-06.json)
ghi18/42 target thêm đã có đề+bài chuẩn bị,còn24 chưa có đề đầy đủ. Không áp dụng stem/ID,app chưa lọc chapter.
Teaching chain11 transition:22 source bài giảng đổi/66 giữ nguyên;324 ID thẻ/350 ID câu/ID bài giữ nguyên.
Validate/content:check và Node350/47 đạt; projection vẫn thiếu1 khó RAG/2 khó SQL theo quota cũ.
Ba bản bài sửa mới chưa commit/seed/deploy. Giờ đọc ba bài tăng57 phút;practice75–125 phút là ước lượng,
chưa nhận tổng giờ bậc đã khớp. Những cờ thiếu prerequisite/map42/gap cosine ở dưới là lịch sử trước lô này.

### Lịch sử trước phần chuẩn bị RAG/LLM03

Hiện hành sau phát hành `644a097`: [lô năm đề RAG/LLM xuyên bank03](question-cross-bank-drafts-03.md)
đã có đề đầy đủ,5 oracle/52 ca biên,50 probe hàm Worker và30 presentation fixture đạt; đã xem5 ảnh mobile.
350 câu hiện hành giữ nguyên,47 proposed ID không va chạm. Chưa dạy đủ prerequisite cho năm đề mới;
cosine hiện tại trả NaN với vector lỗi, đã ghi gap; chưa coi oracle guard riêng là bản sửa bài học.
[Catalog05](question-cross-bank-draft-progress-05.json):18/42 target thêm đã có đề,24 chưa có đề đầy đủ;
13 target thêm đã có phần chuẩn bị,5 mới chưa đủ. Map03 vẫn42 hàng, chưa mở thành47.
Projection chưa áp dụng còn thiếu1 khó RAG và2 khó SQL nếu giữ quota; chưa nghiệm thu semantic toàn bank.
Ảnh đề cuối có chat nổi che explanation; kiểm render chưa bao gồm đạt mọi hit target/occlusion.

Đợt phát hành trước đã deploy9 bài/2 concept, CI đạt và đối chiếu D1 đúng9 bài/không mất ID hiện có.
Lô đề03 không nằm trong commit đó, chưa áp dụng/seed/deploy. Các ghi chú “chưa commit/seed/deploy” dưới đây
là trạng thái lúc lập từng receipt; không dùng chúng để phủ nhận release đã hoàn tất hoặc nhận toàn track xong.

### Lịch sử trước lô đề03

Hiện hành: [hai bài SQL đã bổ sung đủ phần chuẩn bị cho7 nháp lô02](cross-bank-sql-prerequisite-review-02.md).
Bảy block mới/7 lượt chuyển fixture/30 ca biên SQLite thật đạt;4 block Python+2 fence SQL cũ giữ nguyên.
12 presentation Library,70 probe body Worker và42 presentation bảy đề fixture đạt theo scope; đã xem ảnh mobile.
Validate/content:check và Node check350 câu/42 proposed ID đạt,0 ID hiện hành đổi. Teaching chain10 transition,
21 source đổi/67 giữ nguyên. Chưa commit/seed/deploy lô bài sửa mới, chưa áp dụng stem/ID.

[Map03](question-draft-assessment-map-03.md) hiện42 proposal/3 optional, [catalog04](question-cross-bank-draft-progress-04.json)
ghi13/42 target thêm đã có đề và bài chuẩn bị,còn29 chưa có đề đầy đủ. App vẫn chưa cưỡng chế chapter;
SQL projection vẫn thiếu2 khó theo quota cũ, chưa nghiệm thu difficulty hoặc semantic toàn bank.
SQL lab chia3 lượt đọc, SQL minimum2 lượt; giờ đọc105 phút và practice bổ sung90–150 phút là ước lượng,
chưa coi tổng B4 đã khớp khung cũ. Các đoạn ghi7 SQL thiếu prerequisite/map35 bên dưới là lịch sử trước lô này.

Trạng thái mới nhất: [lô7 đề SQL xuyên bank02](question-cross-bank-drafts-02.md) đã có đầy đủ đề/oracle,
SQLite3.50.4 chạy7 oracle/30 ca biên đạt. Chưa sửa bài học hoặc bank; bảy đề mới còn cần prerequisite,
render và grading Worker. [Catalog03](question-cross-bank-draft-progress-03.json):13/42 target thêm đã soạn,
còn29 (27 duplicate+2 scope); cộng29 nháp đầu là42 proposal chưa duyệt/áp dụng. Sáu nháp lô01 đã có bài chuẩn bị,
bảy nháp lô02 chưa có đủ; map02 hiện chỉ35 hàng đã đối chiếu, chưa tự nhận đã bao phủ42 nháp hoặc350 câu.
Node checker v2:350 câu hiện hành/42 proposed ID,0 collision,0 ID hiện hành đổi; validate/content:check đạt.
Projection SQL40 câu từ8/24/8 thành8/26/6 nếu duyệt10 nháp SQL: còn thiếu2 khó theo quota cũ, chưa đổi difficulty thật.
Đã sửa lỗi dấu ở bảngID của báo cáo nháp01; giữ nguyên report/receipt gốc và ghi report-revision-01.json để đối chiếu.
Lô02 chưa commit/seed/deploy. Các đoạn số35/36 ở dưới là lịch sử phiên bản trước; toàn track vẫn chưa hoàn tất.

Hiện hành: [bốn bài đã bổ sung đủ sáu chủ đề prerequisite của lô xuyên bank01](cross-bank-prerequisite-review-01.md).
Sáu block mới/45 ca biên đạt;9 block cũ giữ nguyên.24 presentation Library,60 probe chấm bằng body Worker
và36 presentation sáu đề nháp đạt theo scope; đã xem4 ảnh bài và6 ảnh đề mobile. Không kiểm Worker HTTP/auth/D1.
Validate/content:check và cả hai Node ID checker đạt;324 ID thẻ/350 ID câu/các ID bài không đổi.
Teaching chain9 transition:21 source đổi/67 giữ nguyên. Bốn bài sửa mới chưa commit/seed/deploy.

[Assessment-map02](question-draft-assessment-map-02.md) hiện gồm35 nháp,3 hàng graph tùy chọn;
[catalog42 target phiên bản02](question-cross-bank-draft-progress-02.json) ghi6 đã có đề+bài chuẩn bị,
36 chưa có đề đầy đủ.35 nháp vẫn chưa được duyệt/áp dụng; app chưa cưỡng chế chapter/prerequisite.
Map29 hàng và báo cáo thiếu prerequisite của sáu đề bên dưới là các phiên bản lúc lập, giữ nguyên receipt lịch sử;
không dùng các cờ thiếu đó thay trạng thái hiện hành này. Chưa nghiệm thu toàn track hoặc semantic toàn bank.
Render có giới hạn: chưa kiểm mọi hit target; ảnh đề cuối còn launcher chat che một đoạn explanation tại vị trí chụp,
đã ghi riêng trong report, chưa sửa code ứng dụng ở lượt này.

Lô xuyên bank mới: [sáu đề nháp đầy đủ](question-cross-bank-drafts-01.md) cho llm-basics#29/#40/#30/#36
và foundations#20/#47. Sáu oracle/31 ca biên đạt bằng Python/parser/Pydantic/process con thật,
không gọi model hoặc ghi DB. [Catalog tiến độ42 target](question-cross-bank-draft-progress.json):
6 đã có đề,36 còn thiếu (34 trùng ý+2 scope); cộng29 nháp cũ là35 proposal, chưa áp dụng bất kỳ câu nào.
Node độc lập kiểm350 câu+29 ID nháp cũ+6 ID nháp mới:0 collision,0 stem mới trùng chính xác,
0 ID hiện hành đổi. Sáu đề mới còn thiếu bài chuẩn bị; chưa kiểm render/grading Worker cho lô này.
Validate/content:check đạt. Không coi oracle/schema/ID check là nghiệm thu semantic toàn bank.

Đã lập [đề xuất assessment-map cho29 nháp](question-draft-assessment-map.md),
kèm old→new/domain/difficulty/bài chuẩn bị/checkpoint sớm nhất trongJSON. Chưa áp dụng câu hoặc code.
Đối chiếu `worker/exam.ts` cho thấy domain test chưa lọc chapter/prerequisite; bảng này chưa được
runtime cưỡng chế. Đã tách đề xuất registry server ra mục code, không thêm field YAML.
Đặc biệt rag#45,agents#24,llmops#20 cần mốc chương sau; cả3 câu graph chỉ ở mốc tùy chọn.
Đây mới29 nháp, chưa phải mapping nghiệm thu toàn350 câu;42 target xuyên bank còn cần đề thay.

Hiện hành: [hai bài graph tùy chọn đã bổ sung và kiểm](optional-graph-prerequisite-review.md),
teaching chain8 transition:18 bài đổi/70 source giữ nguyên. Neo4j2026.10.2/driver6.4.1 và
RDFLib7.6.0 chạy13 query Cypher,2 block Python,12 ca biên;12 presentation Library đạt.
Đã sửa dòng biến môi trường tràn mobile, xem hai ảnh cuối; DB bài tập còn0 node/constraint,
process riêng đã dừng/cổng đóng. Graph vẫn tùy chọn, không tính qua bậc bắt buộc.
Validate/content:check đạt;324 ID thẻ/350 ID câu và các ID bài không đổi trong chuỗi review.
Mọi29 đề nháp vẫn chưa áp dụng;42 target xuyên bank còn cần đề thay, chưa nghiệm thu assessment/trùng ý.

Phát hành tách biệt:16 bài B1–B6 đã commit/push/seed/deploy tại1abc8b6/c5ac6ed, workflow
[47399143027](https://github.com/duan-n2d/learning-os/actions/runs/47399143027) đạt;
96 ca render production và16 body D1 khớp,0 ID cũ mất/đổi,3 ID bài mới.
Hai bài graph trong lượt mới chưa commit/seed/deploy. Các đoạn/receipt B1–B6 bên dưới là lịch sử
của từng lượt review trước phát hành; cờ chưa seed/deploy ở đó không phủ nhận bản phát hành riêng.
Toàn track vẫn chưa hoàn tất và chưa được xác nhận không còn trùng ý.

Hiện hành B6: [bốn bài trace/cache/eval/LLMOps đã bổ sung và sửa hướng dẫn mâu thuẫn](b6-prerequisite-review.md),
[teaching chain7 transition](practice/runtime-evidence/teaching-review-chain.json).
Năm block Python/13 ca biên và25 span OTel SDK1.45.3 đạt; critical-path dùng timestamp giả,
sampling là custom exporter nhận đủ root rồi lọc outcome, chưa phải Collector/benchmark production.
24 presentation Library đạt. Validate/content:check đạt;16 bài đổi/72 source giữ nguyên,
324 ID thẻ/350 ID câu không đổi. Bốn chủ đề prerequisite ops đã có bài; graph tùy chọn còn rà.
Chưa chốt assessment-map/áp dụng đề, chưa seed/commit/deploy; không thay capstone E2E bằng fixture này.

Hiện hành B5: [hai bài cancellation/MCP đã bổ sung](b5-prerequisite-review.md),
[teaching chain6 transition](practice/runtime-evidence/teaching-review-chain.json).
Năm block Python/8 ca biên,2 stdio client-server thật và3 message HTTP loopback đạt theo scope.
Protocol2026-07-28, SDK2.3.0/Pydantic2.14.4; notification202 rỗng, request ping lỗi404 có ID,
tools/list200 có schema thực. Đã xác nhận process HTTP dừng/cổng đóng, không còn course server.
12 presentation Library đạt; đã xem hai ảnh mobile. Validate/content:check đạt,
12 bài đổi/76 nguồn giữ nguyên,324 ID thẻ/350 ID câu không đổi. Bốn chủ đề prerequisite agents
đã có bài/ví dụ; chỉ kiểm cancel local, không nhận MCP cancellation/rollback ngoài hệ đã đạt.
Ops/graph còn rà prerequisite; chưa áp dụng đề, seed/commit/deploy lô này.

Hiện hành B4 an toàn: [hai bài policy/output sink đã bổ sung](b4-safety-prerequisite-review.md),
[teaching chain5 transition](practice/runtime-evidence/teaching-review-chain.json).
Bốn block Python/6 ca biên,4 ca DOM Chrome thật,5 quan sát Excel thật đạt theo scope;
các import yêu cầu Text vẫn là công thức nên không nhận chúng là mitigation. Đường ô workbook
text trước gán/lưu XLSX/mở lại giữ literal trên Excel16.0 build15601.0; không suy mọi consumer.
12 presentation Library và2 ca cuộn cột FPR mobile đạt. Validate/content:check đạt;
10 bài đổi/78 nguồn giữ nguyên,324 ID thẻ/350 ID câu không đổi. Năm chủ đề prerequisite safety
đã có bài/ví dụ, chưa áp dụng đề. Agents/MCP/ops/graph còn rà; chưa seed/commit/deploy lô này.

Hiện hành B4 SQL: [hai bài NULL/join/grain đã bổ sung](b4-prerequisite-review.md),
[teaching chain B1→B4](practice/runtime-evidence/teaching-review-chain.json).
Bốn block Python,4 SELECT trình bày và18 ca biên SQLite thật đạt;12 presentation Library đạt.
Validate/content:check đạt,324 ID thẻ/350 ID câu không đổi.8 bài đổi/80 nguồn giữ nguyên
so với card first-pass. Các chủ đề prerequisite của10 nháp lô02 đã có giải thích/ví dụ;
chưa áp dụng câu, chưa chốt assessment-map adoption. Safety/agents/ops/graph còn rà prerequisite.
Chưa seed/commit/deploy các lô bài giảng B1–B4; không ghi DB ứng dụng trong lượt SQL này.

Hiện hành B3: [hai bài RAG đã bổ sung](b3-prerequisite-review.md),
[teaching chain B1→B2→B3](practice/runtime-evidence/teaching-review-chain.json).
Sáu block Python/20 ca biên và12 presentation Library đạt; đã xem hai ảnh mobile.
Validate/content:check đạt;324 ID thẻ/350 ID câu không đổi.6 bài đổi/82 source còn nguyên
so với card first-pass. Năm chủ đề prerequisite RAG đã có ví dụ; đề nháp vẫn chưa áp dụng.
Không gọi encoder/ANN/model thật trong lượt metric này. Q45 span phải sau ingestion,
còn kiểm adoption assessment-map khi duyệt đề. Phần chuẩn bị SQL chưa xong.
Chưa seed/commit/deploy các lô bài giảng B1–B3; UI6a3a700 đã phát hành riêng.

Hiện hành B2: [hai bài attention/schema đã bổ sung](b2-prerequisite-review.md),
[chuỗi teaching version](practice/runtime-evidence/teaching-review-chain.json).
Ba block Python chạy đạt trên Pydantic2.14.4;12 presentation Library đạt, đã xem hai ảnh mobile.
Lệnh kiểm hiện hành là `practice/check_teaching_review_chain.py`: B1→B2 nối đúng phiên bản,
4 bài đổi/84 nguồn giữ nguyên so với card first-pass,324 ID thẻ/350 ID câu không đổi.
Validate/content:check đạt. Hai chủ đề prerequisite B2 đã dạy, đề nháp vẫn chưa áp dụng;
RAG/SQL còn phần chuẩn bị thiếu. Chưa seed/commit/deploy hai lô bài giảng mới.
Guard chỉ riêng B1 trong ghi chú bên dưới là phiên bản lịch sử sau B1, đã được nối tiếp bằng B2.

Hiện hành B1 sau release UI: đã bổ sung hai bài CSV/HTTP, chưa seed/deploy nội dung mới.
[Review và kiểm chứng](b1-prerequisite-review.md),
[transition version mới](practice/runtime-evidence/b1-prerequisite-review/transition.json).
Chỉ hai library đổi;86 nguồn còn lại,324 ID thẻ và350 ID câu giữ nguyên. Bốn block Python,
ba ca lỗi HTTP loopback thật và12 presentation Library đạt. Validate/content:check đạt.
Ba chủ đề prerequisite của nháp foundations đã được dạy; các đề nháp vẫn chưa áp dụng.
Các guard88 file của checker cũ nay là lịch sử; dùng `practice/check_b1_prerequisite_transition.py`
để kiểm source hiện hành, không ghi lại receipt cũ.

Release UI đã hoàn tất ở commit6a3a700: [CI/deploy thành công](https://github.com/duan-n2d/learning-os/actions/runs/47384066911).
Đã kiểm production30 ca,1.668 điểm rating và2 ca keyboard; ID D1 trước/sau không đổi.
Các dòng “chưa deploy” của lượt UI bên dưới mô tả thời điểm trước release, không phải trạng thái production hiện tại.

Hiện hành UI Review2026-12-05: đã sửa chat entry nằm trong luồng trang và hai lỗi phím tắt khi chat mở.
[Báo cáo sửa](review-chat-layout-fix.md), [receipt](practice/runtime-evidence/review-chat-layout/final-check.json).
30 ca layout/1.668 hit-test rating,3 trạng thái loading/error/empty và2 ca keyboard cuối đạt.
Validate/content:check/typecheck/build exit0;88 nguồn học và mọi ID giữ nguyên, không AI/D1 write.
Các ghi chú chat bubble chưa sửa ở lô cũ bên dưới là lịch sử. Chưa seed/deploy lượt sửa UI này.

Hiện hành review xuyên bank: đã lập index kỹ năng350 câu và phân xử36 nhóm/67 cặp ứng viên
trong phép chiếu giả định có29 nháp. [Bảng phân xử đầy đủ](question-cross-bank-review-01.md).
Có52 cặp cùng quyết định,10 cặp khác mục tiêu và5 quan hệ cần sửa phép đánh giá;
tương ứng39 câu lặp mới và3 mục cần làm rõ, không trùng tập29 đề nháp đã viết.
Tổng tập ID cần xử lý hiện là71, chưa cộng4 stem factual riêng; chưa viết đề thay cho42 mục mới.
Khác kernel không chứng minh khác kỹ năng; còn đối chiếu câu đa mục tiêu và các nháp với toàn bank.
Giữ nguyên88 nguồn,350 ID câu và324 ID thẻ; chưa áp dụng nháp, chưa seed/deploy.

Hiện hành câu hỏi semantic: đã đọc đủ stem/options/answer/explanation của29 cặp đã ghi từ trước,
đề xuất thay một câu mỗi cặp vì cùng quyết định được kiểm; đây không phải toàn bộ audit350 câu.
[Bảng29 cặp và mục tiêu thay](question-semantic-review-01.md),
[ba đề thay nền tảng có old→new và runtime](question-replacement-drafts-01.md),
[mười đề LLM/RAG/SQL](question-replacement-drafts-02.md),
[chín đề safety/agents](question-replacement-drafts-03.md),
[bảy đề LLMOps/Graph](question-replacement-drafts-04.md).
Đã viết29/29 đề thay trong nhóm cũ, còn0 đề chưa viết; [catalog đầy đủ](question-replacement-catalog.md).
Vẫn cần review xuyên bank, kiểm trùng ý các đề nháp và bổ sung prerequisite trước checkpoint; chưa coi29 là tổng trùng cuối cùng.
Lô04 có Neo4j/RDFLib/SPARQL và OTel SDK thật; timestamps/giá/nhãn là reference giả lập. Neo4j riêng đã cleanup và dừng đúng JVM, port17687 đóng.
Lô03 có Chrome, asyncio, SQLite và MCP thật; CSV chưa có spreadsheet engine nên chỉ kiểm serialization.
Đã bỏ hướng readOnlyHint của nháp agentsQ23 vì trùngQ15, thay bằng namespace nhiều server; giữ receipt cũ và kiểm mới hai MCP clients.
Lô02 kiểm10 nhóm oracle, gồm Pydantic strict thật và SQLite thật; các vector/encoder role chỉ là reference/recording fixture.
Giữ nguyên88 nguồn giảng,350 ID câu và324 ID thẻ; không đổi YAML/ID hiện hành.
Chưa áp dụng proposal hoặc nhận hết trùng, không seed/deploy lượt này.

Hiện hành semantic: đã đọc đủ 782 ứng viên và một cặp bổ sung qua [lô 06](card-semantic-review-06.md).
Lũy kế 783 cặp: 771 khác mục tiêu, 9 đề xuất gộp và 3 quan hệ cần sửa phạm vi trong một nhóm filter/ACL.
Cả 324 thẻ tham gia, không còn ứng viên chưa đọc. [Tổng hợp ID và tác động](card-semantic-review-summary.md).
Chưa biết recall của bộ lọc từ vựng, không suy ra mọi cặp ngoài danh sách đã hết trùng.
88 nguồn học giữ nguyên; chưa áp dụng gộp/sửa phạm vi/migration/cân deck, full-track-review-complete vẫn false.
Đợt phát hành riêng `aa9da7e` đã đưa 77 sửa back/example lên production và giữ nguyên mọi ID;
không phát hành các proposal ở đây. Các ghi chú chưa seed/deploy phía dưới mô tả từng lô lịch sử.

Mốc lịch sử semantic lô 04: [lô 04](card-semantic-review-04.md) thêm 159 cặp mới, kế thừa cặp abstention đã có.
Lũy kế 451 cặp: 439 khác mục tiêu, 9 đề xuất gộp và 3 cặp cần sửa phạm vi trong nhóm filter/ACL.
Còn 332 ứng viên sàng lọc chưa rà; 289 thẻ tham gia các cặp đã đọc. Không có retirement mới ở lô 04.
Tất cả quyết định đều có tình huống phân biệt, không dùng chung keyword/điểm giống chữ làm oracle semantic.
88 nguồn học giữ nguyên; đề xuất cân deck/migration/SRS chưa duyệt, chưa áp dụng, không seed/deploy.

Sau lô 03: lũy kế 292 cặp đã rà qua [lô 01](card-semantic-review-01.md),
[lô 02](card-semantic-review-02.md) và [lô 03](card-semantic-review-03.md).
Hai lô mới thêm 217 cặp, kế thừa 3 cặp đã có để không đếm lại. Tổng 280 cặp khác mục tiêu,
9 cặp đề xuất gộp và 3 cặp chồng lặp cần sửa phạm vi trong nhóm filter/ACL.
Còn 491 ứng viên trong danh sách 782; một cặp bổ sung đã rà nằm ngoài sàng lọc.
255 thẻ tham gia các cặp đã đọc; không gọi đó là semantic audit toàn bộ 324 thẻ đã nghiệm thu.
Các proposal retire, cân deck và 23 migration gốc vẫn chưa duyệt, chưa áp dụng; 88 nguồn học giữ nguyên.

[Audit semantic lô 01](card-semantic-review-01.md): sàng lọc từ vựng đủ 52.326 cặp, chọn 782 ứng viên;
đọc kỹ 75 cặp (108 thẻ tham gia), gồm 64 cặp khác mục tiêu, 9 cặp đề xuất gộp và 2 cặp cần sửa phạm vi.
Còn 708 ứng viên chưa có quyết định; một cặp review bổ sung nằm ngoài danh sách sàng lọc.
Không coi điểm TF-IDF là bằng chứng hết trùng. Chín bản dư semantic khác 9 bản dư literal trong map gốc.
Nếu retire chín bản semantic thì tạm còn 315 active, nhưng ai-rag-data còn 23 và ai-safety-ethics còn 24,
nên chưa có kế hoạch áp dụng hợp lệ quy tắc 25–60; không tự thêm filler hoặc hạ chuẩn.
Deck/front/ID/nội dung hiện hành không đổi; tất cả proposal mới chưa duyệt, không seed/deploy.

Đã hoàn tất [bảng đối chiếu 23 migration gốc](legacy-card-review.md): 14 chuyển deck, 9 bản dư
về 8 canonical. Sửa back/example không làm đổi ID; hash phụ thuộc deck/front. Có so nguyên văn
Git gốc/canonical gốc/bản review, phân loại sự thật/điều kiện/câu chữ và đề xuất từng hàng.
Mặc định A chưa được coi là đã đổi; đề xuất B cần duyệt để tránh tạo lại thẻ trùng.
Mô phỏng identity giữ đủ 167 ID gốc vật lý (158 active + 9 alias), thêm 166 curriculum IDs;
đây chỉ là phép đối chiếu tập ID, chưa đọc D1, chưa test migration/SRS, chưa áp dụng.
88 file học và mọi ID hiện hành không đổi trong lượt lập báo cáo này.

Hiện hành: 324/324 thẻ thuộc 10 deck đã qua first pass chi tiết; không còn thẻ chưa đọc trong lượt này.
[Tổng hợp và việc còn lại](card-first-pass-review.md),
[audit độ phủ](practice/runtime-evidence/card-first-pass-audit.json).
Lô graph tùy chọn 25 thẻ có 33 kiểm Neo4j/RDFLib/SPARQL/SQLite mới;
75 lượt lật/150 mặt, validate/content:check exit 0, private server đã dừng sau cleanup đúng phạm vi.
Tổng bảy lô: 972 lượt render, 1.944 mặt, 30 lượt danh sách. Hash/source/receipt kiểm lại đủ từng phase.
Giữ ID so với trước các lô card-review, chưa giải quyết 23 migration so với corpus gốc.
Chưa nghiệm thu semantic/duplicate-free: 2 nhóm B3, 3 nhóm B6 đã ghi; còn audit toàn track.
Front/stem chờ duyệt giữ nguyên, UI chat bubble và giới hạn runtime vẫn nêu riêng.
Full-track-review-complete vẫn false. Các lô mới chưa seed/deploy.

<!-- b6-card-current -->

Sau lô B6: 299/324 thẻ đã review chi tiết, khi đó còn 25 graph tùy chọn.
Lô B6 sửa 44 thẻ eval/LLMOps/dữ liệu vận hành và hướng nghiệp;
[từng thẻ B6](b6-card-review.md), [audit hiện hành](practice/runtime-evidence/content-review-current-audit.json).
16 nhóm native, 145 kiểm reference regression/replay, OpenTelemetry SDK 1.45.3 thật với
4 span xuất trong bộ nhớ; timestamp giả, không benchmark production hoặc collector từ xa.
Kiểm công thức cost/recall/MRR/FPR/quantile, selection bias canary, stale cache và late event SQLite.
132 lượt lật/264 mặt và 3 lượt danh sách đạt desktop/mobile/dark; validate/content:check exit 0.
Giữ 324 ID thẻ/350 ID câu so với trước lô, 87 nguồn giảng khác không đổi.
Tổng B1–B6: 897 lượt lật, 1.794 mặt, 27 lượt danh sách. Ba nhóm semantic mới có bảng ID,
chưa retire/gộp: Recall@k lặp mục tiêu B3, Held-out/Test split và stale chunk nghi trùng.
25 là số thẻ chưa qua first pass, không phải toàn bộ việc còn lại của track: còn audit semantic,
migration/front/stem chờ duyệt và các giới hạn kiểm chứng đã ghi. Lô B6 chưa seed/deploy.

<!-- b5-card-current -->

Sau lô B5: 255/324 thẻ đã review chi tiết, khi đó còn 69. Lô B5 sửa 46 thẻ tool/agent/MCP,
giữ front/deck/ID/thứ tự/reading/tags, thêm ví dụ thực tế có dịch Việt cho mọi thẻ.
[Từng thẻ B5](b5-card-review.md), [audit hiện hành](practice/runtime-evidence/content-review-current-audit.json).
MCP SDK 2.3.0/protocol 2026-07-28: 26 kiểm hai transport và 6 kiểm HTTP wire mới;
Origin sai 403, version sai bị chặn, GET cũ 405. Unknown tool SDK trả isError khác phân loại
protocol error trong spec: không nhận conformance toàn bộ hoặc OAuth đã kiểm.
20 ca reference agent replay, 13 nhóm native tổng hợp, có process con thật thoát giữa transaction/checkpoint;
không suy ra exactly-once cho dịch vụ ngoài. 138 lượt lật/276 mặt và 3 lượt danh sách đạt.
Validate/content:check exit 0; giữ 324 ID thẻ/350 ID câu, 87 nguồn giảng khác không đổi.
Tổng B1–B5: 765 lượt lật/1.530 mặt, 24 lượt danh sách. Chat bubble vẫn có thể che một phần
preview ở một số vị trí cuộn mobile; ghi riêng, chưa sửa app. Lô B5 chưa seed/deploy,
chưa nghiệm thu toàn track hoặc hết trùng ý. Tiếp theo: B6 (44), graph tùy chọn (25).

<!-- b4-card-current -->

Sau lô B4: 209/324 thẻ đã review chi tiết, khi đó còn 115. Lô B4 sửa 50 thẻ Text-to-SQL và an toàn/đạo đức,
giữ front, deck, ID, reading, tags và thứ tự. [Từng thẻ B4](b4-card-review.md),
[đối chiếu quyền riêng tư](b4-privacy-source-notes.md),
[audit hiện hành](practice/runtime-evidence/content-review-current-audit.json).
17 nhóm native, SQLite 3.50.4; 150 lượt lật/300 mặt thẻ và 6 lượt danh sách qua desktop/mobile/dark.
Native bắt lỗi tính tỷ lệ trong bản nháp, đã sửa trước nghiệm thu và ghi amendment.
Validate/content:check exit 0; giữ 324 ID thẻ/350 ID câu, 86 nguồn giảng khác không đổi.
Tổng B1–B4: 627 lượt lật, 1.254 mặt, 21 lượt danh sách. Các fixture không chứng minh
an toàn app, chất lượng model hay mọi vị trí cuộn không bị chat bubble che.
Lô B4 chưa seed/deploy; 50 sửa thẻ LLM/RAG đã phát hành riêng ở commit 3297399.
Chưa nghiệm thu toàn track, hết trùng ý hay giải quyết các migration/front/stem còn chờ duyệt.
Tiếp theo: B5 ai-agents-mcp-graph (46), B6 ai-career-llmops (44), graph tùy chọn (25).

<!-- b3-card-current -->

Sau lô B3:159/324 thẻ đã review chi tiết, khi đó còn165. Lô B3 sửa79 thẻ LLM/RAG và vòng đời dữ liệu,
bao gồm phần token/embedding dùng chung với B2. [Từng thẻ B3](b3-card-review.md),
[audit nguồn hiện hành](practice/runtime-evidence/content-review-current-audit.json).
237 lượt lật/474 mặt thẻ,6 lượt danh sách đạt kiểm text/overflow; native có15 kiểm PostgreSQL/pgvector thật.
Runtime pgvector0.6.0 không kiểm các tính năng mới halfvec/L1/iterative scan; nguồn mới được đối chiếu riêng.
Giữ324 ID thẻ/350 ID câu, validate/content:check exit0. Hai front và hai nhóm nghi trùng có bảng chờ quyết định.
[Ghi chú UI](card-render-ui-notes.md): chat bubble che một phần preview lịch ôn tại một vị trí cuộn mobile,
cuộn cuối trang hết che; chưa sửa app. Không seed/deploy, chưa nghiệm thu toàn track hoặc hết trùng ý.
Các số ở lô trước phía dưới là lịch sử theo nguồn đã kiểm.

<!-- b2-card-current -->

Sau lô B2:80/324 thẻ đã review chi tiết, khi đó còn244. Lô B2 sửa30 thẻ ai-llm-foundations;
phần token/embedding ở deck dùng chung ai-llm-rag chưa được tính review xong trong lô này.
[Từng thẻ B2](b2-card-review.md), [audit nguồn hiện hành](practice/runtime-evidence/content-review-current-audit.json).
B2 đạt90 lượt lật/180 mặt thẻ và3 lượt danh sách,20 ca extraction replay và15 nhóm native;
giữ324 ID thẻ/350 ID câu, validate/content:check exit0. Không seed/deploy, chưa nghiệm thu toàn track.
Các con số ở lô trước phía dưới là lịch sử theo nguồn đã kiểm.

<!-- b1-card-current -->

Sau lô B1:50/324 thẻ đã đọc và sửa back/example; khi đó còn274 thẻ ở các bậc sau.
[Từng thẻ và giới hạn](b1-card-review.md), [manifest nguồn hiện hành](practice/runtime-evidence/content-review-chain.json),
[audit hiện hành](practice/runtime-evidence/content-review-current-audit.json).
Giữ324 ID thẻ/350 ID câu,86 nguồn giảng khác không đổi;150 lượt lật/300 mặt thẻ và6 lượt danh sách đạt.
Chưa hết trùng ý hoặc nghiệm thu toàn track; không seed/deploy lô này.
Các receipt câu hỏi phía dưới là lịch sử theo phiên bản đã kiểm, không ghi lại bằng chứng cũ cho nội dung thẻ mới.

<!-- question-first-pass-current -->

Đã review vòng đầu350/350 câu, không đổi ID; tổng receipt2.514 ca worker và1.050 lượt UI.
[Bảng tổng hợp và phần chưa đạt](question-bank-first-pass-review.md),
[audit toàn bank](practice/runtime-evidence/question-first-pass-audit.json).
Còn29 nhóm nghi trùng đã ghi, audit trùng ý xuyên bank chưa xong,4 stem cần quyết định và23 trường hợp thẻ riêng.
Chưa nghiệm thu toàn track; chưa seed/deploy các lô mới agents/LLMOps/graph.
Bản phát hành34 câu `ba65249` đã triển khai theo phạm vi riêng, không đại diện toàn350 câu.

<!-- graph-bank-current -->

Hiện hành: đã rà350/350 câu, còn0. Lô graph rà đủ30 câu, sửa30 lời giải và thứ tự lựa chọn; giữ stem/ID/difficulty. Worker219 lượt và UI90 lượt đạt; validate/content:check exit0. Có29 nhóm nghi trùng đang mở. [Review chi tiết](graph-question-review.md), [chain hiện hành](practice/runtime-evidence/question-review-chain.json). Các số bên dưới là lịch sử từng lô; chưa nghiệm thu toàn track hoặc seed/deploy.

<!-- llmops-bank-current -->

Hiện hành: đã rà320/350 câu, còn30. Lô llmops rà đủ50 câu, sửa50 lời giải và thứ tự lựa chọn; giữ stem/ID/difficulty. Worker368 lượt và UI150 lượt đạt; validate/content:check exit0. Có26 nhóm nghi trùng đang mở. [Review chi tiết](llmops-question-review.md), [chain hiện hành](practice/runtime-evidence/question-review-chain.json). Các số bên dưới là lịch sử từng lô; chưa nghiệm thu toàn track hoặc seed/deploy.

<!-- agents-bank-current -->

Hiện hành: đã rà270/350 câu, còn80. Lô agents rà đủ50 câu, sửa50 lời giải và thứ tự lựa chọn; giữ stem/ID/difficulty. Worker359 lượt và UI150 lượt đạt; validate/content:check exit0. Có22 nhóm nghi trùng đang mở. [Review chi tiết](agents-question-review.md), [chain hiện hành](practice/runtime-evidence/question-review-chain.json). Các số bên dưới là lịch sử từng lô; chưa nghiệm thu toàn track hoặc seed/deploy.

<!-- safety-bank-current -->

Hiện hành: đã rà220/350 câu, còn130. Lô safety rà đủ40 câu, sửa40 lời giải và thứ tự lựa chọn; giữ stem/ID/difficulty. Worker280 lượt và UI120 lượt đạt; validate/content:check exit0. Có18 nhóm nghi trùng đang mở. [Review chi tiết](safety-question-review.md), [chain hiện hành](practice/runtime-evidence/question-review-chain.json). Các số bên dưới là lịch sử từng lô; chưa nghiệm thu toàn track hoặc seed/deploy.

<!-- text-to-sql-bank-current -->

Hiện hành: đã rà180/350 câu, còn170. Lô text-to-sql rà đủ40 câu, sửa36 lời giải và thứ tự lựa chọn; giữ stem/ID/difficulty. Worker280 lượt và UI120 lượt đạt; validate/content:check exit0. Có13 nhóm nghi trùng đang mở. [Review chi tiết](sql-question-review.md), [chain hiện hành](practice/runtime-evidence/question-review-chain.json). Các số bên dưới là lịch sử từng lô; chưa nghiệm thu toàn track hoặc seed/deploy.

<!-- rag-bank-current -->

Hiện hành: đã rà140/350 câu (foundations50, LLM40, RAG50), còn210. RAG sửa40 lời giải và thứ tự lựa chọn; không đổi stem/ID/rubric/difficulty. Native reference kiểm RRF, recall khác hit và ranh giới cache/tenant/delete; chưa chạy pgvector hoặc managed search. Worker362 lượt và UI150 lượt đạt; essay dùng stub. Có10 nhóm nghi trùng còn mở, chưa áp dụng thay thế. [Review RAG](rag-question-review.md), [chain hiện hành](practice/runtime-evidence/question-review-chain.json). Những số phía dưới là lịch sử từng lô. Chưa nghiệm thu toàn track, không seed/deploy.

<!-- llm-bank-current -->

Hiện hành: đã rà90/350 câu qua foundations50 và llm-basics40, còn260 câu. Lô LLM sửa28 lời giải và hai lựa chọn factual, giữ mọi stem/ID;296 lượt worker và120 lượt UI đạt. Năm nhóm ứng viên trùng ý còn mở, stem Q8 cần sửa mô tả hai ngôn ngữ vẫn chờ duyệt. [Review LLM](llm-question-review.md), [chain nguồn hiện hành](practice/runtime-evidence/question-review-chain.json). Báo cáo foundations bên dưới là mốc lô trước; các receipt cũ được giữ, không chạy lại assertion mọi nguồn khác còn nguyên khi lô tiếp theo đã sửa một bank. Chưa review ngữ nghĩa hết324 thẻ, chưa nghiệm thu toàn track hoặc seed/deploy.

# Tiến độ review AI Engineering

## Hiện hành — rà ngân hàng nền tảng B1

Đã đọc và ghi nhận xét từng câu của **50/50 câu foundations**, trên tổng 350 câu của track. Sửa 17 lời giải và đổi thứ tự lựa chọn để bỏ chu kỳ đáp án 0–1–2–3 có trong cả 50 câu. Giữ stem, type, difficulty, thứ tự câu và nội dung đáp án đúng; cập nhật answer theo vị trí mới. Không coi phân bổ vị trí cân bằng là hiệu chỉnh chất lượng/độ khó.

[Nhận xét từng câu, nguồn và giới hạn](foundation-question-review.md). Ba cặp ứng viên trùng quyết định Q4/Q40, Q12/Q41, Q16/Q39 chưa thay stem; cần đề khác kỹ năng và duyệt ID. Còn 300 câu trong bảy bank cần đi qua lượt review này và đối chiếu toàn ngân hàng, cùng phần rà ngữ nghĩa 324 thẻ. Bài giảng đã được sửa/kiểm trước không thay thế việc kiểm câu hỏi/thẻ.

Hàm grade thực của worker đạt 350 lượt, React Exam đạt 150 lượt desktop/mobile/dark; API kiểm bằng fixture riêng, không ghi D1 hoặc gọi model. Đã xem ảnh mobile Q19 sau sửa. validate/content:check exit0; đủ 350 ID câu giữ nguyên so đầu lô và mọi nguồn ngoài foundations giữ hash. Snapshot/receipt đầy đủ ở [foundation-question-review](practice/runtime-evidence/foundation-question-review/check.json).

23 trường hợp thẻ cũ trong [card-migration-map](card-migration-map.md) vẫn chưa áp dụng. Không seed/deploy lô này; chưa nghiệm thu toàn track hoặc nhận đã hết trùng ý.

## Bài giảng và runtime đã thực hiện trước

38 library, 30 learn và 71 guide path đã qua review bài giảng; Cypher/MCP thực và render toàn bộ sơ đồ có bằng chứng riêng. Xem [review bài giảng](lecture-review.md), [runtime](runtime-check-report.md) và [curriculum](curriculum.md). Những ghi chú không đổi 18 file deck/question trong báo cáo cũ mô tả thời điểm của lượt review bài giảng; lượt ngân hàng nền tảng hiện hành đã sửa một file câu hỏi như ghi ở trên.

## Cập nhật hiện hành — phương án B cho 23 ID thẻ

Đã duyệt và áp dụng vào source: 14 thẻ chuyển sang deck graph tùy chọn, giữ nguyên ID; 9 bản dư được lưu trữ và map tới canonical, không gộp state/log. [Đối chiếu chi tiết](legacy-card-review.md), [map](card-migration-map.md), [so sánh ID bằng script](practice/compare_legacy_card_ids.py) và [kết quả](practice/runtime-evidence/legacy-card-id-comparison.json). Fixture SQL giữ nguyên 31 card state và 62 review log mẫu, test user collision/missing canonical/idempotence đạt. `validate`, `content:check`, `typecheck` đạt. Migration chưa chạy trên D1; chưa seed/deploy. Track vẫn chưa nghiệm thu vì các nhóm câu hỏi trùng ý/front/stem còn mở.
# 2026-12-05 — P0: kiểm hợp đồng lịch sử câu hỏi

Đã lập [bảng 46 câu giữ ID nhưng đổi options/answer và tái hiện Worker](question-history-contract-review.md). Thực thi code thật với SQLite trong bộ nhớ và phép hoán vị option từ seed: 80 câu selectable, 416 response, 34 câu đối chứng. Có 36 câu đổi đúng/sai cho ít nhất một response; cả 46 câu có vị trí đổi chữ. Short đã chấm và long đã nộp vẫn giữ response/correct cũ nhưng trả payload hiện tại; short chưa chấm dùng đáp án mới khi chấm. Chưa kiểm HTTP/render UI hoặc kết luận lịch sử production bị hỏng. Ba ID chưa khớp và migration thẻ vẫn chờ quyết định; không sửa câu hỏi/code app, không seed/deploy. Lần thử 02 bị loại vì domain anchor/seed transform, bản sửa 03 có dữ liệu đầy đủ và hash riêng.



## Concept links for eight path lessons ? 2026-12-06

G?n concepts t? registry cho 8 lesson path v? agent authority, durable reservation, ops eval/evidence v? graph path/provenance/cost. Kh?ng ??i lesson ID hay n?i dung. Trong l?n validate to?n repo, s? content item ch?a g?n concept gi?m 822?814; registry c? 34 concepts, 585?603 concept links, exact duplicate article groups v?n l? 0. Receipt: [path-concept-annotations.json](practice/runtime-evidence/path-concept-annotations.json).
Kh?ng seed/deploy.


## 2026-12-06 ? render l?i to?n b? s? ?? AI sau c?p nh?t ngu?n

D?ng app hi?n h?nh r?i render ?? 30 b?i learn, to?n b? 206 b??c ? desktop/mobile/dark (618 tr?ng th?i), v? ki?m chuy?n ??ng cho 30 b?i. K?t qu?: 0 l?i h?nh h?c, 0 l?i trang, 0 tr?ng th?i l?ch YAML, 0 tr?n ngang, 30/30 animation ??t; hash c?a c? 30 YAML tr?ng ngu?n v?a render. Receipt: `practice/runtime-evidence/2026-12-06-current-render-full/render-results.json`.

Ch?y th?nh c?ng hai script g?c m? package scripts g?i: `node scripts/seed.mjs --check` v? `node scripts/content-report.mjs --check`; b?o c?o to?n repo ghi 0 nh?m b?i tr?ng ch?nh x?c. D?ng Node 24.23.0 portable ?? ki?m checksum, kh?ng seed/deploy. T?m t?t hi?n h?nh n?m trong `lecture-review-validation.json`.
