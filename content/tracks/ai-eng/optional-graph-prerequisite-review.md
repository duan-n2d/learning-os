# Graph tùy chọn: đường đi, property và scope RDF

Đã review rồi sửa hai bài [Cypher thực hành](library/cypher-worked-example.md) và [quyết định dùng graph](library/graph-decision.md). Giữ ID/slug, nội dung nền còn dùng được và năm truy vấn cơ bản; bổ sung phần chuẩn bị còn thiếu cho ba đề nháp graph. Không thay thẻ, câu hỏi, path hoặc learn. Graph/Cypher vẫn **tùy chọn**, không tính vào điều kiện qua bậc bắt buộc; tag `b7` của bài Cypher đã đổi thành `optional` để tránh tạo cảm giác có bậc bắt buộc thứ bảy.

| Bài | Phần sửa và ví dụ |
|---|---|
| Cypher | Hai đường S–L–T và S–R–T cho hai hàng nhưng một endpoint; DISTINCT áp cho các cột trả về, không sửa node ingest trùng. So property `p.field` với `p[$field]`; driver thật và allowlist chặn field ngoài policy trước khi gửi query. Giữ phân biệt parameter hóa với phân quyền. |
| Quyết định graph | Phân biệt property graph/RDF; hai tài liệu Turtle dùng cùng nhãn blank node không phải cùng entity. Parse riêng rồi merge khác nối thô thành một tài liệu; đối chiếu SPARQL, IRI chung và ca cố ý ép trùng BNode. Không coi số triple hay tên hiển thị là bằng chứng định danh. |

Tổng giờ đọc theo metadata: **55 phút** (Cypher 30, quyết định graph 25), tăng từ 25 phút. Dự kiến thực hành riêng **45–75 phút**, là ước lượng cho người học đã chuẩn bị môi trường, không phải số đo thời gian hoàn thành. Neo4j driver, biến môi trường và RDFLib được giới thiệu trước code cần dùng. Không thêm framework hoặc yêu cầu dịch vụ trả phí.

## Bằng chứng thực hành

[Native receipt](practice/runtime-evidence/optional-graph-prerequisite-review/native.json) chạy đúng phiên bản cuối của hai bài:

- **13 query Cypher hiển thị**, trong đó có CREATE/SET chuẩn bị dữ liệu giả, và **2 block Python**. Neo4j Community 2026.10.2, driver 6.4.1; RDFLib 7.6.0 với Turtle/SPARQL local.
- Graph ba người cho A/B/C, quản lý trực tiếp B, quản lý gián tiếp A, cạnh có nguồn và ca parameter không có kết quả. Graph hình thoi cho bag `[T,T]`, tập endpoint `[T]`, hai đường riêng. Đọc property tĩnh ra `literal-property`, dynamic `name` ra `An`.
- **12 ca biên**: parameter C, property thiếu, tên property giống chuỗi chèn lệnh vẫn là tên literal; cạnh cuối bị tắt; cạnh đầu bị tắt nhưng cạnh cuối còn hiệu lực; hai field bị allowlist từ chối trước driver; hai người cùng tên khác ID; CREATE lặp làm trùng node; đổi nhãn blank node ở nguồn riêng; cố ép BNode trùng; IRI chung.
- Hai tài liệu RDF parse riêng có hai subject; nối thô thành một tài liệu có một subject. Cả hai đều hai triple. Driver Python độc lập chạy `main()` thật, không chỉ dùng spy.
- Sau kiểm tra: **0 node, 0 constraint** trên database bài tập riêng. Chỉ xóa node mang run tag của lần kiểm. [Biên bản dừng runtime](practice/runtime-evidence/optional-graph-prerequisite-review/runtime-stop.json) xác nhận đúng Java/private home/config, process đã thoát và cổng Bolt 17687 đóng. Wrapper console trả mã 1 sau khi dừng process chủ động; không coi đó là shutdown graceful đã được kiểm.

Runtime bài tập tắt authentication và dùng Bolt loopback. Không suy đã kiểm OAuth, quyền tenant hoặc role đọc production. Neo4j có thông báo telemetry/Fleet discovery khi khởi động, nên không tuyên bố toàn tiến trình đã cách ly mạng. Không có model call, DB ứng dụng hoặc production write, GraphRAG extraction, reasoner ontology hay benchmark graph/vector thật trong lô này.

## Render và kiểm tra source

[Render receipt](practice/runtime-evidence/optional-graph-prerequisite-review/render.json): hai bài × ba viewport × light/dark = **12 presentation** của Library React thực, API fixture chỉ GET; đối chiếu toàn bộ heading và code fence, không có page error hoặc tràn ngang toàn trang, code/table cuộn hết được. Đã xem hai ảnh mobile. Lần đầu phát hiện dòng tên biến môi trường nối bằng slash tràn ngang; bản cuối tách ba biến bằng dấu phẩy và đã kiểm lại. Bằng chứng cũ được giữ trong `before-mobile-prose-fix/`, không dùng làm receipt đạt của source mới.

`npm run validate` và `npm run content:check` đạt. Node checker so 350 câu hiện hành và 29 ID đề nháp: **0 ID đổi**, chưa áp dụng đề. Teaching chain hiện có **8 transition, 18/88 source đổi và 70 source giữ nguyên** so với card first-pass; 324 ID thẻ, 350 ID câu và các ID bài giữ nguyên. Checker hiện hành: `python content/tracks/ai-eng/practice/check_teaching_review_chain.py`.

Ba chủ đề prerequisite graph nay đã có bài/ví dụ; điều đó không phải duyệt ba đề thay hoặc xác nhận assessment-map đã hoàn tất. Vẫn còn 42 target xuyên bank cần soạn đề thay, các quyết định thẻ/câu chờ duyệt và kiểm chứng capstone theo phạm vi thực. Toàn track chưa nghiệm thu, chưa được nhận là không còn trùng ý.

## Phân biệt với bản phát hành đã hoàn tất

16 bài B1–B6 đã được phát hành riêng tại `1abc8b6`/`c5ac6ed`, workflow [47399143027](https://github.com/duan-n2d/learning-os/actions/runs/47399143027) đạt, 96 ca render production và D1 đối chiếu đạt. Các cờ `seeded=false`/`deployed=false` trong receipt của từng review mô tả chính lượt review lịch sử đó. **Hai bài graph và các sửa mới trong lô hiện tại chưa commit/seed/deploy.** Không dùng bản phát hành 16 bài để gọi toàn bộ AI track đã hoàn tất.
