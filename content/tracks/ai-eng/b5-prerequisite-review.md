# B5: cancellation và hợp đồng MCP có transport thật

Cập nhật tiếp theo: [B6 trace/cache/eval đã bổ sung](b6-prerequisite-review.md). Các số12/76
và trạng thái ops chưa rà dưới đây là thời điểm B5; receipt giữ nguyên, teaching chain hiện nối B6.

Đã bổ sung hai bài B5 trong phạm vi Python/SDK mỏng đã duyệt. Không sửa bank/deck/path, sơ đồ, stem/front hoặc ID. Bốn đề nháp agents Q24/Q32/Q23/Q50 vẫn ngoài ngân hàng câu hỏi; lượt này không duyệt đề, migration hoặc assessment-map.

| Bài | Bổ sung |
|---|---|
| [Vòng tool](library/tool-loop-worked-example.md) | Timeline cancel_requested/cleanup/terminal bằng asyncio Event; task kết thúc cancelled vẫn không chứng minh rollback side effect; đối soát và pending/unknown |
| [MCP và agents](library/mcp-and-agents-cheatsheet.md) | Bộ ba file dùng chung Count schema; hai kết nối stdio cùng tool/display name nhưng khác host key; kiểm structured/text JSON; notification không có JSON-RPC response và request có ID; metadata/version/transport được phân biệt rõ |

Không đưa An toàn & đạo đức vào multi-agent: phần an toàn ở đây vẫn dẫn chương riêng B4. Không thêm framework orchestration hoặc buộc dựng multi-agent để qua mốc. Model/LLM không được gọi trong các fixture này.

## Python và MCP stdio thật

[Native receipt](practice/runtime-evidence/b5-prerequisite-review/native.json) ghi **năm block Python**, **tám ca biên**, **hai kết nối client/server stdio thật**:

- Chạy vòng tool gốc và cancel demo nguyên từ Markdown. Event giữ thứ tự cancel_requested → cleanup_started → late_effect → terminal_cancelled. Trong cleanup task chưa done/cancelled; khi terminal tác động giả vẫn còn. Đây là asyncio thực, effect là list giả, không phải thao tác ghi dịch vụ ngoài.
- Loop chặn send_http trước execute; nhánh lặp tiêu đủ sáu attempt rồi budget.
- Ba file contract/server/client được trích nguyên nội dung code block vào `course-files/`, với newline theo file trên máy. Count dùng chung, không viết một bản code khác chỉ để test. Server demo luôn trả count3 của fixture, không đếm dữ liệu thật.
- Hai SDK Client mở stdio thật, tools/list có outputSchema count kiểu integer/required/không extra; tools/call trả structured count3 và text JSON count3. SDK2.3.0, Pydantic2.14.4, protocol hai kết nối đều **2026-07-28**.
- Hai catalog key configured-A/count_tickets và configured-B/count_tickets khác nhau trong khi tool name và display name trùng. Identity cấu hình này không chứng minh remote identity/authorization hay server đáng tin.
- Local mutation của result bị từ chối khi text count4 khác structured3, isError=true, nhiều text block, structured string/bool hoặc thiếu count. Server không gửi response tampered qua transport; các ca đó là kiểm contract local, không nhận SDK tự chặn mọi result lỗi.

Native helper dùng venv riêng trỏ tới bộ test dependencies đã có. Lượt đầu chỉ đặt PYTHONPATH ở parent không đủ cho stdio child của SDK này; server con không import được mcp. Đã giữ logs/helper ở `private-deps-attempt/`, chuyển client sang venv riêng như hướng dẫn bài. Không sửa ba file giảng để phụ thuộc đường dẫn tạm hoặc truyền toàn environment vào StdioServerParameters, và không thêm dependency vào app.

## HTTP wire: ba kết quả khác nhau

Chạy chính server object từ file giảng qua Streamable HTTP trên loopback, thêm metadata/header bắt buộc theo phiên bản. Đây không phải gửi nguyên hai frame JSON-RPC minh họa thiếu metadata trong bài rồi nhận chúng là MCP hoàn chỉnh.

| Message thực tế | HTTP quan sát | Body/ý nghĩa |
|---|---:|---|
| notifications/course_probe, không id, method không đăng ký |202|Rỗng, không JSON-RPC result/error; không chứng minh nghiệp vụ thành công|
| ping, id=course-ping |404|JSON-RPC error -32601 cùng ID; SDK/server cấu hình này không hỗ trợ method|
| tools/list, id=course-list |200|JSON-RPC result cùng ID, có tool count_tickets/outputSchema thực|

Lượt đầu helper giả định ping thành công và đã dừng khi thấy error; logs/helper giữ ở `unsupported-ping-attempt/`. Sau đó giữ ping làm negative control, thêm method hỗ trợ tools/list làm positive control. Không đổi spec hoặc sửa bài thành “mọi ping đều lỗi”; đây là quan sát SDK/server/version đã chọn, không đánh giá toàn bộ protocol conformance.

Một guard shutdown ban đầu bắt cổng chưa đóng ngay sau khi launcher Windows kết thúc; đã giữ helper/log ở `port-shutdown-attempt/`. Quan sát sau đó không còn course server process; không nhận guard đó là receipt đạt. Helper cuối chạy HTTP bằng base interpreter không qua launcher venv, chờ process kết thúc và quan sát cổng đóng có giới hạn, rồi kiểm không còn process course server. [Owned runtime](practice/runtime-evidence/b5-prerequisite-review/owned-http-runtime.json) ghi PID/port riêng. Không dừng Vite4182 hay process ứng dụng khác.

Không kiểm OAuth, remote authorization, mọi loại MCP message, cancellation MCP qua transport hoặc rollback ngoài hệ. Cơ chế hủy ở spec được dẫn để phân biệt transport; bằng chứng cancel mới chỉ là local asyncio. Không gọi graph/Cypher trong lô này.

## Render và checks

[Render receipt](practice/runtime-evidence/b5-prerequisite-review/render.json): hai bài × ba viewport (390×844,844×390,1440×1000) × light/dark = **12 presentation**. Đã xem hai ảnh mobile; code dài cuộn ngang. Renderer v3 kiểm cả fence không nhãn của vòng lặp, Python và JSON; v1/v2 giữ nguyên cho các receipt cũ. Đối chiếu đủ heading, mọi code block nguyên văn, không overflow toàn trang và không trùng heading. Chưa kiểm thiết bị thật/công nghệ hỗ trợ hoặc hit-test mọi control.

API Library chỉ GET qua fixture; không ghi D1/DB app hoặc gọi model. `npm run validate` và `npm run content:check` đạt; Node so350 object câu/29 ID đề xuất,0 ID hiện hành đổi. Không chạy build/typecheck vì không sửa code app.

## Trước checkpoint, thời lượng và trạng thái

Hai bài được path dẫn trước `agents-mcp-checkpoint`. Khi duyệt Q24/Q32/Q23/Q50 vẫn phải chốt assessment-map/thứ tự bài, so semantic và kiểm worker/UI của đề mới. Không cập nhật checkpoint bằng ID chưa duyệt.

Giờ đọc dự kiến: vòng tool15→25 phút, MCP8→35 phút, tổng60 phút, tăng37 phút. Chia MCP thành phiên contract/schema, server/client/namespace và notification/transport; không ép toàn bài trong một lesson25 phút. Ước lượng thực hành riêng:15 phút cancellation,30 phút ba file stdio,15 phút đọc trace/wire; chưa đo thời gian người học hoặc tự cộng vào blueprint có thể chồng hoạt động.

[Transition B5](practice/runtime-evidence/b5-prerequisite-review/transition.json) nối B4 an toàn; [teaching chain](practice/runtime-evidence/teaching-review-chain.json) hiện6 transition. So với card first-pass,12/88 source bài học đổi,76 nguồn còn nguyên byte. 324 ID thẻ/350 ID câu, đường dẫn/ID bài và mọi nháp giữ nguyên; receipt cũ không viết lại.

```sh
python content/tracks/ai-eng/practice/check_teaching_review_chain.py
node content/tracks/ai-eng/practice/check_question_draft_ids.mjs
```

Chưa seed, commit hoặc deploy lô B5. Prerequisite ops/graph, audit semantic xuyên bank, quyết định23 thẻ và nghiệm thu toàn track vẫn còn. Nguồn đã đối chiếu: [Python Task.cancel](https://docs.python.org/3/library/asyncio-task.html#asyncio.Task.cancel), [MCP Tools2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), [MCP cancellation2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/cancellation), [JSON-RPC2.0](https://www.jsonrpc.org/specification#notification).
