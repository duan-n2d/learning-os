# Trùng ý DP-600: các cụm đã đối chiếu

Đây là review candidate clusters, không phải kết luận toàn bộ track đã hết trùng. Chưa sửa source/ID hoặc archive.

## 11 cặp thẻ: giữ một ID nguồn, đề archive một ID

Giữ chỉ là chọn canonical source ID; các lỗi kiến thức trong keeper vẫn cần sửa trước nghiệm thu.

| Cụm | Giữ deck/#/ID | Đề archive deck/#/ID | Lý do |
|---|---|---|---|
| query-insights | dp600-warehouse-tsql #22 `s_5262bb2060237467` | dp600-performance-monitoring #16 `s_9669ba781ea597e9` | Cùng nhận diện ba Query Insights views và mục đích query history; đổi front không tạo nhiệm vụ mới. |
| impact-analysis | dp600-security-governance #20 `s_82c56c8cd3ca6bb3` | dp600-lifecycle-devops #23 `s_5234a9266a5b82c0` | Cùng xác định downstream impact trước đổi schema và liên hệ owner, không có case khác. |
| date-table | dp600-dax #16 `s_44c3905939aed097` | dp600-semantic-model-design #27 `s_6346d72772c404dd` | Cùng checklist date liên tục/unique/marked cho time intelligence. Keeper vẫn cần classic/calendar clarification; không nhận back hiện tại đã đúng mọi overload. |
| files-tables | dp600-lakehouse-delta #24 `s_f10a0e911991cc07` | dp600-onelake-workspaces #25 `s_895688131572405d` | Cùng phân biệt Files landing và Tables/Delta dùng để query. Đảo thứ tự hai từ không tạo kỹ năng mới. |
| sql-rls | dp600-security-governance #12 `s_2fbedc55d98a6723` | dp600-warehouse-tsql #15 `s_331c24a63f2542ed` | Cùng SECURITY POLICY/TVF cho Warehouse. Back Warehouse còn lỗi FILTER/BLOCK/Region-UPN; không giữ lỗi đó như kiến thức riêng. |
| model-column-ols | dp600-security-governance #10 `s_d2f77278675b5c7d` | dp600-security-governance #11 `s_1989baf146115333` | OLS trên cột đã thuộc thẻ OLS. Phần đối chiếu SQL có thể link thẻ Warehouse CLS, không cần một thẻ chỉ trả OLS nữa. |
| user-aggregation | dp600-semantic-model-design #25 `s_477ba22935c5b33f` | dp600-performance-monitoring #25 `s_fb05e4d05912f2db` | Cùng high-level query dùng Import aggregate, detail xuống DirectQuery; thẻ performance không có test hit/miss mới. |
| vorder | dp600-lakehouse-delta #11 `s_460b10db85d38290` | dp600-performance-monitoring #8 `s_2c30c0c264ef9048` | Cùng layout/encoding cho đọc cột; thêm claim RAM chưa kiểm không là kiến thức mới. Keeper cần điều kiện workload thay cam kết luôn nhanh. |
| vacuum-retention | dp600-lakehouse-delta #9 `s_f3f72466b10acb43` | dp600-performance-monitoring #9 `s_d30c4b2d98a6ac4b` | Mốc168 giờ và history loss đã cùng nằm trong thẻ Delta. Keeper cần sửa câu không snapshot nào tham chiếu trước nghiệm thu. |
| kql-availability | dp600-rti-kql #5 `s_d01e39fd60c74b75` | dp600-onelake-workspaces #26 `s_54a638347b864b27` | Cùng một ý KQL storage cần opt-in OneLake availability để có Delta representation; hỏi ngược tên item không thêm thao tác kiểm chứng. |
| realtime-hub | dp600-onelake-workspaces #18 `s_7b7d9b766b71d16f` | dp600-rti-kql #25 `s_d88330d85e73a3c4` | Cùng hub khám phá eventstreams/Azure/Fabric events. Cần cập nhật scope quyền và tránh lặp danh sách trong deck khác. |

Nếu duyệt đủ11 archive: 291→280 thẻ; lifecycle còn24, OneLake24, performance22. Nếu dùng mục tiêu25–60/deck cần thêm năm thẻ về khoảng thiếu thật sau blueprint, không bù bằng thẻ lặp/filler. Không tự chuyển deck vì deck ID tham gia tính card ID.

## 10 cụm câu hỏi và hướng tách kỹ năng

| Cụm | Giữ | Thay | Hướng xử lý pending |
|---|---|---|---|
| impact | maintain-1 Q9 | maintain-2 Q3 | Đã có proposal security/lifecycle: broad ReadAll không bị role hẹp phủ định; giữ proposal đó. |
| not-enforced | prepare-2 Q4 | prepare-2 Q24 | Đã có proposal foundation/ingestion: tính fan-out join19→31, không điền FOREIGN KEY nữa. |
| compaction | prepare-2 Q15 | prepare-2 Q23 | Proposal dedup: kiểm dữ liệu total78 bảo toàn sau compaction thay điền OPTIMIZE. |
| inactive-relationship | semantic-1 Q6 | semantic-1 Q30 | Đã có proposal modeling/context: shipping theo order grain bằng7, không điền USERELATIONSHIP nữa. |
| selectedmeasure | semantic-1 Q17 | semantic-1 Q31 | Proposal dedup: BLANK strict comparison, không điền keyword đã có sẵn trong Q17. |
| certified | maintain-1 Q6 | maintain-2 Q18 | Proposal dedup: tính tập dữ liệu có quyền qua user-region mapping, không đảo Certified/certifier. |
| bpa-labs | maintain-1 Q16 | maintain-2 Q9 | Proposal dedup: inventory metadata relationships bằng Python, loại yêu cầu BPA khỏi stem. |
| rls-fixed-identity | semantic-1 Q28 | maintain-1 Q19 | Supersede proposal cũ M1Q19 bằng model-RLS role union; giữ Q28 về fixed identity/no raw access. |
| onelake-variants | semantic-1 Q4 | semantic-2 Q7 | Supersede explanation-only S2Q7 bằng cross-table publication, không hỏi lại nhiều nguồn/no fallback. |
| date-prerequisites | semantic-1 Q9 | semantic-1 Q14 | Supersede classic-date clarification Q14 bằng scalar VAR context; Q9 giữ mục tiêu chẩn đoán date table. |

## Cặp liên quan nhưng có thể giữ khi thực hiện đúng scope

Không đánh đồng cùng concept với cùng nhiệm vụ. Các điều kiện dưới đây vẫn cần được thực hiện trong bản sửa, không nhận source hiện tại tự đạt.

| Loại | Các mục | Phân biệt cần giữ |
|---|---|---|
| question | prepare-2 #5, prepare-3 #20 | Hai unsupported features khác nhau: trigger khác materialized aggregate view. Cần giữ distractors/supported surface theo ngày; không chỉ đổi tên bảng. |
| question | semantic-1 #15, semantic-1 #16, semantic-2 #2 | Ba quyết định khác: áp logic cho nhiều measure, chọn field trên visual, giữ numeric type khi đổi format. |
| question | maintain-1 #4, maintain-1 #5 | Chọn security mechanism OLS khác chọn authoring tool/endpoint permissions. Q5 còn claim UI cần kiểm, không gọi cặp này duplicate-free vô điều kiện. |
| card | dp600-lakehouse-delta #11, dp600-lakehouse-delta #12 | Layout/trade-off khác interoperability với external Parquet reader. Khi sửa keeper11 cần tránh chép nguyên đáp án card12 như một câu độc lập. |
| card | dp600-lifecycle-devops #16, dp600-performance-monitoring #10, dp600-performance-monitoring #15 | Tool capability khác đọc FE/SE plan và đọc column-size report. Cần case/ví dụ riêng để không chỉ lặp danh sách feature DAX Studio. |
| card | dp600-security-governance #10, dp600-security-governance #23, dp600-warehouse-tsql #14 | Model OLS khác so sánh mask/deny và định nghĩa SQL mask. Chỉ giữ nếu phần sửa/ví dụ thực thi thể hiện rõ ba nhiệm vụ, không ba back gần đồng nghĩa. |

## Proposal hiện hành và bằng chứng

[Bảy đề cụ thể](dedup-question-proposals.md) thêm bốn source questions và thay ba phiên bản cũ. Registry `practice/runtime-evidence/effective-question-proposals.json` có **91 câu nguồn duy nhất/21 stem cần duyệt**, không đếm chồng ba phiên bản superseded. Các receipt cũ vẫn giữ nguyên.

Native Delta receipt đã chạy trước đó xác nhận compaction12→1 giữ total78 và separate-table writes150/100→150/150; không rerun khi code/data không đổi. SQL WHERE EXISTS reference mới cho mapping EU/APAC total150; JOIN mapping trùng cho250. Đây không là native Fabric RLS hoặc model framing.

DAX scalar VAR/strict BLANK và model RLS additive dựa [VAR](https://learn.microsoft.com/en-us/dax/var-dax), [variable context](https://learn.microsoft.com/en-us/dax/best-practices/dax-variables), [operators](https://learn.microsoft.com/en-us/dax/dax-operator-reference), [RLS FAQ](https://learn.microsoft.com/en-us/fabric/security/service-admin-row-level-security). Chưa chạy engine DAX/model Fabric.

## Archive và code cần quyết riêng

Không xóa SQL cards/history hoặc tự đồng nhất progress của hai thẻ. Static review xác nhận GET deck và DeckScreen vẫn trả/render card suspended, còn DELETE cascade card_state/review_log; bỏ khỏi YAML cũng không là retirement đã kiểm. [Review code và đề xuất riêng](archive-code-review.md) ghi phạm vi cần kiểm trước seed nếu duyệt11 archive. Lô này không sửa app/schema/migration.

Chưa được duyệt Bước0 để lập blueprint. Rà các cụm khác và nghiệm thu no-duplicate trên bản cuối vẫn còn việc; full_track_review_complete=false.
