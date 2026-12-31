# URL và các điểm cần đối chiếu

Ngày kiểm: 2026-12-02 (Asia/Saigon). Dùng HTTP GET, theo redirect; chỉ ghi mã phản hồi, không coi HTTP 200 là bằng chứng nội dung đúng. Các đợt đầu chủ yếu dùng nguồn nội bộ/data-eng; review bài giảng sau đó thêm nguồn Python, Git, Pydantic, W3C và Cypher đã mở đọc. Chạy lại kiểm URL trước xuất bản vì trang có thể đổi.

Nguồn chính thức đã đối chiếu cho ví dụ hiện có: changelog MCP theo phiên bản và README pgvector. Nội dung MCP cũ được ghi là ví dụ theo phiên bản, không khẳng định mọi SDK đã hỗ trợ. Các số chiều/index trong ví dụ pgvector phải đối chiếu đúng bản extension khi thực hành.

## Điểm chưa thể coi là sự thật cố định

- Danh mục embedding của nhà cung cấp: thẻ giữ front/ID để không làm mất lịch sử nhưng back chuyển thành yêu cầu kiểm danh mục tại thời điểm sử dụng.
- Model cụ thể, tokenization và giá: chỉ coi là ví dụ; đo usage và nhập đơn giá có ngày khi làm dự án.
- Phiên bản MCP/client SDK, endpoint, authorization: dùng contract tests và đặc tả được chọn; không suy từ một phiên bản sang mọi dịch vụ.
- Tham số và giới hạn index vector: ví dụ đã đối chiếu nguồn, cần kiểm loại dữ liệu/index và phiên bản cài thật.
- Bias, quyền sử dụng và riêng tư: chỉ kết luận trên ca và nguồn đã kiểm; không phải tư vấn pháp lý hay chứng nhận công bằng.
- Quality gate trên model thật: chưa được thực hiện trong lần biên soạn nội dung này; mock/replay không chứng minh chất lượng model.
- App vẫn có fallback bốc đề và chưa lọc bậc/chapter, xem curriculum.md. DB chưa seed và chưa xử lý 23 đối chiếu SRS, xem card-migration-map.md.

## Toàn bộ URL ngoài tìm thấy trong nội dung

|URL nguồn|Kết quả GET|URL sau redirect|Xuất hiện|
|---|---|---|---|
|https://api.example.com/embed|MINH HỌA — endpoint giả, không phải resource|https://api.example.com/embed|library\python-for-ai-engineers.md|
|https://arxiv.org/abs/2005.11401|200|https://arxiv.org/abs/2005.11401|library\vector-search-and-rag-cheatsheet.md|
|https://arxiv.org/abs/2306.05685|200|https://arxiv.org/abs/2306.05685|library\llmops-evaluation-guardrails.md|
|https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/overview|200|https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview|library\mcp-and-agents-cheatsheet.md|
|https://docs.pydantic.dev/latest/|200|https://pydantic.dev/docs/validation/latest/get-started/|library\python-for-ai-engineers.md|
|https://docs.pytest.org/en/stable/|200|https://docs.pytest.org/en/stable/|library\python-for-ai-engineers.md|
|https://docs.python.org/3/library/asyncio.html|200|https://docs.python.org/3/library/asyncio.html|library\python-for-ai-engineers.md|
|https://docs.ragas.io/en/stable/|200|https://docs.ragas.io/en/stable/|library\vector-search-and-rag-cheatsheet.md|
|https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/changelog.mdx|200|https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/changelog.mdx|đối chiếu sự thật theo phiên bản|
|https://github.com/pgvector/pgvector|200|https://github.com/pgvector/pgvector|library\vector-search-and-rag-cheatsheet.md, đối chiếu sự thật theo phiên bản|
|https://host/mcp|MINH HỌA — endpoint giả, không phải resource|https://host/mcp|learn\mcp-protocol.yaml|
|https://modelcontextprotocol.io/docs/getting-started/intro|200|https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro|library\mcp-and-agents-cheatsheet.md|
|https://modelcontextprotocol.io/specification/latest|200|https://modelcontextprotocol.io/specification/2026-07-28|library\mcp-and-agents-cheatsheet.md|
|https://www.anthropic.com/engineering/building-effective-agents|200|https://www.anthropic.com/research/building-effective-agents|library\mcp-and-agents-cheatsheet.md|
|https://www.anthropic.com/engineering/writing-tools-for-agents|200|https://www.anthropic.com/research/writing-tools-for-agents|library\mcp-and-agents-cheatsheet.md|
|https://www.python-httpx.org/async/|200|https://www.python-httpx.org/async/|library\python-for-ai-engineers.md|

Hai URL api.example.com và host/mcp là placeholder trong ví dụ code/giao thức, không phải tài liệu cần truy cập. Các URL tài liệu còn lại đều trả HTTP 200 ở lần kiểm này.

## Đối chiếu bổ sung danh mục embedding

Tại thời điểm kiểm, tài liệu chính thức dưới đây mô tả Anthropic không cung cấp embedding model riêng. Thẻ giữ định danh nhưng gắn ngày kiểm, không coi đây là thuộc tính bất biến của ứng dụng LLM.

|Nguồn|GET|Sau redirect|
|---|---|---|
|https://platform.claude.com/docs/en/build-with-claude/embeddings|200|https://platform.claude.com/docs/en/build-with-claude/embeddings|


## Nguồn bổ sung trong review bài giảng 02/12/2026

Đã mở đọc nội dung chính thức (không gọi đó là kiểm mọi SDK hay benchmark): Python venv/sqlite3/http.server; Git gitignore; Pydantic models/strict mode; RDF Concepts W3C; Cypher MATCH Neo4j. URL đầy đủ và mục đích đối chiếu nằm trong lecture-review.md. MCP2026-07-28 và pgvector được đọc lại: giữ thông tin có nguồn, bỏ default/giới hạn sản phẩm khỏi bài nguyên lý khi không cần. Chưa chạy Neo4j/Cypher engine hoặc cặp MCP client/server thật.


## Kiểm thực thi03/12/2026

Giới hạn chưa chạy MCP/Cypher/render của lần02/12 đã được xử lý ở [runtime-check-report.md](runtime-check-report.md): Neo4j thật15 ca, MCP hai transport26 ca, frontend442 trạng thái và hoạt ảnh30 bài. Bản SDK/engine thực tế cùng source hash nằm trong practice/runtime-evidence/environment.json và render-results.json. OAuth remote, model quality và Safari thật vẫn chưa đo.
