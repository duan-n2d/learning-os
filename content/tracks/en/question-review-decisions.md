# Câu hỏi trùng ý: thay thế đã được duyệt và áp dụng

## Trạng thái hiện hành — 2026-12-06

Theo quyết định người dùng cho phép thay một câu ở mỗi cặp trùng, 10 câu đã được thay
trong source YAML. Các cặp đã xử lý: Grammar #10/#27, #84/#90, #13/#19/#77 (giữ #13,
thay #19 và #77), #85/#95, #12/#20; Vocabulary #3/#26, #9/#20, #49/#68; Reading
#82/#99. Type và difficulty giữ nguyên; ID mới tính từ stem và ghi trong
`practice/runtime-evidence/approved-question-migrations.json` và
`practice/runtime-evidence/2026-12-06-semantic-duplicate-migrations.json`.
Không seed/deploy. Những đoạn “chờ duyệt” bên dưới là trạng thái lịch sử, được supersede
bởi mapping mới nhất; nhóm mixed-conditional giữ #13 và thay hai câu còn lại để loại
trùng trong cả nhóm ba câu.

| Domain / vị trí | ID cũ → ID mới | Câu được giữ |
|---|---|---|
| Grammar #27 | `s_f448af926527c421` → `s_9d0ca2734cf5da05` | #10 `s_79102c09149eae49` |
| Grammar #90 | `s_ebbaa442f9f81002` → `s_88fd6f4f17b03640` | #84 `s_5e30311399d0f680` |
| Grammar #19 | `s_a11055ca050a0d0f` → `s_70d343364e9278b1` | Mixed conditional #13 `s_67f31ec5aa4dcafa` |
| Grammar #77 | `s_d5190f306da16f16` → `s_af7097b824a50832` | Mixed conditional #13 `s_67f31ec5aa4dcafa` |
| Grammar #95 | `s_343035666762423a` → `s_02ce21881bfa62fd` | Dangling-participle #85 `s_4870da09402a3482` |
| Grammar #20 | `s_dfba9b89cb78def9` → `s_23ee0975ae0973ec` | #12 `s_9f4b36c1c76121f4` |
| Vocabulary #26 | `s_a1e23a1e8fba9f97` → `s_32785e34eb4a1f58` | #3 `s_dec00cc898985edd` |
| Vocabulary #9 | `s_6ab3315cb2e18c77` → `s_dad901585ba24c38` | #20 `s_a9ff295475d64fc6` |
| Vocabulary #49 | `s_1d47ee41f8931284` → `s_b3794f5a0c1a7b8f` | #68 `s_147ce05bb432a14e` |
| Reading #82 | `s_26d56f4fe14f6b9b` → `s_9e7afb1da51e208a` | #99 `s_86674f8dc9b38d19` |

Kết quả rà các ứng viên mới sau thay thế, gồm full stem/options/answer/explanation,
được ghi tại `practice/runtime-evidence/2026-12-06-postmigration-candidate-review.md`.

Người dùng duyệt thay một câu mỗi cặp, ghi old→new và không seed. Đã sửa file nguồn,
giữ câu đối chiếu còn lại, type và difficulty; không ghi DB hoặc lịch sử attempts.
Các stem mới được viết rõ khoảng trắng/câu chữ; bảng dưới là ID thực tính từ nội dung
cuối, thay cho ID dự kiến trong bản đề xuất trước. Không coi đây là migration DB đã chạy.

| Domain | ID cũ | ID mới | Câu giữ nguyên | Lý do |
|---|---|---|---|---|
| reading | `s_6cc84391f1dce750` | `s_1bbabd25217010db` | `s_39ae0b0a6a8b7ff6` | Thay câu waggle duration→distance trùng ý bằng đọc và nhận diện bằng chứng còn thiếu. |

## s_6cc84391f1dce750 → s_1bbabd25217010db

Cũ: Honey bees communicate the location of food through a movement known as the waggle dance. The angle of the dance relative to the vertical indicates the direction of the food in relation to the sun, while the length of the waggle shows how far away it is.

According to the passage, what does the length of the waggle show?

Mới: The study group replaced printed notices with emails to reduce printing. The writer reports this change but gives no figures for paper use.

What evidence would be needed to support the claim that paper use fell by half?

Giữ type single, difficulty 1.

Manifest máy đọc: practice/runtime-evidence/approved-question-migrations.json.
Script kiểm chỉ cho phép mất các old ID đúng trong manifest; mọi ID thẻ/lesson/
library/learn khác phải giữ. ID câu giữ lại và ID thay thế mới đều được kiểm tồn tại.
Khi seed sau này cần xử lý bản ghi cũ/lịch sử theo quyết định riêng; đợt này chưa seed.
Exact-match 0 không chứng minh mọi nội dung tương tự đều đã được loại bỏ.

## Đề nghị bổ sung 2026-12-04 — đã duyệt và áp dụng ngày 2026-12-05

Người dùng đã cho phép thay đúng đề bảng bên dưới, ghi old→new và không seed/deploy. Đã áp dụng vào nguồn; ID thực là `s_b83d033683a3e736`. Giữ essay/difficulty 2, thay rubric Task Achievement và lời giải phù hợp dữ liệu mới. Ba tiêu chí ngôn ngữ/tổ chức cùng thang nội bộ giữ nguyên. Manifest bổ sung đúng một mapping mới, chưa chạy migration database. [Bằng chứng áp dụng](practice/runtime-evidence/2026-12-05-approved-writing-table/applied.json). Các đoạn “chưa áp dụng” bên dưới mô tả đề xuất trước lần duyệt này.

Câu Writing cũ về Internet vẫn có ID `s_f842602ff68d6580`. Đề không có hình hoặc
chuỗi dữ liệu đầy đủ; nói C vượt B năm 2005 dù C đã cao hơn B ở đầu kỳ, nhưng không
cung cấp các điểm giữa kỳ để giải thích lần vượt lại. Không thể chấm một bài phân
tích đường đi/giao cắt chỉ bằng các số đầu và cuối. Đây là lỗi dữ kiện và tính tự
đủ của đề, không chỉ chỉnh câu chữ. Rubric hiện đã cảnh báo và loại câu khỏi nghiệm
thu; stem vẫn nguyên vẹn.

Đề xuất thay bằng bài bảng số liệu tự viết sau, giữ `essay`, `difficulty: 2`:

> IELTS Writing Task 1 (20 minutes, at least 150 words). The table gives the percentage of household waste recycled in three towns in 2010, 2015 and 2020. The complete data are: Town A: 20%, 35%, 50%; Town B: 60%, 40%, 20%; Town C: 30%, 30%, 30%, respectively. Summarise the information by selecting and reporting the main features, and make comparisons where relevant.

| ID cũ | ID mới dự kiến | Nội dung khác biệt |
|---|---|---|
| `s_f842602ff68d6580` | `s_b83d033683a3e736` | Bảng đủ 9 ô; đối chiếu xu hướng tăng, giảm, đi ngang và đảo thứ hạng. Không lặp bài B4 line có cả ba chuỗi đều tăng. |

Đáp án/rubric dự kiến: A tăng 30 điểm phần trăm, B giảm 40 điểm, C không đổi;
đầu kỳ B cao nhất/A thấp nhất, cuối kỳ A cao nhất/B thấp nhất. Không suy năm giao
cắt chính xác, không nhầm điểm phần trăm với phần trăm tương đối. Rubric vẫn bốn
tiêu chí nội bộ 0–2, không quy đổi thành band IELTS. Khi được duyệt sẽ cập nhật
manifest old→new, kiểm ID toàn track và kiểm render/chấm essay qua worker stub;
không seed hoặc deploy trong đợt review này.


## Ba cặp trùng đã xác nhận trong primary scan — đề xuất chờ duyệt

Các quyết định cũ đã duyệt chỉ áp dụng cho cặp Reading waggle và những cặp được nêu lúc đó; ba cặp dưới đây được xác nhận sau, nên chưa đổi nguồn. Đề xuất giữ câu ở cột “giữ”, thay câu còn lại; giữ nguyên type `single`, difficulty và domain. Chưa áp dụng, chưa seed.

| Domain | Giữ | Thay | ID mới đề xuất | Trùng ý |
|---|---|---|---|---|
| grammar | `s_79102c09149eae49` (#10) | `s_f448af926527c421` (#27) | `s_9d0ca2734cf5da05` | Cùng kiểm cấu trúc `would rather + subject + past simple` qua câu phủ định khác ngữ cảnh. |
| grammar | `s_5e30311399d0f680` (#84) | `s_ebbaa442f9f81002` (#90) | `s_88fd6f4f17b03640` | Cùng kiểm việc đổi thì giữa hai câu theo hai mốc thời gian; giữ câu Bậc 4 khó hơn, thay câu Bậc 5 bằng past perfect passive. |
| vocabulary | `s_dec00cc898985edd` (#3) | `s_a1e23a1e8fba9f97` (#26) | `s_32785e34eb4a1f58` | Cùng kiểm collocation put a strain/pressure on public services. |

### Đề thay chi tiết

1. Grammar #27 → `Bậc 2 · After the date caused confusion, Maya avoided ___ date-only wording in future invitations.` Options: `to use`; `using`; `use`; `to using`. Đáp án index 1. Giải thích: `avoid` đi với V-ing; không đổi `difficulty: 2`.
2. Grammar #90 → `Bậc 5 · By the time Maya noticed the error, the invitation ___ already been sent.` Options: `has`; `had`; `was`; `is`. Đáp án index 1. Giải thích: past perfect passive `had been sent` diễn tả việc đã hoàn tất trước mốc quá khứ khác; không đổi `difficulty: 2`.
3. Vocabulary #26 → `Bậc 3 · Local clinics are struggling to ___ demand during the morning rush.` Options: `meet`; `attend`; `reach`; `complete`. Đáp án index 0. Giải thích: `meet demand` là đáp ứng nhu cầu; không đổi `difficulty: 2`.

`old→new` ở trên là mapping dự kiến theo hàm hash hiện tại, đã kiểm không va chạm với ID câu đang có. Chờ người dùng duyệt ba replacement này; đến lúc đó giữ nguyên nội dung nguồn.


## Newly confirmed duplicate - Vocabulary #9/#20 (2026-12-06)

- Keep #20: `Experts ___ the sharp decline in sales to the economic downturn.` It tests active `attribute X to Y`.
- Replace #9: `The rise in childhood obesity can be largely ___ to poor diet and lack of exercise.` It tests the same collocation in passive voice.
- Proposed replacement: `After comparing three suppliers, the committee made a ___ decision.` Correct answer: `considered`; distractors should test word form without ambiguity.
- Proposed ID: `s_6ab3315cb2e18c77` -> `s_dad901585ba24c38`. Pending approval; no source edit or seed.

## Approved and applied duplicate replacement - Grammar #5/#60 (2026-12-06)

- Keep #5, which tests `whose + noun` in a non-defining relative clause.
- Replace #60 with `The participants left ___ coats in the hall.` to test possessive determiner `their`, not another `whose + noun` item.
- ID migration: `s_a3d6d3656ad72e95` -> `s_f5b4013947dc58ad`. User approval received for the corrected IDs. Source only; no seed/deploy. Evidence: `practice/runtime-evidence/2026-12-06-approved-grammar-possessive.json`.


## Approved and applied duplicate replacement - Grammar #17/#62 (2026-12-06)

- Keep #17: it tests `which` in a non-defining relative clause.
- Replace #62 with `The workshop starts at 9 a.m., and participants must arrive ___.` Answer: `punctually`; options distinguish adverb, adjective, noun, and verb forms.
- ID migration: `s_94fa51f8afcbf2d6` -> `s_a00b28ba17b76746`. User approved; source only, no seed/deploy. Evidence: `practice/runtime-evidence/2026-12-06-approved-grammar-adverb.json`.


## Approved and applied duplicate replacement - Reading #33/#37 (2026-12-06)

- Keep #37, which asks where members can get printed copies. #33 asked the same location fact by rejecting “only online.”
- Replace #33 with `How many registration emails had Mai received?` Correct answer: eighteen; the other choices are the separate vocabulary, grammar, and no-preference counts.
- ID migration: `s_e0bc80180995bb26` -> `s_db6030bc0e8f0737`. User approved; source only, no seed/deploy. Evidence: `practice/runtime-evidence/2026-12-06-approved-reading-location-dedupe.json`.


## New confirmed duplicate — Vocabulary #49/#68 (2026-12-06; approval pending)

Both items test the same paraphrase-strength judgment: a source says `useful`, and the learner rejects a stronger, non-equivalent replacement (`indispensable` in #49; `inevitable` in #68). Keep #68 at the later stage and replace #49, preserving type `single` and difficulty 3.

- Old ID: `s_1d47ee41f8931284`
- Proposed new ID: `s_b3794f5a0c1a7b8f`
- Proposed stem: `The editor requested a ___ summary: one that reports the main findings in 100 words without repeating examples.`
- Options: `concise` / `speculative` / `inconsistent` / `temporary`; answer index 0.
- Explanation: The 100-word limit and instruction not to repeat examples describe a short, focused summary.

The replacement is a proposal only. No question YAML, ID, manifest, or DB was changed. User approval is required before applying this newly discovered ID migration. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-31-35.json`.

### 2026-12-06 — approval pending: mixed-conditional overlap

Full-field review of current Grammar ranks 96–105 found that Q13 and Q77 assess the same learning target: a past counterfactual condition with a present result. Recommend keep Q13, which accepts two valid forms, and replace Q77 with an embedded-question word-order item. Proposed ID mapping: `s_d5190f306da16f16` → `s_820179fe77ce67cc`. The stem and ID remain unchanged pending approval. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-96-105.json`.

## New confirmed duplicate — Grammar #85/#95 (2026-12-06; approval pending)

Both items ask learners to select a sentence whose introductory participle has the correct logical subject. Keep #85 at B4, correct its missing spaces, and replace #95 at B5 with a distinct item on the scope of only. No source edit or seed until approved.

- Copyedit #85 ID: `s_4870da09402a3482` → `s_fcc1004391df770e`; corrected stem: `Bậc 4 · Chọn câu tránh dangling participle khi người trộn là tutor, vật được trộn là paper.`
- Replace #95 ID: `s_343035666762423a` → `s_104b85e194e14f2e`. Proposed stem: `Bậc 5 · Cần nói rằng không ai ngoài Priya đã xem bản cuối. Chọn câu giữ đúng trọng tâm.`
- Options: `Only Priya reviewed the final draft.` / `Priya only reviewed the final draft.` / `Priya reviewed only the final draft.` / `Priya reviewed the only final draft.` Correct answer: index 0. Explanation: placing only before Priya restricts who reviewed the draft; the other choices shift its scope to the action, object, or noun phrase.
- Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-126-135.json`.

## New confirmed duplicate — Grammar #12/#20 (2026-12-06; approval pending)

Both items test `be used to + V-ing`; #12 also checks a noun complement. Keep #12 and replace #20 with a contextual test of `used to + base verb` for a discontinued past habit.

- Old ID: `s_dfba9b89cb78def9`
- Proposed new ID: `s_23ee0975ae0973ec`
- Proposed stem: `Bậc 3 · Khi còn làm ca sớm, anh ấy ___ dậy trước bình minh; giờ thì không.`
- Options: `used to get` / `is used to getting` / `used getting` / `use to get`; answer index 0. Explanation contrasts past habit (`used to + base verb`) with being accustomed (`be used to + V-ing/noun`).
- No source change or seed until approved. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-136-145.json`.

## New confirmed duplicate — Reading #82/#99 (2026-12-06; approval pending)

Both items reuse the same Writing attempt record and test whether an incomplete 40-minute Task 2 attempt can be called/computed as a full two-task 60-minute attempt. Keep #99 for the fuller cross-attempt comparison; replace #82 with a practical time-allocation decision.

- Old ID: `s_26d56f4fe14f6b9b`
- Proposed new ID: `s_9e7afb1da51e208a`
- Proposed stem: `Bậc 5 · Người học thường không kịp làm Task 1 vì dành quá lâu cho Task 2. Kế hoạch nào trực tiếp xử lý vấn đề và vẫn hoàn thành đủ hai task?`
- Options: `Extend Task 2 and leave Task 1 blank.` / `Set a stop time for Task 2 and reserve the remaining time for Task 1.` / `Record the attempt as complete if Task 2 reaches 250 words.` / `Compare the Task 2 draft with a full-test score without noting duration.` Answer index 1.
- No source edit or seed until approved. Evidence: `practice/runtime-evidence/2026-12-06-stem-scan-full-field-followup-146-155.json`.

## Current task-similarity reconciliation (2026-12-06)

The current source rerun of `practice/task_similarity_scan.py` returns 133 within-domain candidate pairs at threshold 0.20: Grammar 36, Reading 66, Vocabulary 8, Writing 23. The prior evidence covered 132 pairs; the one added current-source candidate is Reading #42/#44. Their complete questions reuse one vocabulary-log passage but test distinct targets: storage location versus the reference of ?entries?. Existing full-field review confirms Grammar #30/#31 are complementary subject-agreement forms (`I work` versus `Lan works`), so both remain unchanged.

### Mixed-conditional group: Grammar #13/#19/#77

All three ask for a past counterfactual condition with a present result. Keep #13 as the single mixed-conditional item. The earlier #77 proposal to test embedded-question word order is superseded: that topic already appears in #74 and #98. The replacement proposals exercise two distinct structures already taught in the B3 conditionals/inversion material:

| Position | Old ID | Proposed ID | Proposed target |
|---|---|---|---|
| #19 | `s_a9e74c5403e9f395` | `s_7c96fe39eeb2737c` | Third conditional, past condition ? past result |
| #77 | `s_d2d66d7c60030ce4` | `s_65d7cf487c572892` | Inverted third conditional without `if` |

**#19 replacement draft** (single, difficulty 2): ?B?c 3 ? H?m qua Mia qu?n ch?a kh?a n?n kh?ng v?o ???c v?n ph?ng. Ch?n c?u n?u kh? n?ng tr?i th?c ? qu? kh? v? k?t qu? c?ng thu?c qu? kh?.? Options: `If Mia had remembered her key yesterday, she could have entered the office.` / `If Mia remembered her key yesterday, she would enter the office.` / `If Mia would have remembered her key yesterday, she could have entered the office.` / `If Mia had remembered her key yesterday, she could enter the office now.` Answer 0. The explanation distinguishes past?past counterfactual from a present result, a modal in the if-clause, and mixed time.

**#77 replacement draft** (single, difficulty 3): ?B?c 3 ? Vi?t l?i ?If I had saved the draft, I could have compared the versions? b?ng c?u tr?c ??o ng? trang tr?ng.? Options: `Had I saved the draft, I could have compared the versions.` / `Had I save the draft, I could have compared the versions.` / `Would I had saved the draft, I could have compared the versions.` / `If had I saved the draft, I could have compared the versions.` Answer 0. The explanation identifies `Had + subject + V3` as the formal inversion of a type-3 conditional.

The proposed destination IDs were calculated from the draft stems and checked against current Grammar question IDs. Both remain proposals; no question source or ID was modified. Evidence: `practice/runtime-evidence/2026-12-06-task-similarity-scan.json`. Whole-bank coverage beyond the ranked candidate sets is still incomplete.
