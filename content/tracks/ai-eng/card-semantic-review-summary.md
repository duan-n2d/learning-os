# Tổng hợp đối chiếu ứng viên trùng ý thẻ AI

Đã đọc 783 cặp riêng biệt: đủ 782 ứng viên của bộ sàng lọc từ vựng và một cặp bổ sung ngoài bộ lọc. Cả 324 thẻ có mặt trong các cặp đã rà; 771 cặp khác mục tiêu, 9 cặp đề xuất gộp và 3 quan hệ cần tách phạm vi trong cùng nhóm filter/ACL. Mỗi cặp có lý do và tình huống phân biệt tại [sáu lô, bắt đầu từ lô 01](card-semantic-review-01.md), nối đến [lô 06](card-semantic-review-06.md). [Ledger cuối](practice/runtime-evidence/card-semantic-review/ledger-06.json) nối hash về các ledger trước.

Đây là hoàn tất việc đọc danh sách ứng viên, chưa chứng minh toàn bộ 52.326 cặp có thể tạo từ 324 thẻ đều đã được review ngữ nghĩa. TF-IDF chỉ chọn ứng viên, chưa biết recall phát hiện trùng; 51.544 cặp ngoài danh sách không được coi là đã có kết luận chỉ vì điểm thấp. Cặp kiểm thêm nằm trong nhóm này. Tất cả đề xuất dưới đây chưa áp dụng, chưa được duyệt và không đổi nội dung, ID, SRS hay production.

## Chín cặp đề xuất dùng một thẻ học

Giữ ID/câu hỏi phía được chọn; đề xuất ngừng dùng bản dư để học mới, giữ nguyên hàng ID/lịch sử đến khi có chính sách migration được duyệt. Không tự xóa cascade hoặc trộn trạng thái FSRS. Hai cặp có thẻ canonical cũ cũng liên quan map migration gốc: phải hợp nhất quyết định theo ID thực, không cộng số retirement máy móc giữa hai báo cáo.

| Giữ thẻ | ID giữ | Bản dư đề xuất | ID bản dư | Lý do |
|---|---|---|---|---|
| Recall@k (retrieval) | `s_b9a13470ece45141` | Recall@k, LLMOps | `s_53155c2683571cb2` | Cùng oracle evidence, đơn vị recall và ví dụ tìm một trong hai nguồn. |
| Model có trí nhớ giữa các request không? | `s_05bf75b455f50637` | Context window là bộ nhớ làm việc | `s_b394c7eea1644304` | Cùng ranh giới context/state cung cấp cho inference; context budget vẫn là mục tiêu riêng. |
| Faithfulness (groundedness) | `s_857685168ffbbf30` | Evidence coverage | `s_b7f2eadd23188bd6` | Cùng chiều claim được evidence hỗ trợ, không phải factual correctness. |
| Vì sao phải dùng cùng embedding model cho tài liệu và câu hỏi? | `s_69eb1ea6625ec22c` | Embedding compatibility | `s_c1c1b7dd3ecf9b6d` | Cùng kiểm không gian/metric/config tương thích; front cũ còn cần duyệt sửa để không khẳng định mọi hệ phải dùng cùng encoder. |
| Prompt injection boundary | `s_5914ad46dd6835c6` | Trust boundary | `s_66267657082a920d` | Cùng authority dữ liệu so với quyền/chỉ dẫn thực thi. |
| Temperature | `s_c83869a559b1f914` | Temperature 0 có đảm bảo đầu ra giống hệt mỗi lần không? | `s_53aaf9b353f1cb18` | Back hiện hành đã có cùng kết luận không bảo đảm tái lập/đúng. |
| Test split | `s_77fbda1fe1735487` | Held-out set | `s_40a7e0bb57760152` | Cùng mục tiêu giữ ngoài tuning và mất độc lập khi dùng kết quả sửa hệ. |
| Stale data trong RAG | `s_7c6204e904068141` | Ma của tài liệu cũ (stale chunk) | `s_a7c2a53c30ab3ce1` | Cùng chẩn đoán dẫn xuất cũ qua lineage; tombstone/deletion propagation vẫn khác. |
| Abstention | `s_0a860b2903a3f554` | Hành vi no-answer trong RAG | `s_77648a1ff8b4e8b6` | Cùng quyết định không khẳng định khi thiếu evidence; bộ ca no-answer evaluation vẫn giữ riêng. |

## Nhóm cần tách phạm vi

Ba quan hệ chồng lặp chỉ thuộc một nhóm ba thẻ, không phải ba nhóm độc lập:

- `Metadata filter trong RAG` (`s_c0a3fa2b2255fac4`): đề xuất tập trung predicate nghiệp vụ như ngày/chủ đề/loại nguồn; có thể thay theo câu hỏi nhưng luôn phải giao với quyền bắt buộc.
- `Authorization filter` (`s_dddcad6199b38d62`): đề xuất tập trung tạo/enforce predicate quyền từ identity và policy tin cậy; model không tự cấp tenant/role.
- `ACL trong metadata (RAG)` (`s_a96ee599a60407dc`): đề xuất tập trung lifecycle quyền/version, thu hồi và fail-closed qua parent expansion/cache/output. Bài kiểm riêng là cache đang chứa tài liệu vừa bị thu hồi quyền.

Chưa viết lại ba back/example này. Đề xuất phải được xem cùng việc giữ front/ID và tránh lặp phần định nghĩa quyền đã học trước đó.

## Tác động và kiểm chứng

Nếu áp dụng riêng chín retirement semantic, còn 315 thẻ active nhưng `ai-rag-data` chỉ còn 23, `ai-safety-ethics` còn 24. Chưa có phương án deck hợp lệ 25–60 thẻ; không thêm filler để đủ số. [23 migration gốc](legacy-card-review.md) là việc riêng còn chờ duyệt. Danh sách ứng viên đã đọc hết không thay thế kế hoạch cân deck, kiểm SRS/D1 hoặc quyết định migration.

`python content/tracks/ai-eng/practice/check_card_semantic_coverage.py` kiểm chuỗi sáu ledger, đủ ứng viên, không đếm lặp, snapshot nguyên văn và trạng thái proposal; nó xác minh hash của 10 deck hiện hành. Có 25 hash path/library khác snapshot lịch sử do bài giảng đã được review sau đợt sàng lọc; chúng được báo riêng vì không làm thay đổi nguồn thẻ. Các script `record_card_semantic_batch.py 05 --check` và `06 --check` kiểm lại báo cáo tương ứng. Những tình huống phân biệt trong bảng review là phân tích nội dung, không phải các runtime test mới.

Đợt phát hành có phạm vi riêng `aa9da7e` đã đưa 77 bản sửa thẻ hiện có lên production, giữ mọi ID và loại các quan hệ đang chờ quyết định. Release không áp dụng bất kỳ đề xuất semantic/migration nào ở đây và không đồng nghĩa toàn track hoàn tất.
