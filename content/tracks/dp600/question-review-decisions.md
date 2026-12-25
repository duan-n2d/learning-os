# Quyết định câu hỏi DP-600 còn chờ duyệt

**Hiện hành:** 91 câu nguồn duy nhất có proposal pending, trong đó 21 stem cần duyệt. [Lô dedup và supersession](dedup-question-proposals.md), [old→new mới nhất](dedup-id-map.md). Registry `practice/runtime-evidence/effective-question-proposals.json` chọn đúng một bản cho mỗi ID nguồn. Ba bản của semantic-1 Q14, maintain-1 Q19, semantic-2 Q7 ở các lô cũ đã bị thay; các bảng dưới là lịch sử, không áp cả hai phiên bản. Chưa source edit/seed/migration.

## Lô nền tảng/ingestion ngày 2026-12-04

[13 đề sửa đầy đủ](foundation-ingestion-question-proposals.md) chưa áp dụng. 11 câu chỉ thay explanation, giữ stem/ID/options/answer/type/difficulty. Hai câu dưới cần duyệt riêng:

| Câu | Thay đổi | ID cũ | ID đề xuất |
|---|---|---|---|
| prepare-1 Q3 | Làm rõ direct OneLake user identity, tránh mơ hồ với delegated path | `s_d64514ac738b280f` | `s_1472365dc9b4efef` |
| prepare-2 Q24 | Thay bài lặp kiến thức NOT ENFORCED bằng tính tổng sau join dimension trùng khóa; đổi answer thành 31 | `s_0482efced336e3eb` | `s_9d97f172ac9e3f95` |

Receipt `practice/runtime-evidence/foundation-ingestion-question-proposals.json`
lưu đủ old/proposed/changed_fields/approval_received=false/applied=false.
Đối chiếu hiện trạng với mốc kiểm kê bằng `record_foundation_ingestion_review.py`:
291 thẻ và 148 câu giữ nguyên nội dung/ID. Không seed hoặc migration trong lô này.

## Lô modeling/context ngày 2026-12-04

Thêm [14 đề sửa](modeling-context-question-proposals.md), gồm hai explanation
đánh nhầm ngôn ngữ/số lựa chọn, folding/Replace/context và ba stem dưới đây.
[Bảng old→new](modeling-context-id-map.md):

| Câu | Lý do đổi stem | ID cũ | ID đề xuất |
|---|---|---|---|
| semantic-1 Q11 | Tối ưu filter nhưng giữ giao với slicer; option dùng KEEPFILTERS | `s_989c9ef923148b34` | `s_f54941296fbbde7f` |
| semantic-1 Q14 | Giới hạn yêu cầu date table ở classic, không áp mù sang calendar-based | `s_32b8cfb905f9034c` | `s_d760ab965a164c4d` |
| semantic-1 Q30 | Thay câu lặp USERELATIONSHIP bằng tính shipping đúng order grain; answer mới 7 | `s_e2966e6051272634` | `s_4f73b2186685e06d` |

Tổng sau lô modeling/context **27 đề sửa/năm stem**, tất cả `approval_received=false`,
`applied=false`. Nguồn, type/difficulty và số câu vẫn giữ nguyên. Native M đã
chạy; các kết luận DAX dựa tài liệu và reference data, chưa có test DAX engine.
Không seed hoặc migration lô này.

## Lô storage/refresh ngày 2026-12-04

Thêm [18 đề sửa đầy đủ](storage-refresh-question-proposals.md), gồm 14 explanation và bốn stem cần làm rõ điều kiện. Giữ options/answer/type/difficulty của 18 câu. [Bảng old→new](storage-refresh-id-map.md):

| Câu | Lý do đổi stem | ID cũ | ID đề xuất |
|---|---|---|---|
| semantic-1 Q1 | Bỏ mâu thuẫn bảng 2 tỷ dòng/F64; dùng guardrails đã kiểm | `s_317be002625739c4` | `s_fd055734662a4594` |
| semantic-1 Q3 | Giới hạn DirectLakeBehavior ở on SQL | `s_c2073fdc71ae5127` | `s_db8f1c91fdc47cfe` |
| semantic-1 Q28 | Làm rõ yêu cầu không cấp raw-data access, thay vì suy mọi RLS cần fixed identity | `s_16574d2a83fd6b3f` | `s_ae85b728aadac808` |
| semantic-2 Q1 | Đảm bảo Product có compatible DirectQuery source và quan hệ phù hợp trước chọn Dual | `s_42579369578bed0e` | `s_3e2d74766b8b8dfa` |

Tổng sau lô storage/refresh **45 đề sửa/chín stem**, tất cả chưa được duyệt/chưa áp dụng. Receipt `practice/runtime-evidence/storage-refresh-question-proposals.json` lưu đầy đủ old/proposed/changed_fields. `storage-refresh-id-audit.json` tính lại ID và so toàn bộ nội dung 291 thẻ/148 câu với kiểm kê: 0 thay đổi. Không seed/migration/deploy lô này. Các lab Delta/M cục bộ không thay thế test Fabric/DAX.

## Lô security/lifecycle ngày 2026-12-04

Thêm [24 đề sửa cụ thể](security-lifecycle-question-proposals.md): 18 explanation, sáu stem, trong đó maintain-2 Q3 đổi cả options để thay câu gần trùng impact analysis. Giữ type/difficulty và answer index. [Bảng old→new](security-lifecycle-id-map.md):

| Câu | Lý do đổi stem | ID cũ | ID đề xuất |
|---|---|---|---|
| maintain-1 Q17 | Giới hạn Monitoring hub vào item hỗ trợ/tài khoản có quyền, không mọi tenant activity | `s_eb21be6dc9c13b65` | `s_f86ce67a4eab5026` |
| maintain-1 Q19 | Làm rõ mode on OneLake và consumer không raw access | `s_06a606c1295482b1` | `s_f324685abe344ee4` |
| maintain-2 Q3 | Thay câu gần trùng impact analysis bằng chẩn đoán broad ReadAll không bị role hẹp phủ định | `s_1d3d42a0a240b6ca` | `s_b373e3057f9085ff` |
| maintain-2 Q8 | Làm rõ first deployment Import trước yêu cầu nạp data | `s_a6ffe0f2acf883ab` | `s_810a56c9b3a2b211` |
| maintain-2 Q16 | Tách default/mandatory/justification khỏi domain hard minimum | `s_71ba4af3b8bdb480` | `s_f0d6fccf812f4740` |
| maintain-2 Q17 | Đúng item mirrored Azure SQL Database, không lakehouse | `s_d07812ebd9a6e0e3` | `s_8c18b5ab68d83734` |

Tổng sau lô security/lifecycle **69 đề sửa/15 stem**; tất cả `approval_received=false`, `applied=false`. `security-lifecycle-question-proposals.json` giữ đầy đủ old/proposed/changed_fields; `security-lifecycle-id-audit.json` đối chiếu 291 thẻ/148 câu, 0 đổi nội dung/ID. PostgreSQL/Git native reference không thay test Fabric/DAX/XMLA. Không seed/migration/deploy lô này.

## Lô nguồn còn lại ngày 2026-12-04

Thêm [18 đề sửa cụ thể](remaining-question-proposals.md), trong đó ba câu Q5/Q6/Q10 của prepare-4 đổi options để explicit Delta format, tính đúng null rate và chặn future timestamps. Giữ answer/type/difficulty. Một [stem old→new cần duyệt](remaining-id-map.md):

| Câu | Lý do | ID cũ | ID đề xuất |
|---|---|---|---|
| prepare-4 Q9 | Giới hạn hai bảng batch, vì Eventstream hiện cũng hỗ trợ joins | `s_5d6fbe43e4a14a3d` | `s_5bdee4899d706025` |

Tổng sau lô nguồn còn lại **87 đề sửa/16 stem**, tất cả chưa áp dụng/chưa duyệt. `remaining-question-proposals.json` lưu đủ old/proposed/changed_fields. `remaining-content-id-audit.json` đối chiếu toàn bộ nội dung và ID 291 thẻ/148 câu: 0 thay đổi.

Một đề archive thẻ trùng Query Insights ghi riêng tại `practice/runtime-evidence/duplicate-review-proposals.json`: giữ `dp600-warehouse-tsql` #22, ID `s_5262bb2060237467`; đề archive `dp600-performance-monitoring` #16, ID `s_9669ba781ea597e9`. Cũng chưa áp dụng, không coi là đã xử lý hết trùng. Không seed/migration/deploy.

## Lô các cụm trùng ý ngày 2026-12-04

[11 cặp thẻ và 10 cụm câu đã đối chiếu](semantic-duplicate-review.md); [đề xuất code archive giữ lịch sử](archive-code-review.md) ghi riêng, chưa sửa code. Nếu duyệt đủ11 archive thì source active target là280 thẻ; chưa thực hiện.

[Bảy phiên bản proposal mới](dedup-question-proposals.md) thêm bốn câu nguồn và thay ba bản cũ: tổng effective **91/21 stem**, không phải94 câu. Cần đọc [bảng ID hiện hành](dedup-id-map.md) và registry effective thay vì áp mọi bảng old→new cũ cùng lúc. Native SQL reference xác nhận mapping150/naïve join250; DAX/Fabric/model RLS chưa chạy. Mọi proposal `approval_received=false`, `applied=false`. Giữ nguồn/ID291 thẻ và148 câu, không seed/deploy.
