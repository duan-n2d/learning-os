# EN stem copyedit approvals and migrations

Detailed review found missing spaces and one unclear question prompt. The shared reading passages remain unchanged. The user approved all 26 old→new stem changes on 2026-12-06. They are applied to source YAML and the corresponding fixed assessment-map IDs; no seed or deploy was run. The migration receipt records every old ID, new ID, source row, and unchanged question type/difficulty.

| Domain / item | Current ID → proposed ID | Current stem ending | Proposed stem ending |
|---|---|---|---|
| reading #45 | `s_07eb39d0a9f703c3` → `s_40b2b0ec3b1f6027` | Statement: “Members must use a particular brand of software.” ChọnT/F/NG. | Statement: “Members must use a particular brand of software.” Chọn T/F/NG. |
| reading #53 | `s_f94564d05c50c8aa` → `s_f05a55259b21afa0` | Statement: “No respondent improved their test score.” ChọnT/F/NG. | Statement: “No respondent improved their test score.” Chọn T/F/NG. |
| reading #54 | `s_18a7f641b7e3894b` → `s_9129aa382a54bdf9` | Từcomments thuậnlợi, suy luận nào đãđổi outcome? | Suy luận nào từ các bình luận này vượt quá bằng chứng? |
| reading #59 | `s_6b9372f11f230d19` → `s_5a735fd2c5d365bd` | Statement: “The club has already accepted both formats.” ChọnT/F/NG theo đoạn C. | Statement: “The club has already accepted both formats.” Chọn T/F/NG theo đoạn C. |
| vocabulary #60 | `s_ee0677f7895cd8da` → `s_b1088d1cf2cf6f84` | Bậc 4 · Trong nhận xét bài viết,“an ambiguous reference” là gì? | Bậc 4 · Trong nhận xét bài viết, “an ambiguous reference” là gì? |
| vocabulary #61 | `s_74f928bb671ce772` → `s_cfafa2129f16e3b4` | Bậc 4 · “The two meetings coincide.” Từcoincide diễn đạt điều gì? | Bậc 4 · “The two meetings coincide.” Từ coincide diễn đạt điều gì? |
| vocabulary #62 | `s_9e0c07223be222ef` → `s_aa692c344623fd8a` | Bậc 4 · “Mitigate a difficulty” cónghĩa nào? | Bậc 4 · “Mitigate a difficulty” có nghĩa nào? |
| vocabulary #63 | `s_91b896cd17a5d502` → `s_0bc7abeccbb7c8f3` | Bậc 4 · “Adequate evidence” cóbắt buộc làbằng chứng tốt nhất có thể có không? | Bậc 4 · “Adequate evidence” có bắt buộc là bằng chứng tốt nhất có thể có không? |
| vocabulary #66 | `s_8b50a8d7e8b9c610` → `s_648bec70036770bb` | Bậc 4 · “It is undeniable that every log raises test scores.” Vấn đề của cụm undeniable ởclaim này? | Bậc 4 · “It is undeniable that every log raises test scores.” Vấn đề của cụm undeniable ở claim này? |
| vocabulary #67 | `s_dc1f10c610bc9f70` → `s_0cb10e3dae4d4448` | Bậc 4 · “Proponents of ... claim that” là khung cóplaceholder. Cách dùng nào tránh giả làm nguồn thật? | Bậc 4 · “Proponents of ... claim that” là khung có placeholder. Cách dùng nào tránh giả làm nguồn thật? |
| vocabulary #69 | `s_cc8c160eaf7ec56c` → `s_02c0aca996f0b921` | Bậc 4 · Bảy từ bổsung trong en-academic-3 không cótrong các nguồn AWL đã đối chiếu. Cách gắn nhãn phùhợp? | Bậc 4 · Bảy từ bổ sung trong en-academic-3 không có trong các nguồn AWL đã đối chiếu. Cách gắn nhãn phù hợp? |

The full current and proposed stems, options, keyed answer, explanation, type and difficulty for all 26 changes are consolidated in `question-copyedit-proposals-2026-12-06.json`. Exact old→new migration records are in `practice/runtime-evidence/2026-12-06-approved-copyedit-migrations.json`; before snapshots are in `practice/runtime-evidence/2026-12-06-approved-copyedits-before/`. No seed/deploy.

## Additional proposals from manual review on 2026-12-06

These fifteen malformed stems were found while reading full question pairs. They are included in the approved batch above; the table records their exact old→new IDs. The proposal JSON contains complete stems and rationale.

| Domain / item | Current ID → proposed ID | Change | Answer index |
|---|---|---|---:|
| grammar #73 | `s_04a9cf7112052614` → `s_4ac6c0a2b2a102c9` | Add spaces/commas around the two dates and clarify “Lan thuật lại vào...” | 0 |
| reading #62 | `s_dc50ec1f3a56b369` → `s_8dcef1b226eacb9b` | Replace the fused “Linefixture” shorthand with a readable line-graph dataset. | 3 |
| reading #68 | `s_34789692c7319431` → `s_df80899ec3652e4a` | Replace the fused “Linefixture” shorthand with a direct relative-increase question. | 1 |
| reading #63 | `s_7528ca14beea3ad6` → `s_c87732cba4d8c91a` | Separate “Barfixture” and state the two percentages and missing total. | 2 |
| reading #64 | `s_70e893fc830b08c7` → `s_376f2dcf858a3291` | Separate “Piefixture”; clarify assumed totals for the arithmetic example. | 1 |
| reading #70 | `s_d40797d22db9edca` → `s_40885019b33cfa5f` | Separate “Piefixture” and identify the original share for the relative decrease. | 3 |
| reading #78 | `s_cd64fdf692b60bba` → `s_32c350cfbb36ad0f` | Restore spacing in the overview/score question. | 3 |
| reading #80 | `s_492746ee887dcce2` → `s_2ddcf5809089d9e2` | Restore spacing and state the internal portfolio pass conditions clearly. | 1 |
| reading #61 | `s_6e50c294ae58bc71` → `s_648eb69911f6a49b` | Restore spacing in the measurement question. | 0 |
| reading #66 | `s_416240d0abadbddd` → `s_73f671c09433ee02` | Replace fused process shorthand with five readable stage labels; state that “dry and roll” is one combined node and remove the answer leak from the stem. | 3 |
| reading #71 | `s_daf89a865a4b2942` → `s_15ac0b6231e7cefa` | Restore spacing and ask which requirements the prompt sets; the old “how many parts?” wording did not match the non-numeric answer options. | 2 |
| reading #76 | `s_e4e878cb79af1a0c` → `s_5745055df66dc391` | Restore spacing and clarify the unsupported transfer conclusion. | 1 |
| reading #77 | `s_ae4d03d135dffa98` → `s_243e33b8b5f58072` | Restore spacing in the feedback/measurement question. | 0 |
| reading #55 | `s_a87dfd0041a13fac` → `s_60d48b7355a962d0` | Restore spacing in the question following the unchanged passage. | 2 |
| reading #69 | `s_a52a566b86e2278e` → `s_5bd2da9b5a706013` | Replace fused chart shorthand with explicit series values and the combined-share task. | 0 |

Full stems and exact old→new mappings: [`question-copyedit-proposals-2026-12-06.json`](question-copyedit-proposals-2026-12-06.json). IDs were computed from `track + NUL + domain + NUL + stem`, collision-checked before application, then verified against the updated source bank. Application is source-only.

## Second review of the 26 proposals — 2026-12-06

Rechecked the current source rows, proposed answers, and explanations for all 26 items. The spacing-only changes preserve their target and keyed answer. Three proposals needed stronger wording before they are suitable to approve:

- Reading #54 is a clarity rewrite rather than a spacing-only correction: ask which inference exceeds the passage evidence. The answer remains the unsupported claim that the log raised test scores.
- Reading #66's earlier draft disclosed “5” in the stem. The revised proposal lists the synthetic process labels, says `dry and roll` is one combined final node, and asks how many labels are shown. It preserves answer index 3 without giving the count in advance.
- Reading #71's old “how many parts?” stem did not match its non-numeric options. The revised proposal asks which requirements the prompt sets; answer index 2 still identifies both views and the writer's opinion.

The proposal JSON and old→new table contain the revised IDs for #66 and #71. The approved batch was applied source-only; the post-application ID audit passed. While reviewing explanations, spacing/word-choice defects in Vocabulary #60, #62 and #66 had already been fixed without changing IDs. No seed/deploy was run.
