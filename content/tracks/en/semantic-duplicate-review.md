# EN: rà thủ công các ứng viên trùng ý

## Kết quả áp dụng mới nhất — 2026-12-06

Người dùng đã cho phép thay một câu ở mỗi cặp trùng. Đã xử lý 10 câu thuộc các nhóm
được xác nhận trong các lượt full-field, giữ type/difficulty, ghi old→new và không seed.
Chi tiết và bằng chứng tại `question-review-decisions.md` cùng
`practice/runtime-evidence/2026-12-06-semantic-duplicate-migrations.json`.
Các ghi chú “pending approval” phía dưới là ghi chép trạng thái cũ; chúng không mô tả
trạng thái source hiện tại. Cần chạy lại candidate scans theo source mới; việc thay các
cặp đã xác nhận chưa tự chứng minh không còn trùng ngữ nghĩa ngoài các candidate đã rà.

## Cập nhật shortlist 2026-12-06

Đã chạy lại candidate scan trên source hiện hành, trong từng domain. Phương pháp là TF-IDF/cosine trên `stem` sau khi bỏ từ chức năng và các từ chỉ dẫn đề phổ biến; ngưỡng 0,12 tạo 506 cặp ứng viên (grammar 191, reading 218, vocabulary 71, writing 26). Đã đọc 12 cặp có điểm cao nhất/domain cùng stem, options, answer và explanation. Đây chỉ là cách ưu tiên đọc: stem dài dùng chung passage hoặc format vẫn làm điểm cao; cặp khác từ vựng nhưng cùng mục tiêu có thể bị bỏ sót. **Đây là snapshot primary cũ**; con số 458 chưa đọc không còn là số hiện hành. Secondary scan sau đó tạo 399 cặp và đã rà đủ trường cho tất cả; phạm vi/giới hạn mới nhất nằm trong `review-progress.md` và `lecture-review-validation.json`.

Tại thời điểm snapshot này, shortlist tìm thêm một cặp trùng ở vocabulary và một cặp grammar; bảng dưới ghi ba cặp khi đó. Các lượt full-field sau xác nhận thêm các cặp và một số phương án thay đã được thay thế. Đọc bảng “Đề thay thế hiện hành” bên dưới và `question-review-decisions.md` để xem mapping đang chờ duyệt. Chưa sửa bank cho các mục pending.

| Domain / vị trí YAML (1-based) | ID hiện tại | So sánh yêu cầu, đáp án và kỹ năng | Trạng thái |
|---|---|---|---|
| grammar #84 | `s_5e30311399d0f680` | Hai thì trong mô tả hiện trạng bản đồ và thay đổi quá khứ có tự là lỗi không? | Giữ |
| grammar #90 | `s_ebbaa442f9f81002` | Hai thì trong “yesterday” và thói quen “now” có phù hợp không? Cùng kết luận và cùng reasoning với #84. | Thay đề xuất, cần duyệt |
| grammar #10 | `s_79102c09149eae49` | `would rather + subject + past simple` ở dạng phủ định, yêu cầu người khác không hút thuốc. | Giữ dạng phủ định |
| grammar #27 | `s_f448af926527c421` | Cũng `would rather + subject + past simple` ở dạng phủ định, yêu cầu người khác không mở cửa sổ. Cùng polarity, cùng quy tắc và cùng chức năng. | Thay đề xuất, cần duyệt |
| vocabulary #3 | `s_dec00cc898985edd` | Điền `put` trong “put a strain on public services”. | Giữ |
| vocabulary #26 | `s_a1e23a1e8fba9f97` | Điền `pressure` trong “put enormous pressure on public services”. Cùng collocation, ngữ nghĩa và khung tình huống với #3. | Thay đề xuất, cần duyệt |

### Đề thay thế hiện hành — đang chờ duyệt

Các phương án ban đầu bên dưới đã được thay bằng đề cụ thể trong [question-review-decisions.md](question-review-decisions.md). ID trong bảng dưới đây đã được tính lại từ stem hiện hành; không có thay đổi nào vào question bank.

| Cặp | Stem đề nghị | ID cũ → ID mới |
|---|---|---|
| Grammar #10/#27 | `Bậc 2 · After the date caused confusion, Maya avoided ___ date-only wording in future invitations.` Đáp án `using`; kiểm `avoid + V-ing`. | `s_f448af926527c421` → `s_9d0ca2734cf5da05` |
| Grammar #84/#90 | `Bậc 5 · By the time Maya noticed the error, the invitation ___ already been sent.` Đáp án `had`; kiểm past perfect passive theo mốc quá khứ. | `s_ebbaa442f9f81002` → `s_88fd6f4f17b03640` |
| Vocabulary #3/#26 | `Bậc 3 · Local clinics are struggling to ___ demand during the morning rush.` Đáp án `meet`; kiểm collocation `meet demand`. | `s_a1e23a1e8fba9f97` → `s_32785e34eb4a1f58` |

Các stem khác từng đề nghị cho ba cặp này (present continuous, `would rather` khẳng định, `meet the deadline`) đã bị supersede và không còn là phương án xin duyệt.

Chỉ số trong phần ghi chú cũ dưới đây được lập theo index zero-based; bảng cập nhật này dùng số thứ tự YAML one-based. Nội dung ở phần ghi chú cũ vẫn ghi lại các cặp đã kiểm trước đó.

## Phạm vi và giới hạn

- Bank hiện có 295 câu. Kiểm chuẩn hóa exact stem/front cho kết quả 0 trùng exact; audit old→new xác nhận 2 thay thế đã duyệt và không có ID mất ngoài manifest.
- Dùng độ giống từ vựng để tìm ứng viên, rồi đọc lại prompt, đáp án và kỹ năng cần đo. Điểm giống chỉ giúp xếp hàng kiểm tra; nó không tự kết luận hai câu trùng. Đoạn đọc dùng chung và format IELTS dùng chung tạo nhiều false positive.
- Lượt này rà thủ công các cặp nổi bật dưới đây; chưa rà thủ công hết mọi cặp trong 295 câu. Vì vậy chưa kết luận toàn bank semantic duplicate-free.

## Cặp cần quyết định

| Vị trí | ID hiện tại | Nhận xét | Trạng thái |
|---|---|---|---|
| grammar.yaml #84 | `s_5e30311399d0f680` | Hỏi liệu hai thì khác nhau trong một mô tả có tự là lỗi; đáp án đúng nêu một vế nói hiện trạng bản đồ, vế kia nói thay đổi quá khứ. | Giữ |
| grammar.yaml #90 | `s_ebbaa442f9f81002` | Cũng hỏi liệu hai thì khác nhau có phù hợp; lời giải dùng sự việc hôm qua và thói quen hiện tại. Đáp án và lý do lặp kỹ năng của #84. | Thay đề xuất; cần duyệt vì sửa stem đổi ID |

Ghi chú lịch sử: phương án present simple/present continuous ở bản review cũ đã được thay bằng đề past perfect passive ở bảng “Đề thay thế hiện hành” phía trên. Dùng `question-review-decisions.md` làm nguồn quyết định mới nhất; chưa có đề nào trong nhóm này được áp dụng.

## Cặp gần nhau nhưng khác yêu cầu hoặc kỹ năng

| Vị trí | Lý do không gộp |
|---|---|
| vocabulary.yaml #11 và #23 | #11 chọn collocation với *make*; #23 chọn *reach an agreement / pay attention / take responsibility* và phân biệt *make a suggestion*. Cùng format, tập từ và đáp án khác. |
| grammar.yaml #49 và #51 | #49 phân biệt relative clause xác định nhóm cần email; #51 thêm thông tin không xác định về một Mai đã biết. Khác chức năng dấu phẩy và reference. |
| grammar.yaml #79 và #86 | #79 kiểm punctuation khi nối independent clauses; #86 kiểm suy luận tỷ trọng giữa hai populations. Dùng chung từ “câu” nhưng không cùng learning outcome. |
| reading.yaml #22 và #27 | #22 hỏi giờ kết thúc (7 p.m.); #27 hỏi khoảng thời lượng (1 giờ). Dùng cùng mốc nguồn nhưng yêu cầu lấy thông tin khác. |
| writing.yaml #0 và #5 | Cùng dạng Task 2 discussion nhưng chủ đề và lập luận cần viết khác nhau; đây là cùng format bài thi, không phải cùng đề. |

## Quyết định chưa thay đổi

Chưa sửa stem, options, đáp án, ID hoặc migration manifest cho ba cặp trên. Chỉ áp dụng sau khi người dùng duyệt old→new; `lecture-review-validation.json` tiếp tục để `fully_duplicate_free: false` cho tới khi rà hết candidate phù hợp và xử lý mọi cặp trùng đã xác nhận.



## Secondary candidate scan - 2026-12-06

The reproducible stem-only TF-IDF scan produced 403 candidates: grammar 147, reading 200, vocabulary 47, writing 9. All 403 were screened at the prompt and learning-target level. No new confirmed duplicate was found. The three known pairs remain grammar #10/#27, grammar #84/#90, and vocabulary #3/#26; each replacement still awaits approval.

The closest candidates included related but distinct tasks: fronted preposition versus relative-object omission; passive-form recognition versus explaining why passive foregrounds an action; and agent attribution in a dangling participial clause versus subject roles in a reported question. Reading candidates reuse a small set of passages, but ask for separate facts or inferences such as date, fee, duration, reference, sequence, paragraph purpose, or whether a claim is supported. Some writing candidates reuse a sample response while asking separate questions about task completion, subscores, generalization, or evidence for a global comparison.

This pass compared stems and stated learning targets; it did not inspect every option and explanation. Its ranking differs from the primary scan, so it does not reduce that scan's 458 not-manually-reviewed candidates. Full-track semantic duplicate-free remains unproven. Reproduce the saved ranking with `practice/secondary_semantic_scan.py --limit 200`; evidence is under `practice/runtime-evidence/2026-12-06-secondary-semantic-scan/`.

## Full-field review — secondary ranks 141–150, 2026-12-06

Read the stem, options, keyed answer, and explanation for ten grammar pairs and ten reading pairs from ranks 141–150 of the independent secondary ranking. No additional duplicate was confirmed in this batch. Closest overlaps were: `be used to + V-ing` in a contextual single-choice item versus a multi-select item that also tests a noun complement; several grammar questions that share reported-speech/relative-clause terminology but test different transformations; reading questions that reuse the same club notice but ask for name, fee, object to bring, duration, or capacity; and separate interpretation versus percentage-change questions on the same graph. These are related learning targets or shared source material, not the same answer task. The three previously confirmed EN duplicate pairs remain pending approval and are not counted as cleared by this batch.

The field-level pass corrected only non-stem copy: grammar #73 explanation spacing, grammar #84 a distractor's description of `was replaced`, reading #45 a distractor and its Not Given rationale, and reading #62 ranking options/explanation. Their stems, answer indices, and IDs were unchanged. It also reconfirmed unresolved malformed stems at grammar #73 and reading #62/#68; those are listed for ID-aware review, not changed here. Validate/content:check passed after these edits. The primary scan's remaining candidate review is still open, so this batch does not establish bank-wide semantic duplicate-free status.

## Full-field review — secondary reading ranks 151–160, 2026-12-06

Read the complete prompt, choices, keyed answer, and explanation for ten additional Reading pairs. No new exact or semantic duplicate was confirmed. Several pairs reuse a common chart/table premise but test different operations: ranking by year, summing category shares, converting a share to a count under an explicit hypothetical total, and calculating relative change. Writing-rubric pairs distinguish a missing-overview diagnosis from applying a per-task pass gate. One near-overlap remains worth tracking: #8 and #12 both use the claim that EV environmental benefit varies with electricity sources; one asks for an inference, the other for a matching heading. They are different question tasks, but share the same central idea. No change made pending broader review of content redundancy.

Corrected the non-stem explanation in Reading #63 so that the 40%→20% share change is not mistaken for a known change in absolute journey count, frequency per driver, or population. Its stem, options, answer index, and ID remain unchanged. Five more malformed stems (#63, #64, #70, #78, #80) now have explicit old→new proposals; no stem changed. These join the three proposed in the previous batch, for eight newly identified proposals. Proposal IDs were recomputed and collision-checked against the current bank. Primary scan work and the three confirmed duplicate replacements remain open; this sample does not prove full-bank duplicate-free status.


## Full-field review — secondary reading ranks 161–170, 2026-12-06

Read all ten pairs including their options, keyed answers and explanations. No new duplicate was confirmed. The pairs separate vocabulary meaning, first-attempt score versus supported review score, capacity inference versus faithful paraphrase, relative percentage changes versus absolute counts, and content evidence from completion/time-recording rules. Repeated T/F/NG format across different passages is format reuse, not the same claim or answer task. No source content changed in this batch. Some rows repeat questions already examined in preceding rank windows, so counts refer to ranking rows rather than unique questions. The primary scan’s 458 unreviewed candidates remain untouched by this secondary ranking; full-track semantic duplicate-free is still unproven.


## Full-field review - secondary reading ranks 171-180, 2026-12-06

Read all ten candidate pairs including prompts, choices, keyed answers and explanations. No new duplicate was confirmed. These pairs distinguish an initial listening score from later supported review, ASR transcript content from pronunciation/fluency evidence, familiar-prompt speed from transfer to a new prompt, complete-task scoring from item-level diagnosis, and sample score from an official full-test band. Reused scoring context and reading formats did not produce the same answer task. No source content changed in this batch. Several rows repeat questions seen in earlier ranking windows, so this is a review of ten ranked pairs, not ten new unique questions. The primary scan still has 458 candidates without manual review; full-track semantic duplicate-free remains unproven.


## Full-field review - secondary reading ranks 181-200, 2026-12-06

Read all twenty candidate pairs at ranks 181-200, including prompts, choices, keyed answers and explanations. No new duplicate was confirmed. Repeated club-notice pairs ask for different facts or distinct tasks (capacity inference, sharing method, heading, example sequence and accessibility rationale). Other close pairs separate rates from absolute quantities, process-stage counting from chart aggregation, and evidence sufficiency from scoring or completion claims. No source question changed in these batches. The bank still has unresolved malformed stems; seven more ID-changing copyedit proposals were added, bringing the new proposal set to fifteen. The primary semantic scan and the three already confirmed duplicate replacements remain open.


## Supplemental task-level similarity review - 2026-12-06

An additional within-domain scan compared each task prompt with its options, keyed answer and explanation; for Reading, the passage body was removed before comparison so shared passages did not dominate the score. Manual review of the highest-scoring pairs found no new confirmed duplicate beyond the three already listed. Grammar #30/#31 are a close but complementary pair: #30 checks the base form with subject I, while #31 checks third-person singular -s with Lan. Grammar #49/#56 test passive formation versus avoiding an unsupported agent; #8/#82 test despite + gerund versus despite the fact that + clause. Vocabulary #12/#24 use multi-select collocations but test different collocation sets. Reading #68/#70 calculate relative increase versus relative decrease; similar operation, distinct direction/data. Writing prompt pairs share IELTS task framing but use different topics or response requirements. This is a ranked review sample, not a full audit of all bank pairs. Three previously confirmed duplicates and the primary scan review remain open.


### Manual review of leading task-level candidates - 2026-12-06

Reviewed complete stems, options, keyed answers and explanations for the leading candidates in the regenerated task-level ranking. No additional duplicate was confirmed. Reading #21/#37 both involve the library, but #21 asks where the weekly meeting occurs while #37 asks where printed copies are available in a separate update; the source, requested fact and answer context differ. Marked as a near overlap to monitor, not a confirmed duplicate. Reading #80/#82 test different rules (a per-task score threshold versus whether a two-task, sixty-minute practice was actually completed); #82/#100 distinguish task completion from accounting for elapsed time and a supported pause; #99/#100 compare mismatched practice conditions versus recording one attempt's timing. Grammar #81/#84 test passive form versus whether mixed tenses can be justified by different time references. Vocabulary #37/#43 ask adjective meaning in a noun phrase versus choosing the adjective for a talk. The known duplicate pairs remain grammar #10/#27, grammar #84/#90, and vocabulary #3/#26; replacements still require the user's approval. The ranking is a prioritization aid and does not establish whole-bank semantic duplicate-free status. Evidence: `practice/runtime-evidence/2026-12-06-task-similarity-scan.json`; reproduce with `python practice/task_similarity_scan.py`.


### Additional full-field batch from task-level ranking - 2026-12-06

Read the complete prompt, choices, keyed answer and explanation for ten Grammar pairs and nine Reading pairs. No new duplicate was confirmed. Grammar pairs #8/#18 both exercise *despite* but contrast a gerund complement with a noun phrase; #70/#71 distinguish subject focus from inversion after a fronted restrictive adverbial; #49/#54 test passive formation versus a subject relative clause; #12/#48, #3/#46, #50/#55, #9/#70, #28/#72, #74/#98, and #15/#47 each assess different grammar targets or contrast complementary rules. Reading #11/#18, #2/#18, #10/#11, and #3/#11 reuse T/F/NG format but make claims about separate passages; #55/#57 use one passage to test a sentence-level reason versus its whole-text heading; #68/#69 test relative change versus aggregate percentage-point change; #78/#82, #78/#80, and #82/#99 separate different scoring, completion, and comparability rules. These are distinct answer tasks, even when they share a passage or a broad topic. No source question or ID changed.


### Vocabulary and Writing candidates - 2026-12-06

Reviewed the full wording and answer material for the remaining high-ranked Vocabulary candidates and compared all unique Writing prompts in the task-level candidate list. Found one additional semantic duplicate: Vocabulary #9 and #20 both test the same collocation *attribute X to Y*, with active/passive voice as the only material difference. Recommendation is to keep #20 (active transitive frame) and replace #9 with a distinct word-formation task; proposed old-to-new is recorded for approval in `question-review-decisions.md`. No source change made pending approval. Other close Vocabulary candidates test distinct targets: *useful* as adjective and *informative* as a description of a talk; cause/result expressions; claim strength and source attribution; and different multi-select collocation groups. Writing candidates share IELTS timing/rubric instructions but each prompt asks a different topic, chart, or response type; no repeated Writing prompt found in this ranked set.


### Additional confirmed duplicates and approval state - 2026-12-06

Full-field review confirmed two more duplicate pairs. Vocabulary #9 and #20 both test the collocation `attribute X to Y`; the active/passive voice shift is insufficient to make the vocabulary target distinct. Recommend keeping #20 and replacing #9 with a different word-formation item; proposed migration is recorded in `question-review-decisions.md` and awaits approval. Grammar #5 and #60 both test `whose + noun`; the relative-clause punctuation/context in #5 does not change the tested answer. The user approved replacing #60 with a possessive-determiner item. Applied source-only migration `s_a3d6d3656ad72e95` -> `s_f5b4013947dc58ad`, recorded in `practice/runtime-evidence/approved-question-migrations.json` and the dated evidence file. No seed/deploy. Reading #50/#57 remain a close pair: one interprets comma scope, the other selects the intended subgroup; kept as complementary, not confirmed duplicate.


### Additional Grammar duplicate - #17/#62 (2026-12-06)

Full-field review confirmed #17 and #62 both tested the same `which + verb` selection in a comma-delimited non-defining relative clause, with the same difficulty and answer choices. The user approved keeping #17 and replacing #62 with a word-form task for `punctually`. Applied source-only migration `s_94fa51f8afcbf2d6` -> `s_a00b28ba17b76746`; evidence is in `practice/runtime-evidence/approved-question-migrations.json` and `practice/runtime-evidence/2026-12-06-approved-grammar-adverb.json`. No seed/deploy.


### Additional Reading duplicate - #33/#37 (2026-12-06)

The full-field review found that Reading #33 and #37 both tested the printed-copy location from the same update: #33 rejected ?only online? because printed copies were at the library; #37 directly asked for that location. The user approved keeping #37 and replacing #33 with retrieval of the total registration-email count (18). Applied source-only migration `s_e0bc80180995bb26` -> `s_db6030bc0e8f0737`; recorded in the approved migration manifest and `practice/runtime-evidence/2026-12-06-approved-reading-location-dedupe.json`. The rest of Reading task-level ranks 31-66 were checked against full prompts, options, answers and explanations; no additional duplicate was confirmed. No seed/deploy.


### Completion of current task-level candidate set - 2026-12-06

Completed full-field review of all 132 candidate pairs in the current within-domain task/options/answer/explanation scan: Grammar 36, Reading 65, Vocabulary 8 and Writing 23. Four additional semantic duplicates were confirmed in this scan or direct comparison: Vocabulary #9/#20, Grammar #5/#60, Grammar #17/#62, and Reading #33/#37. Three approved replacements are applied source-only; Vocabulary #9/#20 remains pending approval. No other duplicate was confirmed within these 132 candidate pairs. This does not establish full-track duplicate-free status: a separate primary stem scan still has 458 candidates without full-field review, and similarity ranking cannot rule out overlaps it did not surface.


### 2026-12-06 ? current stem-scan ranks 13?20, full-field review

Recomputed the stem-only ranking on current question YAML: 399 candidates (Grammar 143, Reading 200, Vocabulary 47, Writing 9). Full-field reviewed 19 previously unreviewed candidates from ranks 13?20 in Grammar, Reading and Vocabulary; five pairs in that range had already been reviewed and were rechecked against the current questions. No new semantic duplicate was confirmed. Two pairs are related but distinct: reported-speech form versus interpreting the speaker/time reference, and irregular noun formation versus contextual prefix/suffix formation. The evidence stores both complete questions, options, keyed answers and explanations for audit. See `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-13-20.json`.

This does not prove the whole bank duplicate-free. The older ?458 remaining? figure describes an earlier 506-candidate snapshot and is not a current remaining-count after the approved question replacements. The current candidate set must be tracked from its evidence; only this batch is newly cleared here. No question stem or ID changed; no seed/deploy.


### 2026-12-06 ? current stem-scan ranks 21?30, full-field review

Reviewed 24 new pairs in Grammar, Reading and Vocabulary from ranks 21?30, including complete options, keyed answers and explanations; six pairs in that range had already been reviewed and were rechecked. No new semantic duplicate was confirmed. Several candidates share a broad skill family (plural forms, passive voice, reported speech, or ?make? phrases) but test different operations, time references, or lexical meanings; the evidence records why each is retained as distinct. The same-passage Reading candidates target separate facts or distinct retrieval/inference operations. Full pair evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-21-30.json`.

Across the two current stem-scan batches, 43 new candidate pairs have now received full-field review and no new duplicate was found. The whole-bank semantic audit remains open; no question stem or ID changed, and there was no seed/deploy.


### 2026-12-06 ? current stem-scan ranks 31?35, full-field review

Compared all 15 current candidate pairs in this rank band across complete stems, answer options, keyed answers and explanations. Thirteen ask distinct facts, language forms or lexical targets. The known Grammar #10/#27 duplicate remains unresolved pending its previously requested approval. This pass found a new Vocabulary duplicate: #49 and #68 both test why replacing `useful` with a stronger, non-equivalent adjective changes the source claim. Proposed keep #68; replace #49 with a contextual question on `concise`. Proposed mapping `s_1d47ee41f8931284` -> `s_b3794f5a0c1a7b8f`; source remains unchanged pending approval. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-31-35.json` and `question-review-decisions.md`.


### 2026-12-06 ? current stem-scan ranks 36?45, full-field review

Compared 30 candidate pairs across Grammar, Reading and Vocabulary, including full stems, options, keyed answers and explanations. One pair had already appeared in a full-field task ranking. No new duplicate was confirmed. The closest cases were retained as complementary: future time clauses versus future conditionals; related reported-speech tasks that ask for different information; plural marking versus agreement; and repeated questions on one Reading notice that retrieve distinct facts or make distinct inferences. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-36-45.json`. No question source or ID changed; no seed/deploy.


### 2026-12-06 ? current stem-scan ranks 46?50, full-field review

Reviewed 12 candidate pairs in this rank band across complete prompts, options, keyed answers and explanations; the Vocabulary ranking has only two candidates at these ranks. No new duplicate was found. The known Grammar #84/#90 duplicate appeared again and remains pending approval. The same-source Reading questions retrieve different notice facts, while the repeated survey passage items test separate reference, heading, tool and connector operations. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-46-50.json`. No question source or ID changed; no seed/deploy.


### 2026-12-06 ? current stem-scan ranks 51?55, full-field review

Reviewed ten available Grammar and Reading candidates in full; one had already been reviewed after the approved Reading replacement. No new semantic duplicate was found. The paired items test distinct targets such as plural formation versus relative-clause structure, passive voice versus supported inference, agenda retrieval versus pronoun reference, and count retrieval versus truth classification. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-51-55.json`. No question source or ID changed; no seed/deploy.


### 2026-12-06 ? current stem-scan ranks 56?65, full-field review

Reviewed 20 Grammar and Reading candidates with complete prompt, options, keyed answer and explanation; three had already been reviewed and were rechecked. No new duplicate was confirmed. The Reading pairs reuse two passages but ask for distinct sequence, count, reference, heading, or truth-classification tasks. The Grammar pairs cover separate operations such as passive transformation, embedded-question word order, relative-clause roles, and possessive/adverb forms. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-56-65.json`. No question source or ID changed; no seed/deploy.


### 2026-12-06 ? current stem-scan ranks 66?75, full-field review

Reviewed 20 Grammar and Reading pairs in full; two had already been covered and were rechecked. No new semantic duplicate was confirmed. Related forms such as subject-relative omission versus passive transformation, and reported/past references versus present habits, ask different operations. Repeated Reading passages ask for distinct counts, locations, sequencing, pronoun references, headings, or whether separate claims are stated. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-66-75.json`. No question source or ID changed; no seed/deploy.


### 2026-12-06 ? current stem-scan ranks 76?85, full-field review

Reviewed 20 Grammar and Reading candidates with complete stems, options, keyed answers and explanations; three pairs had previous full-field evidence and were rechecked. No new semantic duplicate was found. Reading pairs from the same notices test distinct scheduled facts, missing information, or the difference between literal retrieval and inference. Grammar candidates similarly ask for different forms such as future passive, relative clauses, and conditional meaning. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-76-85.json`. No question source or ID changed; no seed/deploy.

### 2026-12-06 ? current stem-scan ranks 86?95, full-field review

Reviewed 20 Grammar and Reading candidates in full; 0 had earlier pair-level evidence and were rechecked. No new semantic duplicate was confirmed. Same-passage Reading candidates test distinct retrieval, vocabulary, heading, or evidence-inference operations; Grammar candidates share related forms but require different transformations or interpretations. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-86-95.json`. No question source or ID changed; no seed/deploy.

### 2026-12-06 ? current stem-scan ranks 96?105, full-field review

Reviewed 20 Grammar and Reading candidates in full; none repeated an exact previously documented pair. One new semantic overlap was identified: Grammar Q13/Q77 test the same mixed-conditional target; recommendation and old?proposed ID mapping are recorded in question-review-decisions.md pending approval. Corrected spacing in three existing Reading items? options/explanations without changing any stem or ID. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-96-105.json`. No seed/deploy.

### 2026-12-06 ? current stem-scan ranks 106?115, full-field review

Reviewed 20 Grammar and Reading candidates in full; 0 repeated exact pairs were rechecked. No new semantic duplicate was confirmed. Repeated-passage Reading pairs test separate detail retrieval, reference resolution, heading choice, discourse function, or evidence limits; Grammar pairs test different structures or reasoning targets. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-106-115.json`. No question source or ID changed; no seed/deploy.

### 2026-12-06 ? current stem-scan ranks 116?125, full-field review

Reviewed 20 Grammar and Reading candidates in full; 0 repeated exact pairs were rechecked. No new semantic duplicate was confirmed. Reading items reusing passages ask for different details, reference resolution, modality, headings, or evidence classification; Grammar items target distinct structures and interpretations. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-116-125.json`. No question source or ID changed; no seed/deploy.

### 2026-12-06 ? current stem-scan ranks 126?135, full-field review

Reviewed 20 ranked Grammar and Reading candidates in full; 0 exact pairs were previously reviewed. No new duplicate appeared among these ranked pairs. A supplemental cross-rank check found one confirmed overlap: Grammar #85/#95 both test the subject of an introductory participle. Proposed copyedit/replacement with old?new IDs is in `question-review-decisions.md` and awaits approval; no question source or ID changed. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-126-135.json`. No seed/deploy.

### 2026-12-06 ? Grammar ranks 136?143 and Reading ranks 136?145

Reviewed 18 ranked pairs across the final Grammar ranks and Reading ranks 136?145; 0 exact pairs had prior evidence. One Grammar duplicate was confirmed: Q12/Q20 both test be used to + gerund. The keep/replace recommendation and old?new ID mapping are pending approval. No question source or ID changed; no seed/deploy. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-136-145.json`.

### 2026-12-06 ? Reading ranks 146?155, full-field review

Reviewed 10 Reading candidates in full; 0 exact pairs had previous evidence. One duplicate was confirmed: Q82/Q99 use the same Writing record and repeat the same completion/comparability lesson. Proposed keep/replace and old?new mapping are pending approval; no source question or ID changed. Other same-passage tasks assess separate details or calculations. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-146-155.json`. No seed/deploy.

### 2026-12-06 ? Reading ranks 156?165, full-field review

Reviewed ten Reading candidates in full; 0 exact pairs had earlier evidence. No new duplicate was confirmed. The candidates separate scoring scope from rubric thresholds, source retrieval from evidence classification, absolute counts from relative change, and initial performance from completion or transfer. The previously identified #82/#99 duplicate remains approval-pending and was not reclassified. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-156-165.json`. No source change, ID change, seed, or deploy.

### 2026-12-06 ? Reading ranks 166?175, full-field review

Reviewed ten Reading candidates in full; 0 exact pairs had earlier evidence. No new duplicate was confirmed. The pairs separate evidence classification, percentage calculations, completion/time records, transfer, and confounder inference. The previously identified #82/#99 duplicate remains approval-pending and is not counted again. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-166-175.json`. No source/ID change; no seed/deploy.

### 2026-12-06 ? Reading ranks 176?185, full-field review

Reviewed ten current Reading-ranking pairs in full; 0 exact positional pairs had evidence in the current follow-up ledger. No new duplicate was confirmed. Several pairs concern related assessment/data literacy but ask for separate decisions: score retrieval versus score conversion, source-measure selection versus claim scope, and logged completion versus per-task rubric thresholds. Prior independent-ranking reports contain related reviews but are not pair-mapped to this current snapshot. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-176-185.json`. No source/ID change; no seed/deploy.

### 2026-12-06 ? Reading ranks 186?195, full-field review

Reviewed ten current Reading-ranking pairs in full; 0 exact positional pairs were already in the current follow-up ledger. No new duplicate was confirmed. Shared chart or passage contexts test distinct calculations, source details, evidence boundaries, or task-completion criteria. The earlier #82/#99 replacement proposal remains pending and was not counted again. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-186-195.json`. No source/ID change; no seed/deploy.

### 2026-12-06 ? Reading ranks 196?200, full-field review

Reviewed all five remaining Reading candidates in the current ranking; 0 exact pairs had previous evidence in the current follow-up ledger. No new duplicate was confirmed. The shared club notice, chart and process contexts test different source details, calculations, or evidence-preserving decisions. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-196-200.json`. No source/ID change; no seed/deploy.

### 2026-12-06 ? Vocabulary all 47 current candidates

All 47 current Vocabulary candidate pairs were compared across full stems, types, difficulty, options, answers and explanations. No new duplicate was found. Reconfirmed known pending duplicates #3/#26 and #49/#68 in the ranked candidates, plus supplemental known duplicate #9/#20; each remains unchanged pending approval. Close cause collocations use different frames; shared multi-select format or a semantic field does not alone make the target duplicate. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-vocabulary.json`. No seed/deploy.

### 2026-12-06 ? Writing all 9 current candidates

Reviewed all nine Writing candidate pairs including full prompt, rubric answer and guidance. No duplicate prompt found: pairs that share IELTS Task 1/Task 2 format use distinct topics, data, chart type or response requirements. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-writing.json`. No seed/deploy.


## Follow-up ranks 1?12 ? current secondary scan (2026-12-06)

Full-field review of 12 Grammar and 12 Reading candidate pairs, including type, difficulty, all options, keyed answer, and explanation. No new duplicate confirmed. Two Grammar pairs were also present in the separate task-similarity ranking and were reconfirmed. Reading pairs reuse two short passages but ask different explicit facts, missing-information questions, or arithmetic/evidence operations. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-1-12.json`. No question source/ID change; no seed/deploy. The current secondary stem candidate list is now fully field-reviewed; the separate primary task-similarity scan and whole-bank coverage remain incomplete.
