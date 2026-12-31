# Đối chiếu ID thẻ trước khi nạp D1

**Cập nhật sau khi duyệt B (2026-12-06):** source đã có stable identity map cho 14 thẻ chuyển sang deck graph tùy chọn và migration `0018_ai_card_identity.sql` để chuyển đúng ID seed cũ; 9 bản dư được giữ lại, đánh dấu lưu trữ và map về canonical qua `content/identities/cards.json`. Không sửa hoặc gộp `card_state`/`review_log`. Migration chưa chạy trên D1; chưa seed/deploy.

Bảng dưới là phép đối chiếu ID cũ với hash theo deck/front trước khi áp stable identity. Cột “ID đích theo seed” là hash vị trí không còn được tạo cho 14 thẻ chuyển deck; với 9 bản dư, đó là ID canonical đang hoạt động. Xem [script so ID](practice/compare_legacy_card_ids.py) và [kết quả](practice/runtime-evidence/legacy-card-id-comparison.json) để biết kết quả source hiện hành.

Migration chỉ nhắm đúng ID `source='seed'` và deck gốc được duyệt. Nó không xóa card hoặc lịch sử SRS, không áp theo front lên thẻ user/import. Kết quả fixture xác nhận idempotence và giữ nguyên lịch sử; trạng thái production D1 chưa được đọc hoặc thay đổi.

|ID cũ|Deck cũ|ID đích theo seed|Deck đích|Front|
|---|---|---|---|---|
|s_eb5a5b5e4107da91|ai-agents-mcp-graph|s_08951f3e63e44eed|ai-career-llmops|Prompt injection|
|s_28f205a930d9e640|ai-agents-mcp-graph|s_cadcab21352360c9|ai-career-llmops|Indirect prompt injection|
|s_181b12eb566f5720|ai-agents-mcp-graph|s_946f3f572686e671|ai-career-llmops|Human-in-the-loop|
|s_ce7b18b0ea2422d6|ai-agents-mcp-graph|s_783f2cc9dc0fff72|ai-graph-optional|Property graph|
|s_6f6dfca79f5ed717|ai-agents-mcp-graph|s_f247b9771fde29c0|ai-graph-optional|Node, relationship, property|
|s_91da6a480c1e9409|ai-agents-mcp-graph|s_5f2860d32aaada05|ai-graph-optional|RDF triple|
|s_1ab07fd14e5d7a03|ai-agents-mcp-graph|s_857ea7d7e28eb40b|ai-graph-optional|Property graph vs RDF|
|s_1a36ba27e4fe5323|ai-agents-mcp-graph|s_9040a59b72e876bd|ai-graph-optional|Cypher MATCH|
|s_801f0dc94a9d7c6b|ai-agents-mcp-graph|s_374d501e93e484b2|ai-graph-optional|Graph traversal|
|s_8586a75e15a5889a|ai-agents-mcp-graph|s_1d457b96cbdf15ce|ai-graph-optional|Khi nào graph thắng bảng|
|s_d1c2bfdb10d86548|ai-agents-mcp-graph|s_2e3509f038b46ea5|ai-graph-optional|Knowledge graph cho RAG|
|s_2ea0562ad8dbd73c|ai-agents-mcp-graph|s_97ac523764baf3ee|ai-graph-optional|GraphRAG (Microsoft)|
|s_8e9f7f374e8759db|ai-agents-mcp-graph|s_7408e12e13a55704|ai-graph-optional|Community detection (Leiden)|
|s_c5a7cdfcd6f78f1e|ai-agents-mcp-graph|s_3b2a4a87f5a9fdf2|ai-graph-optional|Community report|
|s_0d99c064fa03ff89|ai-agents-mcp-graph|s_85b84dc17a2ffb0b|ai-graph-optional|GraphRAG local search|
|s_e906326671537510|ai-agents-mcp-graph|s_462c6e4880ed235f|ai-graph-optional|GraphRAG global search|
|s_da0d3663e16afd53|ai-agents-mcp-graph|s_a629def513422c1b|ai-graph-optional|Chi phí GraphRAG so với vector RAG|
|s_977d42521e28817c|ai-llm-rag|s_6d3535c7e1415498|ai-career-llmops|Golden set|
|s_b7f0b0b25d90d003|ai-llm-rag|s_161c1857e5e7726c|ai-career-llmops|MRR (Mean Reciprocal Rank)|
|s_8feba68d3d037f80|ai-llm-rag|s_857685168ffbbf30|ai-career-llmops|Faithfulness (groundedness)|
|s_f99505014391ab5e|ai-llm-rag|s_0ec53715ee0d76b9|ai-career-llmops|Answer relevance|
|s_74018ec1470bdfb0|ai-llm-rag|s_a781304b9cc096a8|ai-career-llmops|LLM-as-judge|
|s_929d306876d72520|ai-llm-rag|s_cadcab21352360c9|ai-career-llmops|Indirect prompt injection|
