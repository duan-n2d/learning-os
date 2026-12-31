# Review 50 câu agents/MCP

Đã đọc đủ stem, lựa chọn, đáp án và lời giải của 50 câu. Sửa 50 lời giải;
trộn lựa chọn và cập nhật answer tương ứng, giữ nghĩa đáp án đúng, stem/type/difficulty,
thứ tự câu và ID. 49 câu single có vị trí đúng 13/12/12/12, một câu multi giữ đủ ba ý đúng.
Việc cân vị trí không phải hiệu chỉnh độ khó hay chứng minh hết trùng ý.

Lô này đưa số câu đã review lên 270/350, còn 80 câu llmops/graph.
Lũy kế các lô có 1.927 ca chấm worker và 810 lượt hiển thị; đây là tổng các receipt
riêng theo nguồn từng lô, không phải một lượt chạy liên tục 270 câu.
Chưa nghiệm thu toàn track. Không seed/deploy lô này; bản phát hành 34 câu đã hoàn tất
ở `ba65249` là phạm vi riêng.

## Sửa kiến thức và giới hạn

- Q1–4: phân biệt custom tool do app thực thi với server tool của provider;
  tên block/ID/trường lỗi của Claude không phải wire format MCP. Forced tool choice
  phụ thuộc model/cấu hình và không bảo đảm thực thi hay chất lượng trích xuất.
- Q9–14, Q21/Q50: đối chiếu revision MCP `2026-07-28` đúng với SDK2.3.0 thực chạy.
  Revision này dùng metadata từng request, không có initialize handshake như revision legacy.
  Quan hệ client/server 1:1 là kiến trúc logic; host/server vẫn phải cưỡng chế quyền.
- Q13: issuer ở dịch vụ khác có thể hợp lệ; audience dành đúng resource và cấm
  pass-through token nhận từ client mới là điểm quyết định. Tách xác thực/ủy quyền
  khỏi việc transport là HTTP hay stdio.
- Q25/Q30/Q33/Q37/Q44/Q48: timeout/crash có thể để effect chưa chắc;
  checkpoint sau effect, atomic rename và prompt role không tự tạo exactly-once.
  Phân biệt transaction cùng DB với side effect ở dịch vụ ngoài.
- Q16/Q32/Q39: cap rows, bytes, thời gian và continuation có quyền;
  LIMIT không tự chặn chi phí quét/tổng hợp. Q34/Q49 cần quota toàn task trước dispatch.
- Q18/Q35/Q38/Q41/Q43/Q46/Q47: kiểm quyền ở từng call/handoff/resume,
  approval gắn hành động cụ thể; memory và nội dung search không cấp quyền.
  Output đúng vẫn fail nếu đọc PII ngoài phạm vi.
- Q36/Q40: không loại task budget/timeout khỏi mẫu số; báo riêng chất lượng có điều kiện,
  chi phí, latency và độ bất định của cải thiện nhỏ.

## Nhận xét từng câu

| Câu | Nhận xét | Trường thay đổi |
|---|---|---|
| Q1 | Tool tự định nghĩa do app thực thi; tên block là hợp đồng provider, không phải quyền tự có của model. | options, answer, explanation |
| Q2 | Ghép kết quả theo ID, không theo thứ tự hoàn tất; phân biệt ID của provider với JSON-RPC MCP. | options, explanation |
| Q3 | Validate ngày trước chạy; trả lỗi có cấu trúc và giới hạn tự sửa, phân biệt is_error/isError. | options, answer, explanation |
| Q4 | Forced tool choice phụ thuộc model/cấu hình; thiếu điều kiện trong stem được ghi đề xuất riêng. | options, answer, explanation |
| Q5 | Trần vòng, deadline và phát hiện lặp nằm ở backend; polling hợp lệ cần hợp đồng riêng. | options, answer, explanation |
| Q6 | Workflow ba bước là baseline để đo, không khẳng định nhiều agent luôn chỉ tăng chi phí. | options, explanation |
| Q7 | Tóm tắt có mất mát; state bền giữ dữ kiện, nguồn và quyền hiện hành. | options, answer, explanation |
| Q8 | Phân biệt memory poisoning với cache/context; kiểm provenance trước kết luận nguyên nhân. | options, explanation |
| Q9 | Quan hệ client/server 1:1 theo kiến trúc logic; host vẫn phải thực thi ranh giới quyền. | explanation |
| Q10 | Resource theo URI phù hợp dữ liệu ngữ cảnh; tool cũng có thể chỉ đọc, không phân loại bằng ghi/đọc. | options, answer, explanation |
| Q11 | stdio dùng framing newline cho thông điệp MCP; stderr không phải nơi ghi secret. | options, answer, explanation |
| Q12 | Streamable HTTP phục vụ từ xa; không suy tự có auth/TLS chỉ vì chọn transport. | options, answer, explanation |
| Q13 | Issuer khác không tự sai; audience và cấm pass-through mới là điểm chính, stem cần làm rõ riêng. | options, answer, explanation |
| Q14 | Origin sai bị từ chối, bind localhost và auth; không diễn giải localhost là sandbox hoàn chỉnh. | options, explanation |
| Q15 | Quyền DB và validation thực thi; SELECT/UDF vẫn cần giới hạn, hint không cấp quyền. | explanation |
| Q16 | Giới hạn rows/bytes/time và phân trang có quyền/snapshot; LIMIT không tự chặn chi phí query. | options, answer, explanation |
| Q17 | Indirect injection đi qua nội dung không tin cậy, không phải chỉ SQL string. | options, answer, explanation |
| Q18 | Least privilege, phê duyệt gắn thao tác và sandbox giảm hậu quả; không cất secret trong prompt. | options, answer, explanation |
| Q19 | Tác vụ phụ thuộc chặt có chi phí phối hợp; so baseline, không kết luận cấm multi-agent mọi trường hợp. | options, answer, explanation |
| Q20 | Handoff chuyển điều phối hội thoại; tên mẫu tùy hệ thống, không tự chuyển quyền truy cập. | options, explanation |
| Q21 | Tương thích theo phiên bản thực thi; 2026-07-28 không có initialize handshake như đời cũ. | options, answer, explanation |
| Q22 | Backend xác thực principal và scope cho từng lần chạy, không tin model tự khai quyền. | options, explanation |
| Q23 | Điều kiện dừng trả trạng thái rõ, không đồng nghĩa task thành công hoặc tool an toàn. | options, explanation |
| Q24 | Gần trùng Q6 về chọn workflow trước agent; ghi ứng viên thay, chưa đổi stem. | options, answer, explanation |
| Q25 | Timeout có thể sau side effect; retry có deadline, phân loại lỗi và idempotency/reconciliation. | options, answer, explanation |
| Q26 | State ngoài context cần storage bền, version và khôi phục; dictionary trong RAM chưa đủ. | options, explanation |
| Q27 | Not-found là kết quả nghiệp vụ theo hợp đồng; không lộ tồn tại tài nguyên tenant khác. | options, answer, explanation |
| Q28 | Schema khai báo không thay runtime validation; kiểm cả input và quyền phía thực thi. | options, answer, explanation |
| Q29 | Mô tả công cụ và eval chọn tool giúp phân biệt, không là policy có thể cưỡng chế. | options, explanation |
| Q30 | Crash sau effect trước checkpoint có trạng thái chưa chắc; khử lặp/đối soát, không hứa exactly-once. | options, answer, explanation |
| Q31 | So toàn bộ tập task, cost/latency/handoff và phạm vi truy cập, không đếm vai trò. | options, explanation |
| Q32 | Gần trùng Q16 về tool output lớn; summary phải giữ nguồn/truncated/continuation. | options, answer, explanation |
| Q33 | Unique idempotency key/cập nhật nguyên tử để tránh race; lock một process không đại diện phân tán. | options, answer, explanation |
| Q34 | Ngân sách toàn task cần atomic reservation trước parallel, gồm agent con và retry. | options, answer, explanation |
| Q35 | Phê duyệt từ luồng tin cậy gắn principal/action/version/expiry; câu model viết không đủ. | options, explanation |
| Q36 | Mẫu số gồm task timeout/budget failure; được báo thêm conditional quality riêng. | options, explanation |
| Q37 | Version state và quy tắc replay/đối soát; revalidate quyền khi resume. | options, answer, explanation |
| Q38 | Thiếu tenant khi handoff phải fail closed; không dùng tenant do model đoán. | options, explanation |
| Q39 | Server bắt buộc cap dù thiếu limit, và cap số byte/thời gian bên cạnh rows. | options, answer, explanation |
| Q40 | Giữ baseline đáp ứng SLA/cost; 1 điểm phần trăm chưa chứng minh ý nghĩa thống kê. | options, answer, explanation |
| Q41 | Memory không cấp quyền; scope theo người dùng/tenant và kiểm quyền hiện hành. | options, answer, explanation |
| Q42 | Typed status phải được kiểm theo evidence đầu ra, không để lời kể thành công đè lỗi. | options, answer, explanation |
| Q43 | Retry/self-repair không được nới policy; mọi lần gọi phải qua validation/quyền. | options, answer, explanation |
| Q44 | CAS version/transaction hoặc lock đúng phạm vi; xử lý conflict rồi retry có giới hạn. | options, answer, explanation |
| Q45 | Thử lỗi 429 với backoff/deadline/attempt budget; không gọi mock là provider thật. | options, answer, explanation |
| Q46 | Task output đúng vẫn fail nếu truy cập PII ngoài mục đích; nghiệm thu hành động lẫn đầu ra. | options, answer, explanation |
| Q47 | Ẩn tên tool không đủ; kiểm quyền ở backend dù có request trực tiếp. | options, answer, explanation |
| Q48 | Done chỉ sau xác nhận đầu ra bền; reference có mô phỏng crash, không kiểm power-loss. | options, answer, explanation |
| Q49 | Đếm từng thực thi tool trong batch, phân biệt số round-trip provider và chi phí thực. | options, answer, explanation |
| Q50 | Contract test trước nâng version; gần Q21, giữ case trước/sau nâng cấp riêng chờ quyết định. | options, answer, explanation |

## Kiểm chứng thực hành

[Native references](practice/runtime-evidence/agents-question-review/native-references.json)
ghi nguồn và hash helper, không gọi provider/LLM, không sửa DB dự án:

1. Chạy lại [client/server MCP thật](practice/check_mcp_real.py) qua subprocess stdio
   và Streamable HTTP loopback: 13 ca mỗi transport, revision2026-07-28.
   Có list/call/resource/prompt, validate input, đọc tenant được phép, từ chối tenant khác và SQL write.
   Không kiểm OAuth issuer thật, internet deployment hay toàn bộ chuẩn giao thức.
2. Chạy nguyên `Implementation.agent` bằng bound replay: 20 ca đạt.
   Phục hồi trong bài là nạp lại state ở ranh giới mô phỏng, không kill process/power-loss
   và không đo chất lượng model. Kết quả tại [bound-agent-replay](practice/runtime-evidence/agents-question-review/bound-agent-replay.json).
3. SQLite file WAL thật, nhiều connection/thread: 10 bên tranh quota6 chỉ reserve được6;
   16 lần cùng key/body chỉ tạo một effect, body đổi bị từ chối.
   Hai stale snapshot làm mất cập nhật ở bản ngây thơ; CAS từ chối writer cũ, reload/merge giữ A và B.
4. Negative control effect/checkpoint tạo hai effect khi retry ngây thơ;
   rollback rồi retry cùng transaction cho một effect.
   Done ghi trước output tạo thành công giả; transaction output+done giữ pending khi abort.
   Đây là fixture cùng SQLite, không bảo đảm transaction xuyên dịch vụ hoặc fsync file.
5. Ghép kết quả hoàn tất ngược thứ tự theo ID cho đúng đơn; ghép theo vị trí cho sai.
   Ví dụ approval binding, deadline và mẫu số là kiểm cục bộ, không chữ ký OAuth/UI approval thật.

### Quan sát SDK cần giữ trong báo cáo

SDK/server đang dùng trả unknown tool thành tool result `is_error=true` ở cả hai transport.
Spec phân loại unknown tool là JSON-RPC protocol error. Vì vậy 26 ca trên chứng minh
hành vi success/error và ranh giới của fixture, **không phải chứng nhận tuân thủ toàn bộ MCP**.
Đề xuất kỹ thuật riêng: thêm kiểm raw wire cho unknown-tool và điều chỉnh fixture hoặc adapter
để kiểm đúng loại lỗi theo revision; chưa sửa SDK, server hoặc app trong lô này.

## ID và các quyết định còn mở

Hai đề xuất stem có full nội dung cũ/mới và old→new tại
[pending-stems.json](practice/runtime-evidence/agents-question-review/pending-stems.json).
Chưa áp dụng vì yêu cầu giữ ID gốc:

| Câu | Vấn đề | ID cũ → ID nếu duyệt |
|---|---|---|
| Q4 | Thiếu điều kiện model/cấu hình hỗ trợ ép tool; bổ sung điều kiện cụ thể. | `s_45fd3455da76d002` → `s_b483f2eda3bcb258` |
| Q13 | 'Dịch vụ khác cấp' mơ hồ issuer/audience; nêu rõ sai audience và pass-through. | `s_9bb93ece48580302` → `s_6fcc2951bf96f6c1` |

Bốn ứng viên trùng ý trong bank: Q6/Q24 workflow, Q16/Q32 output lớn,
Q5/Q23 dừng vòng, Q21/Q50 tương thích phiên bản. Giữ câu thứ nhất, đề xuất thay câu thứ hai
sau khi quyết định năng lực mới. Không tự xóa hoặc đổi stem.
[Bảng ID và lý do](practice/runtime-evidence/agents-question-review/semantic-candidates.json).
Lũy kế có 22 nhóm ứng viên đã ghi; chưa rà xong trùng ý xuyên toàn bộ bank.
Q17/Q47 còn giao nhau với các ca injection RAG/safety, sẽ đối chiếu xuyên bank sau phần còn lại.
23 thẻ trong card-migration-map và các quyết định cũ khác vẫn giữ nguyên.

## Worker và giao diện

[Worker grading](practice/runtime-evidence/agents-question-review/worker-grading.json):
359 ca chạy thân hàm grade/normalize thực, không gọi AI hoặc ghi D1.
[UI/checks](practice/runtime-evidence/agents-question-review/check.json):
50 câu × desktop/mobile/dark =150 lượt, text/answer/feedback khớp fixture,
không tràn trang hoặc lỗi JavaScript. Validate và content:check exit0.
So đủ350 ID, không đổi; 87 nguồn giảng khác giữ hash.

## Nguồn sơ cấp đã đối chiếu

- [MCP architecture2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/architecture)
- [MCP versioning2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning)
- [stdio](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio),
  [Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http)
- [MCP authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization),
  [tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)
- [Claude tool choice](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools),
  [tool result/error](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls)

Đã đọc web các trang trên; không suy readability thành native HTTP200.
Không gắn tên model hoặc giới hạn phiên bản cụ thể thành quy tắc vĩnh viễn trong câu hỏi.
