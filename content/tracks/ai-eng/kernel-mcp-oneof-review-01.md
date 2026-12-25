# B5: oneOf/anyOf và MCP stdio thật

Đã review Agents28 với LLM27, schema đóng/type-hint và structuredContent đã dạy, rồi thêm [bài riêng](library/mcp-schema-alternatives.md). Trọng tâm mới là đếm nhánh và kiểm exactly-one, không viết lại bài required-key hoặc gọi runtime validation theo tên.

Thêm mcp-schema-alternatives và mcp-schema-wire-check trước mcp-contract-tests/agents-mcp-checkpoint, mỗi phiên25 phút. Hiện82 path lesson,44 library,30 learn; giữ nguyên80 lesson cũ và43 library cũ. Đọc35 phút nằm trong50 phút focus, thực hành riêng45–70 phút ước lượng; không cộng đọc lần nữa và chưa đối soát toàn quỹ giờ track.

## Kiểm thực thi

Ba file hiển thị được materialize nguyên code thành schema_contract.py, schema_server.py, schema_client.py. JSON Schema Draft2020-12/jsonschema4.26.0 qua103 ca:49 cặp giá trị × có/không field lạ và5 input không phải object. oneOf chỉ có2 ca hợp lệ, anyOf có3; payload đủ hai ID hợp lệ khớp2 nhánh, oneOf từ chối/anyOf nhận. Parent type/properties/extra vẫn được kiểm riêng.

Client/server **MCP thật qua stdio**, SDK mcp2.3.0, protocol thương lượng **2026-07-28**. Trang Tools tham chiếu trong bài là revision cố định2025-11-25; không tuyên bố kiểm toàn bộ revision đó, protocol2026 hoặc “spec mới nhất”. Scope bằng chứng là tools/list công bố schema nguyên vẹn và tools/call chạy validator server trên các ca đã ghi.

Server nhận7 request,3 hợp lệ/4 bị từ chối; business counter là1,2,2,2,2,2,3. Stderr server ghi đủ payload giả tương ứng, nên không lấy local validation ở client thay bằng chứng request tới server. Protocol callback vẫn nhận request sai; business execution không tăng. Sau input sai, request hợp lệ cuối vẫn hoạt động. Chưa có HTTP transport/auth, DB/tenant policy, model hoặc provider tool-calling.

Dependency nằm trong thư mục tạm trên Windows nên harness dùng sitecustomize cô lập để xử lý .pth/pywin32 trước import; không sửa môi trường máy hoặc code SDK. Người học dùng venv bình thường. Bằng chứng lưu stdout client, stderr server, schema/call transcript, phiên bản dependency và SHA từng file đã chạy.

Nguồn chính thức HTTP200: [JSON Schema combining](https://json-schema.org/understanding-json-schema/reference/combining), [MCP Tools2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/server/tools), [jsonschema validation](https://python-jsonschema.readthedocs.io/en/stable/validate/). Không có remote $ref/format checker trong lab; không suy provider khác đều hỗ trợ keyword như nhau.

## Một nháp chưa áp dụng

| Câu | Giữ câu nền | ID hiện tại → đề nghị | Dạng/độ khó |
|---|---|---|---|
| Agents28 | LLM27 | s_342a3ea62eac81a0 → s_1098017e98775e63 | Giữ single, difficulty2 |

[Draft09](question-kernel-replacement-drafts-09.json) hỏi số nhánh/oneOf/anyOf cho payload đủ hai ID. Không đổi stem/answer/ID của bank đang dùng. Khác Python type hint, thiếu required đơn và output text-vs-structured consistency; schema đạt chưa cấp quyền với tài nguyên.

[Map19](question-draft-assessment-map-19.md) có85 nháp, hàng mới B5 yêu cầu cả hai lesson trước agents-mcp-checkpoint; ba graph vẫn tùy chọn. Map chưa enforce chapter scope ở runtime. [Catalog10](question-kernel-draft-progress-10.json) ghi14 target kernel đã viết/dạy,24 chưa viết; không coi đây là toàn bộ việc còn lại của goal hoặc đã hết trùng ý.

## Render, ID và giới hạn

Sáu lượt article, sáu Focus, ba viewport đầu phần (schema/server/client), sáu câu nháp;10 probes qua grade/normalize thực của Worker. Đã xem ảnh mobile các phần, Focus và câu; code/bảng rộng cuộn trong khung. UI dùng API fixture chặn, **khác** kiểm MCP stdio thật nêu trên; chưa kiểm Worker HTTP/auth/D1, thiết bị thật/accessibility hoặc mọi vùng bấm. Launcher mobile vẫn có thể che feedback. Không thay sơ đồ learn.

validate/content:check đạt. Chain phase26 kiểm94 source file, giữ full payload/ID của350 câu và324 thẻ,84 nháp trước và receipt/helper cũ. Không seed/deploy; chưa nghiệm thu toàn track, vẫn chờ quyết định stem/thẻ cũ và hai blueprint ZH/Databricks.
