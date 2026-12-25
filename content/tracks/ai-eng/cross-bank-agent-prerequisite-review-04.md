# B5: bổ sung phần chuẩn bị cho năm nháp agent/MCP lô04

Sửa ba bài hiện có: [tool loop](library/tool-loop-worked-example.md), [MCP cheatsheet](library/mcp-and-agents-cheatsheet.md) và [workflow recovery](library/workflow-recovery.md). Không thêm bài mới hoặc đổi ID. Sáu block Python mới gồm byte budget, I/O scheduler, hai file MCP pagination, ledger payload conflict và fencing. Năm block Python cũ giữ nguyên; không chạy lại toàn bộ chúng trong lô này.

[Native receipt](practice/runtime-evidence/cross-bank-agent-prerequisite-review-04/native.json) ghi **40 ca biên**, **năm lượt chuyển fixture đề nháp sang hàm trong bài**, Python/SDK/SQLite versions và SHA code. Đã chạy cặp MCP server/client trong chính bài bằng stdio thật, khác với việc chỉ chạy oracle tự viết cho đề.

## Từng phần sửa

| Bài/section | Thiếu trước lô này | Bổ sung và ví dụ |
|---|---|---|
| Tool loop: Output budget tính sau serialization | Có cap rows/bytes nhưng chưa có phép tính body và prefix | Serialize JSON UTF-8, giữ row trọn vẹn, tính cả empty envelope; ví dụ chữ Hán và budget20 khác fixture đề chữã/budget18 |
| Tool loop: SDK đồng bộ có thể chặn event loop | Có cancel/cleanup nhưng chưa dạy sync I/O trì hoãn callback | Marker io_begin/io_end/loop_tick, watchdog thread, so gọi trực tiếp với await to_thread; không đo tốc độ hoặc kiểm hủy thread |
| MCP: Pagination qua trang rỗng | Client trước chỉ list một lần | Hai file chạy thật: read_alpha →trang rỗng →read_beta, cursor opaque-A/B; có cap/cycle/None policy |
| Workflow: Cùng key nhưng payload khác | Có khuyên không đổi args nhận cache cũ nhưng chưa có ledger runnable | Transaction effect+ledger, schema và canonical payload, replay/conflict/rollback; ví dụ skuB/qty2 khác đề skuA/qty1 |
| Workflow: Owner mới chưa ghi | Có state/CAS tổng quát nhưng chưa phân biệt authority epoch với last-written fence | Hai SQLite connection, lease11→12 khi row vẫn11, chặn stale trước owner mới ghi; đề dùng7→8 |

Không nhân bản cả bài DE hoặc dạy framework agent. SQLite transaction đã có ở B4; map yêu cầu `sql-preparation` trước hai chủ đề state mới. Không xem gate body/schema là authorization, hoặc token ownership là credential tự cấp quyền.

## Thực hành đã kiểm

Block byte budget chạy serializer/decoder thật. Kiểm budget vừa đúng, dưới empty envelope, input bool/âm và list sai type, Unicode ba/bốn byte, combining mark, quote/newline. Body ví dụ có cost16/21 byte; code của bài nhận fixture đề và tính đúng prefix11/15/19. Wrapper nội bộ có truncated; nếu đưa metadata đó vào wire thật phải tính lại cả response, không lấy body budget thay toàn message hoặc token budget. Đây là oracle list nhỏ trong memory, không chặn đọc nguồn quá lớn.

Block scheduler dùng Event/Lock và thread thật. Gọi trực tiếp cho io_begin/io_end/loop_tick; offload chỉ cam kết tick trước io_end, không ép thứ tự tick với io_begin. Watchdog có timeout để test không treo; native không dùng số mili giây đó làm assertion performance. Đã lặp ba lịch ngoài lần chạy block và chuyển marker sang fixture đề. Guard thread được join; chưa kiểm hủy một worker đang làm external side effect.

Hai file MCP của bài chạy bằng SDK2.3.0/Python3.14.6, protocol thương lượng2026-07-28. Log stdout client và stderr server xác nhận ba request/ba cursor và hai tool tên giả. Server chỉ quảng bá catalog, chưa gọi tool hoặc kiểm OAuth. Fetch fixture local kiểm thêm one-page, empty-final, token rỗng, cycle, cap và type sai. Lượt chuyển fixture đề pagination dùng chính hàm collector của bài với typed fetch local; tách rõ việc đó với lượt stdio thật dùng read_alpha/read_beta. Không nhận đã kiểm conformance toàn bộ phiên bản giao thức.

Ledger SQLite kiểm replay khi chỉ đổi thứ tự object key, conflict khi qty đổi, namespace tenant tách biệt; lỗi tiêm sau insert effect trước ledger phải rollback, retry sau đó tạo một effect. Fencing kiểm row-only guard sẽ nhận stale token, trong khi conditional UPDATE theo epoch hiện hành từ chối ngay trước owner mới ghi. Kiểm token bool/text/zero, future token và handoff tiếp theo. File SQL tạm đóng hai connection trước dọn, không dùng DB ứng dụng. Không kiểm exactly-once hoặc lease phân tán, clock/network partition, mọi race hoặc dịch vụ ngoài SQLite.

## Render, prerequisite và ID

[Render receipt](practice/runtime-evidence/cross-bank-agent-prerequisite-review-04/render.json): **18 presentation Library**, ba viewport/hai theme/ba bài; headings/code khớp, không page error hoặc overflow ngang toàn trang, code/table cuộn tới cuối. Đã xem ba ảnh mobile light. Chỉ kiểm text/code trong viewport emulation với GET fixture; chưa kiểm mọi hit target, sticky-overlay, thiết bị thật hoặc AT. Không có sơ đồ mới trong lô này.

[Map05](question-draft-assessment-map-05.md) thêm năm hàng vào map47 trước đó, thành52 proposal;3 hàng graph vẫn tùy chọn. Pagination sau `agent-mcp`/`mcp-contract-tests` trước `agents-mcp-checkpoint`; byte/scheduler và state sau phần chuẩn bị liên quan trước `workflow-reliability-checkpoint`. App vẫn chưa cưỡng chế chapter filter, không phải map toàn350 câu hiện hành. Giữ nguyên các map04/receipt cũ.

350 ID câu,324 ID thẻ và các ID bài giữ nguyên;52 proposed ID chưa áp dụng. Grading/UI của năm đề dùng lại50 probe/30 presentation đã đóng băng ở lô04, vì draft/Worker/Exam UI không đổi; SHA được kiểm trước tái dùng, không nhận là đã chạy Worker HTTP/auth/D1. [Catalog08](question-cross-bank-draft-progress-08.json) ghi23/42 target thêm đã có đề và chủ đề chuẩn bị được dạy; còn19 chưa có đề đầy đủ. Chưa nghiệm thu semantic toàn bank; quota dự kiến vẫn thiếu3 khó agent,1 khó RAG và2 khó SQL nếu giữ mục tiêu cũ.

## Thời lượng và phát hành

Reading metadata ba bài từ25+35+10=70 lên55+60+65=180 phút, tăng110 phút. Bài dài chia hai hoặc ba lượt đọc, không hứa hoàn thành trong một lesson25 phút. Practice tách riêng: tool loop30–50 phút, MCP20–35 phút, workflow45–75 phút; tổng95–160 phút là ước lượng, chưa đo người học. Chưa nhận bảng giờ B5/66 lesson đã khớp sau các bổ sung và quyết định đề/thẻ còn lại.

Ba bản sửa mới chưa commit/seed/deploy và không nằm trong release `644a097`. Không áp dụng đề nháp hoặc đổi stem hiện hành. Bằng chứng nối bằng teaching transition mới; giữ nguyên before copies, code/receipt và guard cũ.
