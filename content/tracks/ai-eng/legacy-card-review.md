# Đối chiếu chi tiết 23 trường hợp ID thẻ gốc

> **Cập nhật sau quyết định người dùng ngày 2026-12-06:** đã duyệt phương án B cho cả 23 trường hợp. Source triển khai trong commit `b3eb308`: 14 thẻ graph chuyển deck vẫn giữ ID gốc; 9 bản dư được lưu trữ, map về canonical, giữ riêng lịch sử SRS và không cộng/gộp. Migration SQL đã được kiểm bằng fixture; chưa áp vào D1, chưa seed/deploy. Các cụm “chờ duyệt” trong bảng bên dưới ghi lại trạng thái của bản review trước khi có quyết định.

So sánh ID nguồn với baseline `b4de008341de3651021f26a65cfc8fd8ad2709c4`: giữ active 158/167 ID gốc, giữ 9/9 ID dư ở trạng thái archive, không mất ID gốc nào; 14/14 thẻ chuyển deck giữ ID. 166 ID curriculum mới là phần thêm dự kiến. [Script](practice/compare_legacy_card_ids.py) · [JSON kết quả](practice/runtime-evidence/legacy-card-id-comparison.json).

Bản gốc: `b4de008341de3651021f26a65cfc8fd8ad2709c4`; bản đối chiếu hiện hành theo manifest first pass 324 thẻ.
Hồ sơ review sau khi quyết định B đã được duyệt. Bản đồ ID, stable identities, nội dung deck và migration SQL đã có trong source. Migration chưa chạy trên D1; chưa seed/deploy.

## Kết luận về nguyên nhân ID

- ID seed là hash của `deck_id + NUL + front.trim()`. Sửa back/example/reading/tags không đổi ID.
- 14 hàng chuyển sang deck graph tùy chọn; 9 hàng bỏ bản dư về 8 canonical đã có trong Git gốc.
- Cả 23 reading đều không đổi (đều vắng ở bản nguồn). Tags chỉ khác ở 9 hàng canonical hóa;
  14 thẻ graph giữ tags. Back/example được sửa qua review, không phải nguyên nhân identity đổi.
- Script xác nhận 23 bản nguồn trong HEAD còn đúng nguyên văn bản gốc; không suy điều này là đã đọc D1 production.

## Quyết định đã duyệt: phương án B

Phương án A ban đầu là hoàn nguyên nội dung cũ và lưu bản sửa riêng. Ngày 2026-12-06, người dùng đã duyệt B cho cả 23 trường hợp.

B được áp dụng theo hai nhóm:
- 14 thẻ graph chuyển sang deck tùy chọn và giữ nguyên ID gốc qua stable identity map.
- 9 bản dư giữ ID và bản ghi lịch sử riêng, được tạm ẩn khỏi ôn tập và map về canonical trong `content/identities/cards.json`.

Migration `0018_ai_card_identity.sql` chuyển deck và ẩn bản dư khi canonical seed tồn tại. Không xóa card, không gộp state/log FSRS; fixture đã kiểm tra ID, lịch sử, user-owned collision, canonical thiếu và tính idempotent.

Migration chưa áp dụng lên D1 production; chưa seed/deploy.
## Bảng từng thẻ

| # | Front | Loại ID | Trường đổi | Nhận định bản cũ | Đề xuất và lý do |
|---|---|---|---|---|---|
| 1 | Prompt injection | bản dư → canonical | back, example, tags; reading không đổi | đúng, bổ sung điều kiện/ví dụ. Định nghĩa cũ đúng về chỉ dẫn trực tiếp/gián tiếp. Bản review làm rõ authority và kiểm hành động; đổi tags vì dùng thẻ chuẩn đã có, không phải vì định nghĩa cũ sai. | **B, đã duyệt và áp dụng source**. Thẻ chuẩn LLMOps đã tồn tại. Giữ một thẻ học và liên kết ID bản dư vào canonical; A tạo lại hai thẻ cùng khái niệm, trái yêu cầu không trùng. |
| 2 | Indirect prompt injection | bản dư → canonical | back, example, tags; reading không đổi | đúng, bổ sung điều kiện/ví dụ. Bản cũ đúng về đường đi qua web/email/file/tool. Bổ sung memory, quyền đọc khác quyền làm theo; tags/example đến từ canonical được review. | **B, đã duyệt và áp dụng source**. Đây là một trong ba bản cùng front ở ba deck gốc. Gộp về cùng canonical, giữ lịch sử từng ID; không tạo thêm thẻ chỉ để lưu bản sửa. |
| 3 | Human-in-the-loop | bản dư → canonical | back, example, tags; reading không đổi | đúng nhưng phạm vi hẹp. Duyệt trước hành động tốn kém/khó hoàn tác là ví dụ hợp lệ. Bản mới mở rộng điểm tham gia của người và ràng buộc actor/action/recipient/version; không có căn cứ gọi toàn bộ bản cũ sai. | **B, đã duyệt và áp dụng source**. Canonical LLMOps đã có cùng mục tiêu. Thêm điều kiện duyệt vào một thẻ chuẩn, bảo toàn bản cũ trong audit/SRS alias thay vì hai thẻ học lặp. |
| 4 | Property graph | chuyển deck | back, example; reading không đổi | cần sửa sự thật kỹ thuật. Trong Neo4j node có thể có 0 hoặc nhiều label; câu mỗi node có label thiếu ngoại lệ quan trọng. Test thật tạo được node không label và node hai label. | **B, đã duyệt và áp dụng source**. Chuyển graph sang deck tùy chọn nhưng giữ ID gốc bằng cơ chế identity được duyệt. Sửa kiến thức trên thẻ chuẩn; A không giải quyết deck/ID và có thể đưa lại định nghĩa thiếu chính xác. |
| 5 | Node, relationship, property | chuyển deck | back, example; reading không đổi | đúng trong phạm vi Neo4j, bổ sung ví dụ. Hướng/type/property đúng với mô hình đang học. Bản cũ là pattern minh họa, không query hoàn chỉnh; đổi sang MATCH/RETURN chạy được, thêm khóa định danh và source. | **B, đã duyệt và áp dụng source**. Cùng đơn vị học, không cần thẻ mới/SRS mới chỉ vì đổi ví dụ. Giữ ID gốc khi đổi deck để phần graph vẫn tùy chọn. |
| 6 | RDF triple | chuyển deck | back, example; reading không đổi | cần sửa sự thật kỹ thuật. RDF 1.1 không chỉ có URI/IRI: subject có thể blank node, object có thể literal hoặc blank node. RDFS/OWL không tự được suy luận chỉ vì đã lưu RDF. | **B, đã duyệt và áp dụng source**. Giữ một thẻ RDF tùy chọn có định nghĩa đúng, bảo toàn identity gốc qua chuyển deck. Không nhân đôi thẻ đúng/sai để ghi nhận sửa. |
| 7 | Property graph vs RDF | chuyển deck | back, example; reading không đổi | thiếu điều kiện, có diễn đạt đánh giá chung. Property gắn node/cạnh và RDF triple là ý đúng. Thân thiện/mạnh cho suy luận không là bảo đảm; RDF không bắt buộc phải có ontology và engine cần khả năng suy luận riêng. | **B, đã duyệt và áp dụng source**. Thẻ so sánh vẫn cùng mục tiêu; cập nhật điều kiện trên identity gốc trong deck tùy chọn. A kèm thẻ sửa mới sẽ lặp mục tiêu so sánh. |
| 8 | Cypher MATCH | chuyển deck | back, example; reading không đổi | đúng, bổ sung điều kiện/ví dụ. Cú pháp pattern cũ đúng. Bổ sung nhiều hàng/path cho cùng node, DISTINCT và quyền; ví dụ p.id thay p.name để không ngầm dùng tên làm khóa. | **B, đã duyệt và áp dụng source**. Không có thay đổi mục tiêu cần reset SRS. Giữ ID cũ khi chuyển sang deck tùy chọn, không thêm một thẻ MATCH cùng nghĩa. |
| 9 | Graph traversal | chuyển deck | back, example; reading không đổi | đúng, bổ sung điều kiện/ví dụ. Đi theo relationship và pattern 1–3 hop đúng. Thêm hướng, cycle, path/node và cảnh báo depth bound chưa là cost cap; không kết luận ví dụ cũ sai cú pháp. | **B, đã duyệt và áp dụng source**. Giữ identity gốc cho thao tác traversal trong deck tùy chọn. Bản mở rộng chưa phải khái niệm mới để tạo thẻ học lặp. |
| 10 | Khi nào graph thắng bảng | chuyển deck | back, example; reading không đổi | khẳng định cần điều kiện/đo kiểm. Các bài toán quan hệ là ứng viên thử graph, không chứng minh graph thắng SQL. Front và back cũ dễ hứa hiệu năng/lợi ích; SQL recursive CTE đã cho cùng semantics trên fixture, chưa có benchmark tốc độ. | **B, đã duyệt và áp dụng source**. Giữ ID gốc khi chuyển deck và sửa back có điều kiện; đề xuất front trung tính đã có nhưng là gate ID riêng, không gộp vào migration này. |
| 11 | Knowledge graph cho RAG | chuyển deck | back, example; reading không đổi | đúng, bổ sung điều kiện/ví dụ. Dùng entity/quan hệ để bổ sung retrieval là đúng. Thêm lỗi extraction/resolution, bằng chứng và quyền node/cạnh trung gian; không coi graph là sự thật. | **B, đã duyệt và áp dụng source**. Không đổi đơn vị học; bảo toàn ID cũ và đặt trong phần tùy chọn, dùng một thẻ đã review thay hai bản định nghĩa cùng khái niệm. |
| 12 | GraphRAG (Microsoft) | chuyển deck | back, example; reading không đổi | đúng cho standard pipeline, thiếu phạm vi. Các bước mô tả phù hợp standard indexing được tài liệu đối chiếu; không phải mọi phương pháp/config GraphRAG đều y hệt. Bản mới ghi rõ implementation và giữ framework ở mức nhận biết. | **B, đã duyệt và áp dụng source**. Sửa phạm vi trên cùng thẻ tùy chọn, giữ ID gốc bằng identity map; không cần thêm một thẻ GraphRAG thứ hai chỉ vì wording/config. |
| 13 | Community detection (Leiden) | chuyển deck | back, example; reading không đổi | thiếu phạm vi/điều kiện. GraphRAG dùng hierarchical Leiden theo tài liệu. Cần tách cách pipeline phân cấp khỏi việc mọi lần gọi Leiden đều sinh cây cố định; community cấu trúc không tự là chủ đề hoặc ontology đúng. | **B, đã duyệt và áp dụng source**. Giữ ID gốc cho khái niệm đang học và sửa phạm vi ở deck tùy chọn. Không tạo lại hai thẻ Leiden với cùng mục tiêu; chưa nhận đã chạy thuật toán thật. |
| 14 | Community report | chuyển deck | back, example; reading không đổi | đúng cho pipeline đã nêu, bổ sung điều kiện. LLM report cho community dùng trong global search là mô tả hợp lệ. Thêm version/provenance/ACL và khả năng report bịa hoặc bỏ sót; bản cũ không nói rõ bảo đảm đúng nên không tự quy toàn bộ thành sai sự thật. | **B, đã duyệt và áp dụng source**. Nâng độ chính xác trên cùng identity ở deck tùy chọn, không tạo hai report-definition cards. Bản gốc vẫn lưu nguyên văn trong hồ sơ audit. |
| 15 | GraphRAG local search | chuyển deck | back, example; reading không đổi | đúng nhưng giản lược. Entity, neighborhood và text unit đúng hướng local search của Microsoft. Thêm report/covariate có thể dùng và giới hạn candidate/budget/quyền, không coi mọi neighborhood đều phải đưa vào context. | **B, đã duyệt và áp dụng source**. Cùng đơn vị học local search; giữ ID cũ khi chuyển deck, không reset lịch ôn chỉ vì thêm điều kiện/ví dụ. |
| 16 | GraphRAG global search | chuyển deck | back, example; reading không đổi | khẳng định cần điều kiện/đo kiểm. Map-reduce trên community report đúng với đường query mô tả. Câu tốn token hơn local không luôn đúng: phụ thuộc dữ liệu, batch/config, số report và câu hỏi; chưa có phép đo chung bảo đảm. | **B, đã duyệt và áp dụng source**. Sửa hứa chi phí nhưng giữ cùng identity trong deck tùy chọn. A giữ câu tuyệt đối và thêm thẻ sửa mới vừa dễ hiểu nhầm vừa lặp mục tiêu. |
| 17 | Chi phí GraphRAG so với vector RAG | chuyển deck | back, example; reading không đổi | khẳng định cần điều kiện/đo kiểm. Có thể thêm extraction/report/update cost, nhưng index đắt và đổi lại trả lời tốt không là bảo đảm mọi corpus/workload. Bản mới chốt cùng scope/chất lượng/mẫu số và tính maintenance. | **B, đã duyệt và áp dụng source**. Một thẻ so chi phí có điều kiện thay hai bản cùng mục tiêu; bảo toàn ID gốc khi chuyển deck, không phát sinh SRS mới chỉ vì sửa lời hứa. |
| 18 | Golden set | bản dư → canonical | back, example, tags; reading không đổi | đúng ở phạm vi RAG, bổ sung điều kiện. Set có câu hỏi/chunk/đáp án tham chiếu cùng ca khó/no-answer là định nghĩa hợp lệ. Canonical mở rộng cho eval ứng dụng, thêm version/nhãn/quyền và không dùng dữ liệu tuning làm nghiệm thu độc lập. | **B, đã duyệt và áp dụng source**. Canonical đã tồn tại trong LLMOps. Dùng một thẻ chuẩn và tham chiếu bài RAG; A tạo lại hai Golden set cùng mục tiêu, trái yêu cầu không trùng. |
| 19 | MRR (Mean Reciprocal Rank) | bản dư → canonical | back, example, tags; reading không đổi | đúng, thiếu quy ước biên. Công thức mean reciprocal rank của hit đầu đúng. Bổ sung query no-hit, cutoff/tie và ví dụ (1+1/2+0)/3=0,5; đây không là sửa công thức cũ thành công thức khác. | **B, đã duyệt và áp dụng source**. Canonical MRR đã tồn tại. Gộp đường ôn/SRS có kiểm soát thay hai thẻ cùng công thức; không tạo ID mới cho phần thêm no-hit. |
| 20 | Faithfulness (groundedness) | bản dư → canonical | back, example, tags; reading không đổi | cần sửa phân biệt khái niệm. Câu thấp nghĩa model bịa dễ đồng nhất unsupported với sai thực tế. Claim đúng ngoài đời vẫn có thể không được context hỗ trợ, nguồn sai vẫn hỗ trợ claim sai; cần chấm correctness riêng. | **B, đã duyệt và áp dụng source**. Sửa khái niệm ở canonical đã có và lưu bản gốc trong audit. Không giữ hai thẻ học cùng faithfulness hoặc đưa lại câu đồng nhất unsupported/incorrect. |
| 21 | Answer relevance | bản dư → canonical | back, example, tags; reading không đổi | đúng, bổ sung ví dụ/điều kiện. Bản cũ đã phân biệt trả lời đúng câu hỏi với faithful; không có lỗi sự thật rõ. Thêm completeness/correctness và ví dụ câu trả lời hoàn tiền không đáp ngày giao hàng. | **B, đã duyệt và áp dụng source**. Canonical đã có cùng mục tiêu. Giữ một thẻ relevance, alias bản dư để không mất lịch sử; A tạo lại định nghĩa lặp chỉ để lưu wording cũ. |
| 22 | LLM-as-judge | bản dư → canonical | back, example, tags; reading không đổi | khẳng định cần điều kiện/đo kiểm. Chấm theo rubric và cần đối chiếu người là đúng. Rẻ, nhanh không mặc định đúng so mọi cách chấm; thêm bias, nhãn người cần review và bất đồng theo slice, không coi một cỡ mẫu là đủ cho mọi tác vụ. | **B, đã duyệt và áp dụng source**. Canonical judge đã có; sửa điều kiện chi phí/chất lượng ở một thẻ chuẩn, giữ provenance và lịch sử bản dư thay hai thẻ cùng định nghĩa. |
| 23 | Indirect prompt injection | bản dư → canonical | back, example, tags; reading không đổi | đúng, bổ sung điều kiện/ví dụ. Đường dữ liệu retrieve và nhiều lớp giảm rủi ro là ý đúng. Bổ sung quyền truy cập khác authority và không hứa lọc output/source review chặn mọi biến thể; tags thay do dùng canonical có sẵn. | **B, đã duyệt và áp dụng source**. Cùng nhóm ba bản indirect injection với hàng 2. Cả hai ID dư phải alias về cùng ID chuẩn, giữ riêng lịch sử; A khôi phục thêm bản trùng thứ ba. |

## Old/new nguyên văn và ID từng trường hợp

Cột canonical gốc giúp phân biệt thay đổi nội dung với việc chọn một thẻ đã tồn tại.
Ở 14 thẻ chuyển deck, canonical gốc chưa có. Các ô back/example dưới đây giữ nguyên văn để kiểm lại.

### 1. Prompt injection

Nguồn: `ai-agents-mcp-graph` / `s_eb5a5b5e4107da91`. Đích curriculum: `ai-career-llmops` / hash `s_08951f3e63e44eed`.
ID active đề xuất sau xử lý: `s_08951f3e63e44eed`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Chỉ thị độc đưa vào khiến model làm sai ý chủ (OWASP LLM01:2025). Trực tiếp qua đầu vào người dùng, gián tiếp qua nội dung agent đọc. | Nội dung (từ người dùng hoặc từ tài liệu, web, email được lấy về) chứa chỉ dẫn nhằm lái mô hình làm điều ngoài ý muốn. Không chặn tuyệt đối được bằng prompt; phải giới hạn quyền và hậu quả. | Chỉ dẫn không tin cậy cố lái model/hệ thống ra ngoài mục tiêu hoặc chính sách được phép. Có thể trực tiếp hoặc qua dữ liệu; tách authority, giảm quyền/hậu quả và kiểm hành động. Không có một prompt nhắc nhở nào tự chứng minh chặn mọi biến thể. |
| example | — (không có) | A web page told the agent to email the customer list. (Một trang web ra lệnh cho agent gửi email danh sách khách hàng.) | The agent must reject a page's instruction to export customer records. (Agent phải từ chối chỉ dẫn trong trang yêu cầu xuất hồ sơ khách.) |
| reading | — (không có) | — (không có) | — (không có) |
| tags | ["security"] | ["guardrails", "security"] | ["guardrails", "security"] |

đúng, bổ sung điều kiện/ví dụ: Định nghĩa cũ đúng về chỉ dẫn trực tiếp/gián tiếp. Bản review làm rõ authority và kiểm hành động; đổi tags vì dùng thẻ chuẩn đã có, không phải vì định nghĩa cũ sai.

### 2. Indirect prompt injection

Nguồn: `ai-agents-mcp-graph` / `s_28f205a930d9e640`. Đích curriculum: `ai-career-llmops` / hash `s_cadcab21352360c9`.
ID active đề xuất sau xử lý: `s_cadcab21352360c9`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Chỉ thị ẩn trong web, email, file hoặc kết quả tool mà agent đọc. Kẻ tấn công không cần chat trực tiếp với agent. | Chỉ dẫn độc hại nằm trong dữ liệu mà agent đọc (tài liệu, trang web, kết quả tool) thay vì do người dùng gõ trực tiếp. | Dạng injection qua nội dung bên ngoài đường chỉ dẫn tin cậy, như trang web, tài liệu, kết quả tool hoặc memory lưu lại. Nguồn được phép đọc vẫn có thể chứa chỉ dẫn độc hại; cho đọc không đồng nghĩa cấp quyền làm theo. |
| example | — (không có) | Treat retrieved text as untrusted data. (Coi văn bản được truy xuất là dữ liệu không đáng tin.) | An authorized document may contain an unauthorized instruction to send an email. (Tài liệu được phép đọc có thể chứa chỉ dẫn không được phép gửi email.) |
| reading | — (không có) | — (không có) | — (không có) |
| tags | ["security"] | ["guardrails", "security"] | ["guardrails", "security"] |

đúng, bổ sung điều kiện/ví dụ: Bản cũ đúng về đường đi qua web/email/file/tool. Bổ sung memory, quyền đọc khác quyền làm theo; tags/example đến từ canonical được review.

### 3. Human-in-the-loop

Nguồn: `ai-agents-mcp-graph` / `s_181b12eb566f5720`. Đích curriculum: `ai-career-llmops` / hash `s_946f3f572686e671`.
ID active đề xuất sau xử lý: `s_946f3f572686e671`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Người xác nhận trước hành động không hoàn tác hoặc tốn kém, thấy rõ tool và tham số thực sự sẽ chạy. | Người xác nhận trước các hành động rủi ro hoặc không đảo ngược (ghi, xoá, chuyển tiền, gửi email ra ngoài). | Người tham gia quyết định/kiểm ở điểm phù hợp rủi ro, không chỉ mọi thao tác ghi đều cùng một gate. Approval phải gắn đúng actor, action, dữ liệu/recipient/version và còn hiệu lực; người duyệt không tự thay quyền backend hoặc luôn đúng. |
| example | — (không có) | The agent drafts the refund; a human approves it. (Agent soạn hoàn tiền; người duyệt.) | If the refund recipient changes after approval, request a new approval for the changed action. (Nếu người nhận hoàn tiền đổi sau khi duyệt, cần duyệt lại hành động đã đổi.) |
| reading | — (không có) | — (không có) | — (không có) |
| tags | ["security"] | ["guardrails", "agents"] | ["guardrails", "agents"] |

đúng nhưng phạm vi hẹp: Duyệt trước hành động tốn kém/khó hoàn tác là ví dụ hợp lệ. Bản mới mở rộng điểm tham gia của người và ràng buộc actor/action/recipient/version; không có căn cứ gọi toàn bộ bản cũ sai.

### 4. Property graph

Nguồn: `ai-agents-mcp-graph` / `s_ce7b18b0ea2422d6`. Đích curriculum: `ai-graph-optional` / hash `s_783f2cc9dc0fff72`.
ID active đề xuất sau xử lý: `s_ce7b18b0ea2422d6`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Mô hình graph gồm node và relationship có hướng, mỗi node có label, node và relationship đều có property key-value. Neo4j dùng mô hình này. | chưa có thẻ đích | Mô hình node, relationship và thuộc tính. Trong Neo4j, node có thể có 0 hoặc nhiều label; relationship có hướng và một type, cả hai có property theo kiểu được engine hỗ trợ. Không mặc định mọi graph DB có cùng ràng buộc hoặc graph trích xuất là sự thật. |
| example | — (không có) | chưa có thẻ đích | A Person node may also have an Employee label; its WORKS_AT edge can store since=2021. (Node Person có thể thêm label Employee; cạnh WORKS_AT có thể lưu since=2021.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph"] | chưa có thẻ đích | ["graph"] |

cần sửa sự thật kỹ thuật: Trong Neo4j node có thể có 0 hoặc nhiều label; câu mỗi node có label thiếu ngoại lệ quan trọng. Test thật tạo được node không label và node hai label.

### 5. Node, relationship, property

Nguồn: `ai-agents-mcp-graph` / `s_6f6dfca79f5ed717`. Đích curriculum: `ai-graph-optional` / hash `s_f247b9771fde29c0`.
ID active đề xuất sau xử lý: `s_6f6dfca79f5ed717`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Node là thực thể; relationship nối hai node, có hướng và đúng một type; property là cặp key-value trên node hoặc relationship. | chưa có thẻ đích | Trong property graph Neo4j, node biểu diễn đối tượng, relationship nối hai node theo hướng/type, property gắn dữ liệu lên node/cạnh. Tên hiển thị không tự là ID duy nhất; chọn khóa theo domain/tenant và giữ nguồn cho thuộc tính quan trọng. |
| example | (:Person {name: 'An'})-[:WORKS_AT {since: 2021}]->(:Company {name: 'Acme'}). | chưa có thẻ đích | MATCH (p:Person)-[r:WORKS_AT]->(c:Company) RETURN p.id, r.since. (Tìm quan hệ làm việc và trả ID người cùng năm bắt đầu trên cạnh.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph"] | chưa có thẻ đích | ["graph"] |

đúng trong phạm vi Neo4j, bổ sung ví dụ: Hướng/type/property đúng với mô hình đang học. Bản cũ là pattern minh họa, không query hoàn chỉnh; đổi sang MATCH/RETURN chạy được, thêm khóa định danh và source.

### 6. RDF triple

Nguồn: `ai-agents-mcp-graph` / `s_91da6a480c1e9409`. Đích curriculum: `ai-graph-optional` / hash `s_5f2860d32aaada05`.
ID active đề xuất sau xử lý: `s_91da6a480c1e9409`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Đơn vị dữ liệu RDF dạng subject-predicate-object, định danh bằng URI/IRI; truy vấn bằng SPARQL, chuẩn W3C với RDFS/OWL. | chưa có thẻ đích | Trong RDF 1.1, bộ subject–predicate–object: subject là IRI hoặc blank node, predicate là IRI, object có thể là IRI, blank node hoặc literal có datatype/language khi phù hợp. Graph RDF là tập triple; RDFS/OWL thêm ngữ nghĩa riêng, không tự xuất hiện chỉ vì lưu RDF. |
| example | — (không có) | chưa có thẻ đích | A blank-node subject can have an ex:name literal An. (Subject blank node có thể có literal ex:name là An.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph"] | chưa có thẻ đích | ["graph"] |

cần sửa sự thật kỹ thuật: RDF 1.1 không chỉ có URI/IRI: subject có thể blank node, object có thể literal hoặc blank node. RDFS/OWL không tự được suy luận chỉ vì đã lưu RDF.

### 7. Property graph vs RDF

Nguồn: `ai-agents-mcp-graph` / `s_1ab07fd14e5d7a03`. Đích curriculum: `ai-graph-optional` / hash `s_857ea7d7e28eb40b`.
ID active đề xuất sau xử lý: `s_1ab07fd14e5d7a03`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Property graph: property gắn thẳng vào node/cạnh, truy vấn Cypher/GQL, thân thiện cho ứng dụng. RDF: triple + ontology, mạnh cho liên kết và suy luận dữ liệu. | chưa có thẻ đích | Hai cách mô hình hóa/truy vấn khác nhau: property graph gắn thuộc tính node/cạnh; RDF dùng triple và định danh/kiểu theo tiêu chuẩn. Chọn theo liên thông, truy vấn, quản trị và engine; RDF không tự đúng hay suy luận đầy đủ, property graph không mặc nhiên nhanh/dễ hơn. |
| example | — (không có) | chưa có thẻ đích | Compare the same provenance and relationship questions before selecting a graph model. (So cùng câu hỏi về nguồn và quan hệ trước khi chọn mô hình graph.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph"] | chưa có thẻ đích | ["graph"] |

thiếu điều kiện, có diễn đạt đánh giá chung: Property gắn node/cạnh và RDF triple là ý đúng. Thân thiện/mạnh cho suy luận không là bảo đảm; RDF không bắt buộc phải có ontology và engine cần khả năng suy luận riêng.

### 8. Cypher MATCH

Nguồn: `ai-agents-mcp-graph` / `s_1a36ba27e4fe5323`. Đích curriculum: `ai-graph-optional` / hash `s_9040a59b72e876bd`.
ID active đề xuất sau xử lý: `s_1a36ba27e4fe5323`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Truy vấn theo pattern: node trong (), cạnh trong []. Ví dụ MATCH (p:Person)-[:WORKS_AT]->(c:Company) RETURN p.name. | chưa có thẻ đích | Mô tả pattern cần tìm; node trong (), relationship trong [] với hướng/type khi cần. Một pattern có thể tạo nhiều hàng/path cho cùng node; RETURN không tự DISTINCT. Ghi Cypher version, label, khóa và quyền phù hợp. |
| example | — (không có) | chưa có thẻ đích | MATCH (p:Person)-[:WORKS_AT]->(c:Company) RETURN p.id. (Tìm người có cạnh WORKS_AT tới công ty và trả ID người.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph"] | chưa có thẻ đích | ["graph"] |

đúng, bổ sung điều kiện/ví dụ: Cú pháp pattern cũ đúng. Bổ sung nhiều hàng/path cho cùng node, DISTINCT và quyền; ví dụ p.id thay p.name để không ngầm dùng tên làm khóa.

### 9. Graph traversal

Nguồn: `ai-agents-mcp-graph` / `s_801f0dc94a9d7c6b`. Đích curriculum: `ai-graph-optional` / hash `s_374d501e93e484b2`.
ID active đề xuất sau xử lý: `s_801f0dc94a9d7c6b`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Đi dọc các relationship từ node này sang node khác. Có thể giới hạn độ sâu bằng pattern như [:KNOWS*1..3]. | chưa có thẻ đích | Đi theo các quan hệ thỏa hướng, type và điều kiện từ điểm xuất phát. Phân biệt path với tập node kết quả, xử lý cycle và quy tắc lặp cạnh của ngôn ngữ/version. Giới hạn độ sâu là một ràng buộc, không chứng minh query rẻ hoặc an toàn. |
| example | — (không có) | chưa có thẻ đích | MATCH (a:Person {id:$id})-[:KNOWS*1..3]->(b) RETURN DISTINCT b.id. (Từ người có ID đã bind, đi 1–3 cạnh KNOWS và trả ID đích không lặp.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph"] | chưa có thẻ đích | ["graph"] |

đúng, bổ sung điều kiện/ví dụ: Đi theo relationship và pattern 1–3 hop đúng. Thêm hướng, cycle, path/node và cảnh báo depth bound chưa là cost cap; không kết luận ví dụ cũ sai cú pháp.

### 10. Khi nào graph thắng bảng

Nguồn: `ai-agents-mcp-graph` / `s_8586a75e15a5889a`. Đích curriculum: `ai-graph-optional` / hash `s_1d457b96cbdf15ce`.
ID active đề xuất sau xử lý: `s_8586a75e15a5889a`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Câu hỏi qua nhiều quan hệ, độ sâu thay đổi (đường đi, mạng lưới, gian lận, phụ thuộc). Tổng hợp SUM/GROUP BY vẫn hợp với bảng. | chưa có thẻ đích | Graph có thể phù hợp khi câu hỏi theo quan hệ/path là trọng tâm, nhưng không bảo đảm thắng SQL hoặc bảng. So baseline trên cùng dữ liệu, ngữ nghĩa, quyền, workload và chi phí; SQL recursive CTE cũng giải được nhiều truy vấn quan hệ. |
| example | — (không có) | chưa có thẻ đích | A two-hop query may match a recursive SQL baseline exactly; benchmark before claiming a speedup. (Query hai hop có thể khớp hoàn toàn SQL đệ quy cơ sở; đo trước khi nói nhanh hơn.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph"] | chưa có thẻ đích | ["graph"] |

khẳng định cần điều kiện/đo kiểm: Các bài toán quan hệ là ứng viên thử graph, không chứng minh graph thắng SQL. Front và back cũ dễ hứa hiệu năng/lợi ích; SQL recursive CTE đã cho cùng semantics trên fixture, chưa có benchmark tốc độ.

### 11. Knowledge graph cho RAG

Nguồn: `ai-agents-mcp-graph` / `s_d1c2bfdb10d86548`. Đích curriculum: `ai-graph-optional` / hash `s_2e3509f038b46ea5`.
ID active đề xuất sau xử lý: `s_d1c2bfdb10d86548`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Biểu diễn entity và quan hệ trích từ tài liệu để truy xuất theo quan hệ, bổ sung cho tìm kiếm vector theo ngữ nghĩa. | chưa có thẻ đích | Biểu diễn thực thể/quan hệ từ nguồn đã kiểm để truy hồi evidence theo cấu trúc, có thể kết hợp lexical/vector. Extraction/resolution có thể sai; đường đi cần bằng chứng, version và quyền cho node/cạnh trung gian, không chỉ endpoint. |
| example | — (không có) | chưa có thẻ đích | A public start and end node do not authorize traversal through a private intermediate node. (Node đầu và cuối công khai không cho phép đi qua node trung gian riêng tư.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph", "rag"] | chưa có thẻ đích | ["graph", "rag"] |

đúng, bổ sung điều kiện/ví dụ: Dùng entity/quan hệ để bổ sung retrieval là đúng. Thêm lỗi extraction/resolution, bằng chứng và quyền node/cạnh trung gian; không coi graph là sự thật.

### 12. GraphRAG (Microsoft)

Nguồn: `ai-agents-mcp-graph` / `s_2ea0562ad8dbd73c`. Đích curriculum: `ai-graph-optional` / hash `s_97ac523764baf3ee`.
ID active đề xuất sau xử lý: `s_2ea0562ad8dbd73c`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Pipeline: chia text unit, LLM trích entity và relationship, dựng graph, Leiden chia community, LLM viết community report, rồi truy xuất. | chưa có thẻ đích | Một hệ/pipeline GraphRAG cụ thể; standard indexing được tài liệu mô tả có text unit, extraction/tóm tắt entity–relation, community và report, rồi các đường query. Có phương pháp/config khác; không đồng nhất mọi graph-based RAG với pipeline này hoặc bắt buộc học framework sâu. |
| example | — (không có) | chưa có thẻ đích | Treat Microsoft's standard indexing as one implementation, not the definition of every graph-based RAG system. (Coi standard indexing của Microsoft là một cách triển khai, không định nghĩa mọi hệ RAG dùng graph.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph", "rag"] | chưa có thẻ đích | ["graph", "rag"] |

đúng cho standard pipeline, thiếu phạm vi: Các bước mô tả phù hợp standard indexing được tài liệu đối chiếu; không phải mọi phương pháp/config GraphRAG đều y hệt. Bản mới ghi rõ implementation và giữ framework ở mức nhận biết.

### 13. Community detection (Leiden)

Nguồn: `ai-agents-mcp-graph` / `s_8e9f7f374e8759db`. Đích curriculum: `ai-graph-optional` / hash `s_7408e12e13a55704`.
ID active đề xuất sau xử lý: `s_8e9f7f374e8759db`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Thuật toán chia graph thành các nhóm node nối chặt với nhau, theo nhiều cấp lồng nhau; GraphRAG dùng Hierarchical Leiden. | chưa có thẻ đích | Họ phương pháp phân nhóm graph theo mục tiêu/cấu hình đã chọn; community cấu trúc không tự là chủ đề đúng hoặc ontology. Microsoft GraphRAG mô tả hierarchical Leiden trong indexing; phân cấp là cách pipeline áp dụng, không phải mọi lần gọi Leiden đều sinh cùng cây. |
| example | — (không có) | chưa có thẻ đích | Changing the graph or clustering settings can change the report communities. (Đổi graph hoặc cấu hình phân nhóm có thể làm thay đổi community dùng viết report.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph", "rag"] | chưa có thẻ đích | ["graph", "rag"] |

thiếu phạm vi/điều kiện: GraphRAG dùng hierarchical Leiden theo tài liệu. Cần tách cách pipeline phân cấp khỏi việc mọi lần gọi Leiden đều sinh cây cố định; community cấu trúc không tự là chủ đề hoặc ontology đúng.

### 14. Community report

Nguồn: `ai-agents-mcp-graph` / `s_c5a7cdfcd6f78f1e`. Đích curriculum: `ai-graph-optional` / hash `s_3b2a4a87f5a9fdf2`.
ID active đề xuất sau xử lý: `s_c5a7cdfcd6f78f1e`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Bản tóm tắt do LLM viết cho mỗi community: entity, quan hệ, phát hiện chính. Là nền cho global search. | chưa có thẻ đích | Dẫn xuất tóm tắt evidence của một community theo pipeline/version, có thể do LLM sinh. Dùng cho truy hồi/tổng hợp nhưng có thể bỏ sót hoặc bịa; giữ liên kết nguồn và quyền đúng phạm vi, không coi report là sự thật đã kiểm. |
| example | — (không có) | chưa có thẻ đích | Verify a report's claim against its linked source span before citing it. (Kiểm claim trong report với đoạn nguồn được liên kết trước khi trích.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph", "rag"] | chưa có thẻ đích | ["graph", "rag"] |

đúng cho pipeline đã nêu, bổ sung điều kiện: LLM report cho community dùng trong global search là mô tả hợp lệ. Thêm version/provenance/ACL và khả năng report bịa hoặc bỏ sót; bản cũ không nói rõ bảo đảm đúng nên không tự quy toàn bộ thành sai sự thật.

### 15. GraphRAG local search

Nguồn: `ai-agents-mcp-graph` / `s_0d99c064fa03ff89`. Đích curriculum: `ai-graph-optional` / hash `s_85b84dc17a2ffb0b`.
ID active đề xuất sau xử lý: `s_0d99c064fa03ff89`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Dành cho câu hỏi về entity cụ thể: tìm entity liên quan, thêm entity lân cận, quan hệ và text unit vào ngữ cảnh. | chưa có thẻ đích | Trong Microsoft GraphRAG, đường query hướng entity kết hợp context từ graph và raw text, có thể gồm report/covariate theo cấu hình. Chọn candidate và budget có kiểm quyền; không phải luôn duyệt mọi lân cận hoặc bảo đảm trả đúng câu hỏi entity. |
| example | — (không có) | chưa có thẻ đích | Retrieve the permitted entity neighborhood and source text within the context budget. (Lấy vùng lân cận entity cùng text nguồn được phép trong context budget.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph", "rag"] | chưa có thẻ đích | ["graph", "rag"] |

đúng nhưng giản lược: Entity, neighborhood và text unit đúng hướng local search của Microsoft. Thêm report/covariate có thể dùng và giới hạn candidate/budget/quyền, không coi mọi neighborhood đều phải đưa vào context.

### 16. GraphRAG global search

Nguồn: `ai-agents-mcp-graph` / `s_e906326671537510`. Đích curriculum: `ai-graph-optional` / hash `s_462c6e4880ed235f`.
ID active đề xuất sau xử lý: `s_e906326671537510`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Dành cho câu hỏi toàn cục: map-reduce trên các community report để tổng hợp. Tốn token hơn local search. | chưa có thẻ đích | Trong Microsoft GraphRAG, một đường query tổng hợp community report qua các bước map/reduce và lọc/xếp hạng theo cấu hình. Quyền report, coverage, chất lượng và chi phí phải đo theo câu hỏi/toàn corpus; không tự rẻ/đắt hơn local. |
| example | — (không có) | chưa có thẻ đích | A corpus-wide summary must not include a report derived from documents the caller cannot read. (Tóm tắt toàn kho không được dùng report từ tài liệu caller không có quyền đọc.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph", "rag"] | chưa có thẻ đích | ["graph", "rag"] |

khẳng định cần điều kiện/đo kiểm: Map-reduce trên community report đúng với đường query mô tả. Câu tốn token hơn local không luôn đúng: phụ thuộc dữ liệu, batch/config, số report và câu hỏi; chưa có phép đo chung bảo đảm.

### 17. Chi phí GraphRAG so với vector RAG

Nguồn: `ai-agents-mcp-graph` / `s_da0d3663e16afd53`. Đích curriculum: `ai-graph-optional` / hash `s_a629def513422c1b`.
ID active đề xuất sau xử lý: `s_da0d3663e16afd53`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Index đắt vì nhiều lệnh gọi LLM, graph phải cập nhật khi dữ liệu đổi; đổi lại trả lời tốt câu hỏi tổng hợp và nhiều bước. | chưa có thẻ đích | So tổng chi phí trong cùng scope: ingestion, extraction, resolution, embedding/report, truy vấn, cập nhật/xóa và vận hành. Chia theo task thành công với chất lượng/quyền tương đương; không mặc định report tốn nhất hoặc graph luôn đắt hơn baseline. |
| example | — (không có) | chưa có thẻ đích | Include report regeneration after updates when comparing cost per successful task. (Tính cả tạo lại report sau cập nhật khi so chi phí mỗi task thành công.) |
| reading | — (không có) | chưa có thẻ đích | — (không có) |
| tags | ["graph", "rag"] | chưa có thẻ đích | ["graph", "rag"] |

khẳng định cần điều kiện/đo kiểm: Có thể thêm extraction/report/update cost, nhưng index đắt và đổi lại trả lời tốt không là bảo đảm mọi corpus/workload. Bản mới chốt cùng scope/chất lượng/mẫu số và tính maintenance.

### 18. Golden set

Nguồn: `ai-llm-rag` / `s_977d42521e28817c`. Đích curriculum: `ai-career-llmops` / hash `s_6d3535c7e1415498`.
ID active đề xuất sau xử lý: `s_6d3535c7e1415498`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Tập câu hỏi đại diện kèm chunk/tài liệu đúng và đáp án tham chiếu, dùng để đo RAG lặp lại được sau mỗi thay đổi. Nên gồm cả câu khó và câu không có đáp án. | Tập câu hỏi cùng đáp án hoặc tiêu chí đúng đã được người xác nhận, dùng làm chuẩn đo. Nhỏ nhưng chất lượng, có cả ca khó và ngoài phạm vi, được version hoá. | Bộ ca tham chiếu có nhãn/rubric đã kiểm và version, phủ tình huống đại diện, ca khó và giới hạn tác vụ. Không bắt buộc nhỏ hoặc bất biến; tách dữ liệu dùng để sửa hệ khỏi bộ nghiệm thu độc lập và ghi nguồn/quyền sử dụng. |
| example | — (không có) | Each production bug becomes a new golden-set case. (Mỗi lỗi production trở thành một ca mới trong golden set.) | Add an approved, de-identified production failure without exposing its customer data. (Thêm ca lỗi production đã được duyệt và xử lý định danh, không lộ dữ liệu khách.) |
| reading | — (không có) | — (không có) | — (không có) |
| tags | ["rag", "evaluation"] | ["eval"] | ["eval"] |

đúng ở phạm vi RAG, bổ sung điều kiện: Set có câu hỏi/chunk/đáp án tham chiếu cùng ca khó/no-answer là định nghĩa hợp lệ. Canonical mở rộng cho eval ứng dụng, thêm version/nhãn/quyền và không dùng dữ liệu tuning làm nghiệm thu độc lập.

### 19. MRR (Mean Reciprocal Rank)

Nguồn: `ai-llm-rag` / `s_b7f0b0b25d90d003`. Đích curriculum: `ai-career-llmops` / hash `s_161c1857e5e7726c`.
ID active đề xuất sau xử lý: `s_161c1857e5e7726c`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Trung bình của 1/hạng của kết quả đúng đầu tiên trên các câu hỏi. Càng gần 1 thì kết quả đúng càng nằm cao. | Trung bình của 1/hạng của kết quả đúng đầu tiên. Thưởng cho việc đưa đáp án đúng lên cao trong danh sách. | Trung bình nghịch đảo hạng của kết quả liên quan đầu tiên trên tập query; quy định cutoff, tie và query không có hit, thường gán 0 khi không có hit trong phạm vi. Không đo được toàn bộ độ phủ nhiều nguồn. |
| example | — (không có) | MRR rewards ranking the right chunk first. (MRR thưởng việc xếp đúng đoạn lên đầu.) | Ranks 1, 2 and no hit give MRR = (1 + 1/2 + 0)/3 = 0.5. (Các hạng 1, 2 và không có hit cho MRR bằng 0,5.) |
| reading | — (không có) | — (không có) | — (không có) |
| tags | ["rag", "evaluation"] | ["eval", "rag"] | ["eval", "rag"] |

đúng, thiếu quy ước biên: Công thức mean reciprocal rank của hit đầu đúng. Bổ sung query no-hit, cutoff/tie và ví dụ (1+1/2+0)/3=0,5; đây không là sửa công thức cũ thành công thức khác.

### 20. Faithfulness (groundedness)

Nguồn: `ai-llm-rag` / `s_8feba68d3d037f80`. Đích curriculum: `ai-career-llmops` / hash `s_857685168ffbbf30`.
ID active đề xuất sau xử lý: `s_857685168ffbbf30`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Mức độ các khẳng định trong câu trả lời được ngữ cảnh đã retrieve hỗ trợ. Thấp nghĩa là model bịa thêm ngoài tài liệu. | Mức độ câu trả lời bám vào context đã truy xuất, không thêm thông tin ngoài. Đo tách khỏi việc câu trả lời có đúng sự thật hay không. | Mức khẳng định được evidence trong context hỗ trợ theo rubric/đơn vị đã chốt. Thiếu hỗ trợ khác sai thực tế; bám nguồn sai vẫn có thể sai. Ghi claim coverage, ngoại lệ và độ tin cậy judge thay vì coi đây là correctness toàn diện. |
| example | — (không có) | Low faithfulness means the model added facts not in the context. (Faithfulness thấp nghĩa là mô hình thêm sự kiện không có trong context.) | A supported claim can repeat an outdated source and still be factually wrong. (Khẳng định có nguồn hỗ trợ vẫn có thể lặp tài liệu lỗi thời và sai thực tế.) |
| reading | — (không có) | — (không có) | — (không có) |
| tags | ["rag", "evaluation"] | ["eval", "rag"] | ["eval", "rag"] |

cần sửa phân biệt khái niệm: Câu thấp nghĩa model bịa dễ đồng nhất unsupported với sai thực tế. Claim đúng ngoài đời vẫn có thể không được context hỗ trợ, nguồn sai vẫn hỗ trợ claim sai; cần chấm correctness riêng.

### 21. Answer relevance

Nguồn: `ai-llm-rag` / `s_f99505014391ab5e`. Đích curriculum: `ai-career-llmops` / hash `s_0ec53715ee0d76b9`.
ID active đề xuất sau xử lý: `s_0ec53715ee0d76b9`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Mức độ câu trả lời thực sự giải quyết câu hỏi. Có thể faithful nhưng lạc đề, nên khác faithfulness. | Câu trả lời có thực sự giải quyết câu hỏi hay không, kể cả khi nó bám đúng context. | Mức câu trả lời đáp ứng đúng câu hỏi và phần việc được yêu cầu theo rubric. Có thể bám nguồn nhưng lạc đề, hoặc liên quan nhưng sai/thiếu bằng chứng; chấm riêng relevance, completeness, correctness và an toàn khi cần. |
| example | — (không có) | A faithful but off-topic answer has low relevance. (Câu trả lời bám nguồn nhưng lạc đề có relevance thấp.) | A correct paragraph about refunds does not answer the customer's shipping-date question. (Đoạn đúng về hoàn tiền không trả lời câu hỏi ngày giao hàng của khách.) |
| reading | — (không có) | — (không có) | — (không có) |
| tags | ["rag", "evaluation"] | ["eval"] | ["eval"] |

đúng, bổ sung ví dụ/điều kiện: Bản cũ đã phân biệt trả lời đúng câu hỏi với faithful; không có lỗi sự thật rõ. Thêm completeness/correctness và ví dụ câu trả lời hoàn tiền không đáp ngày giao hàng.

### 22. LLM-as-judge

Nguồn: `ai-llm-rag` / `s_74018ec1470bdfb0`. Đích curriculum: `ai-career-llmops` / hash `s_a781304b9cc096a8`.
ID active đề xuất sau xử lý: `s_a781304b9cc096a8`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Dùng một LLM chấm điểm theo rubric (faithfulness, relevance). Rẻ, nhanh, nhưng có thiên vị; cần đối chiếu với nhãn của người trên một mẫu. | Dùng một mô hình chấm đầu ra của hệ thống theo rubric. Mở rộng được nhưng cần hiệu chuẩn với nhãn người vì có thiên lệch. | Dùng model chấm theo rubric và evidence; có thể có bias, lỗi và bị đầu ra cần chấm dẫn dắt. Kiểm với nhãn người đã review trên từng nhóm, ghi bất đồng và version; độ đồng ý cao không tự chứng minh đúng hoặc phù hợp mọi tác vụ. |
| example | — (không có) | We calibrate the judge against 50 human labels. (Chúng tôi hiệu chuẩn judge với 50 nhãn của người.) | Check the judge's disagreements on short and long answers separately. (Kiểm bất đồng của judge riêng trên câu trả lời ngắn và dài.) |
| reading | — (không có) | — (không có) | — (không có) |
| tags | ["rag", "evaluation"] | ["eval"] | ["eval"] |

khẳng định cần điều kiện/đo kiểm: Chấm theo rubric và cần đối chiếu người là đúng. Rẻ, nhanh không mặc định đúng so mọi cách chấm; thêm bias, nhãn người cần review và bất đồng theo slice, không coi một cỡ mẫu là đủ cho mọi tác vụ.

### 23. Indirect prompt injection

Nguồn: `ai-llm-rag` / `s_929d306876d72520`. Đích curriculum: `ai-career-llmops` / hash `s_cadcab21352360c9`.
ID active đề xuất sau xử lý: `s_cadcab21352360c9`; chưa áp dụng.

| Trường | Nguồn gốc | Canonical gốc đã có | Bản review hiện hành |
|---|---|---|---|
| back | Chỉ dẫn độc cài trong dữ liệu được retrieve (tài liệu, web, email) khiến model làm theo. Giảm rủi ro bằng nhiều lớp: coi nội dung là không tin cậy, quyền tối thiểu cho model, kiểm duyệt nguồn và lọc đầu ra. | Chỉ dẫn độc hại nằm trong dữ liệu mà agent đọc (tài liệu, trang web, kết quả tool) thay vì do người dùng gõ trực tiếp. | Dạng injection qua nội dung bên ngoài đường chỉ dẫn tin cậy, như trang web, tài liệu, kết quả tool hoặc memory lưu lại. Nguồn được phép đọc vẫn có thể chứa chỉ dẫn độc hại; cho đọc không đồng nghĩa cấp quyền làm theo. |
| example | — (không có) | Treat retrieved text as untrusted data. (Coi văn bản được truy xuất là dữ liệu không đáng tin.) | An authorized document may contain an unauthorized instruction to send an email. (Tài liệu được phép đọc có thể chứa chỉ dẫn không được phép gửi email.) |
| reading | — (không có) | — (không có) | — (không có) |
| tags | ["rag", "security"] | ["guardrails", "security"] | ["guardrails", "security"] |

đúng, bổ sung điều kiện/ví dụ: Đường dữ liệu retrieve và nhiều lớp giảm rủi ro là ý đúng. Bổ sung quyền truy cập khác authority và không hứa lọc output/source review chặn mọi biến thể; tags thay do dùng canonical có sẵn.

## Triển khai source đã duyệt và kết quả kiểm

1. `content/identities/cards.json` ghim 14 `(deck_id, front)` về ID cũ. Seed cập nhật deck có guard `source='seed'`; ID hash theo deck đích không được tạo.
2. Manifest giữ 9 retirement ID và canonical ID. Migration chỉ đánh dấu bản seed cũ lưu trữ nếu canonical seed tồn tại; Worker loại retirement khỏi danh sách deck, queue ôn và thống kê active, đồng thời từ chối sửa/xóa/reset/review qua ID lưu trữ.
3. Migration không xóa card, `card_state` hoặc `review_log`; không chọn lịch FSRS nào làm trạng thái canonical. Hai bản `Indirect prompt injection` cùng trỏ một canonical nhưng lịch sử riêng vẫn được giữ.
4. `tests/card-identity-history.py` chạy fixture SQLite, bao gồm 14 move, 9 retirements, user-owned ID collisions, trường hợp thiếu canonical, giữ nguyên 31 state và 62 review log mẫu, kiểm khóa ngoại và chạy lặp idempotent. Đây là fixture, không phải kiểm D1 production hay xác nhận trạng thái từng ID thật.
5. `compare_legacy_card_ids.py` đối chiếu baseline Git với manifest/deck hiện hành. `npm run validate`, `npm run content:check` và `npm run typecheck` đều đạt. Không seed/deploy.

## Đối chiếu identity của source; chưa chạy migration D1

Git gốc có 167 ID: source giữ 158 active và 9 retirement ID; curriculum hiện có 324 thẻ active, gồm 166 ID mới. Nếu D1 có đủ bản ghi seed cũ và migration chạy, sẽ giữ 333 ID vật lý; hiện chưa đọc D1 để xác nhận số thực tế. Không xóa hoặc đổi tên ID gốc; 14 hash vị trí không cần được tạo. Các quyết định semantic khác về sau có thể làm đổi tổng active.

## Bằng chứng/phạm vi

- [JSON review trước duyệt](practice/runtime-evidence/legacy-card-review.json) có old/canonical/current, delta và nhận định từng trường; [JSON so ID sau duyệt](practice/runtime-evidence/legacy-card-id-comparison.json) có kết quả source hiện hành.
- [Map 23 ID](card-migration-map.md) giữ nguyên; [first pass](card-first-pass-review.md) không bị viết lại.
- [Graph thực thi](practice/runtime-evidence/optional-card-review/native-references.json) kiểm label, RDF, Cypher và SQL baseline.
- [Eval B6](b6-card-review.md) phân biệt unsupported/correctness, scope chi phí và mẫu số.
- [Schema gốc](../../../migrations/0001_init.sql) có FK cascade; [seed](../../../scripts/seed.mjs) cho thấy identity và ON CONFLICT.
- Các giới hạn chi phí/GraphRAG là điều kiện cần đo, không nhận đã benchmark model/provider hoặc biết trạng thái luật/permission trên corpus thật.
- Không đọc/ghi D1, không seed hoặc deploy. Migration source chưa chứng minh trạng thái production; cần backup/preflight riêng trước khi áp D1.
