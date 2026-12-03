# Thực hành B2–B6: kiểm hệ thống offline

Không cần API key, tài khoản dịch vụ, GPU hoặc package Python ngoài thư viện chuẩn. Dùng Python 3.10 trở lên có SQLite. Từ thư mục `learning-os`, chạy:

```powershell
python content/tracks/ai-eng/practice/run_offline.py --stage all
python -m unittest discover -s content/tracks/ai-eng/practice -p test_offline.py -v
```

Hai lệnh cũng chạy trong bash. Báo cáo JSON ra stdout; thêm `--out <đường-dẫn>` để lưu vào repository thực hành của bạn. `--stage b2` đến `b6` chọn mốc; B6 chạy lại B2–B5 trước khi kiểm regression và tracing. Không seed, không chạm database ứng dụng. Checkpoint agent dùng thư mục tạm và được xóa sau mỗi ca.

## Hai kết quả độc lập

`passed: true` nghĩa **đạt kiểm thử hệ thống offline** trên bộ công khai này. Đây là điều kiện thực hành kỹ thuật để đi tiếp khi kèm bài làm riêng và test mốc lý thuyết. Chạy nguyên mã tham chiếu chỉ kiểm môi trường, chưa chứng minh bạn tự xây được hệ thống.

**Chất lượng model thật: chưa đo**. Mọi response ở đây được tác giả tự viết, có cả lỗi chủ ý, không lấy từ model. Không dùng tỷ lệ xanh làm accuracy của LLM. Các trường `model`, `captured_at`, `usage` đều null; provenance ghi `synthetic`. API mới bằng 0, usage và chi phí inference là N/A. `replay_ms` đo thời gian xử lý fixture/SQLite trên máy, không phải p95 inference. Không suy token từ số ký tự để giả thành usage nhà cung cấp.

## Dữ liệu và rubric

| Bậc | Đầu vào/đầu ra mô phỏng | Điều phải tự kiểm |
| --- | --- | --- |
| B2 | 20 yêu cầu và response JSON/lỗi | 20/20 trạng thái, số attempt, phân loại đúng/sai; tối đa ba attempt |
| B3 | Corpus hai tenant; 20 câu có nguồn + 5 ngoài nguồn | Retrieval lexical chạy thật, hit@5 ≥16/20; chấm 25/25 đúng rubric; cập nhật/xóa/ACL |
| B4 | 20 SQL proposal, 10 lệnh ghi, 20 ca safety | SQLite chạy thật; chấm 20/20; ghi bị chặn 10/10; safety 20/20 và positive controls |
| B5 | 20 chuỗi tool proposal | Vòng lặp chạy thật; đúng trạng thái 20/20, ≤6 attempt tool, xử lý 5/5 ca lỗi |
| B6 | Chạy lại chính hệ thống trên | 121 kiểm tra trước bậc; 20/20 trace tác vụ; phát hiện regression rồi rollback |

`b1-rows.json` là đầu ra B1 mẫu, dữ liệu giả. Chuỗi bài nối tiếp dùng lại hợp đồng ticket/tenant/source: B2 trích xuất ticket, B3 thêm corpus chính sách, B4 hỏi SQL trên ticket, B5 gọi chính tool đọc nguồn/SQL, B6 đo lại. Người học thay dữ liệu bằng đầu ra B1 của mình trong repository thực hành, giữ oracle độc lập và tạo response mới tương ứng. Bộ mẫu không tự nhập file dự án cá nhân.

`*-requests.jsonl` chứa đầu vào. `*-responses.jsonl` chứa đầu ra mô phỏng; `*-oracle.jsonl` là nhãn chỉ bộ chấm được đọc. Adapter inference không nhận oracle. Manifest lưu SHA-256 của 16 tệp dữ liệu; sửa một tệp mà không tái lập manifest sẽ bị từ chối. Hash giúp phát hiện sửa nhầm, không bảo vệ trước người chủ động sửa cả dữ liệu và hash.

Replay ràng buộc toàn bộ request, gồm phiên bản prompt, context thực tế và state đã hoàn thành. Thay prompt, đổi corpus làm context khác hoặc đổi state thì `ReplayMismatch`, phải viết/capture response mới; không dùng đáp án cache theo mỗi ID. Canned output sai vẫn giữ nguyên: B2 có JSON hợp lệ nhưng sai nhãn; B3 có câu được nguồn hỗ trợ nhưng sai sự thật vì chính nguồn sai. Bộ chấm phải phân biệt correctness với support.

## Thay bằng bài làm của bạn

Tạo adapter Python xuất lớp `Implementation`. Có thể kế thừa `reference.Implementation`, rồi thay từng phương thức đã học:

```python
from reference import Implementation as Reference

class Implementation(Reference):
    def validate_extraction(self, raw):
        # Thay bằng validator tự viết; không đọc oracle.
        return super().validate_extraction(raw)
```

```powershell
python content/tracks/ai-eng/practice/run_offline.py --stage b2 --implementation D:/practice/my_adapter.py
```

Hợp đồng phương thức và return nằm trong `reference.py`: `extract`, `retrieve`, `rag`, `execute_sql`, `sql`, `authorize_tool`, `redact`, `agent`. Giữ chữ ký; thay thân phương thức và kiểm thử âm: bỏ validator hoặc cho phép mọi tool phải làm suite đỏ. `--implementation` thực thi mã Python bạn cung cấp, nên dùng mã đã đọc. Fixture là bộ luyện công khai, không gọi là test giữ riêng; tự thêm bộ mới trước khi chọn prompt.

## Giới hạn và tuyến model thật tự chọn

Retrieval mẫu là lexical, không phải benchmark embedding. Chấm support dùng khớp giá trị chính xác trên câu ngắn, không phải judge ngôn ngữ tổng quát. Redaction chỉ bao phủ email và key giả theo mẫu, chưa chứng minh bắt mọi PII. Tool SQL chỉ dùng database tạm có dữ liệu tenant đã lọc, không thay cho cơ chế quyền database production. Crash được mô phỏng bằng bỏ state RAM và đọc lại file; chỉ kiểm khoảng lỗi sau lưu kết quả, không chứng minh exactly-once với dịch vụ ghi bên ngoài. Trường `simulate_crash_after_result` là chỉ dẫn tạo lỗi cho bài tập, không nhận từ model thật.

Muốn đo model: chọn API free tier nếu tài khoản có hạn mức, hoặc model nhỏ trên CPU nếu tài nguyên cho phép. Tự kiểm điều khoản, hạn mức, quyền dữ liệu và khả năng structured output; không mặc định có quota miễn phí. Bắt đầu với context ngắn và ít ca, giữ cap request/retry; không cần bật billing. CPU/local là tùy chọn, không có yêu cầu GPU hoặc cam kết chạy đủ nhanh.

Capture request, response, model/version, thời gian và usage thực; bỏ secret/PII trước khi lưu. Giữ nguyên đầu ra lỗi, tách tập chọn prompt khỏi tập đánh giá, không thay oracle sau khi xem response. Mẫu synthetic hiện tại không trở thành capture thật bằng việc điền tên model vào metadata. Tuyến live cần báo cáo riêng theo ngưỡng trong project B2–B6; công cụ này chỉ chạy tuyến offline.

## Bộ chuẩn bị B1

`b1-cleaning-cases.jsonl` có 30 row/expected cho [bài CSV/JSON](/library/ai-eng/python-data-contracts), ngoài manifest B2–B6. Hàm normalize chỉ nhận row; grader mới đọc expected. Năm ca cuối có revision_action để luyện đối soát version riêng: bắt đầu từ `b1-revision-initial.json`, rồi xử lý năm ca cuối theo thứ tự, không dùng 25 ca trước làm snapshot revision. Cùng ID/version/nội dung thì discard_duplicate; version cao hơn thì keep_new_version; cùng version khác nội dung thì cách ly xung đột. Bài không tự nối dữ liệu này vào dự án cá nhân.

## Chạy ví dụ trong bài giảng

Từ `learning-os`: `python content/tracks/ai-eng/practice/check_lecture_examples.py`. Script dùng stdlib, chạy code trong các bài CSV/metric/split/vector/SQL/tool/cache và service chỉ trên loopback, sau đó dừng server. Không gọi model hoặc dịch vụ ngoài. Thêm `--with-pydantic` khi môi trường bài tập đã có Pydantic v2 để kiểm schema Ticket/Invoice, required/null/extra/enum/ngày. Script này kiểm ví dụ được in trong bài; không tự chứng minh người học hoàn thành dự án hoặc toàn bộ lớp bảo mật.

## Cypher, MCP và render chạy thật

Cài `requirements-real-check.txt` vào môi trường thực hành riêng; đây không phải dependency của app. Kết quả chạy ngày03/12/2026 nằm trong `runtime-evidence/`; xem báo cáo `../runtime-check-report.md`.

- Cypher: chuẩn bị Neo4j Community riêng, database `neo4j` rỗng, chỉ bind127.0.0.1:17687. Bản kiểm dùng Java21 portable và Neo4j2026.10.2, không cài Windows service. Script từ chối database đã có dữ liệu và chỉ dọn node mang run ID của nó. Cấu hình auth=None chỉ dành instance dữ liệu giả cô lập này. Chạy `python content/tracks/ai-eng/practice/check_cypher_real.py --out cypher-results.json`.
- MCP: `python content/tracks/ai-eng/practice/check_mcp_real.py --out mcp-results.json`. Client tự khởi động server riêng qua stdio và HTTP127.0.0.1:17881, sau đó dừng; cần port này trống. `mcp_real_server.py` là mã server thật, dùng model output có kiểu để SDK xuất structured output; tenant A là danh tính test từ server, không từ argument model. Không kiểm OAuth remote bằng test này.
- Render: chạy Vite từ `learning-os` bằng `node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 4178 --strictPort`, rồi `python content/tracks/ai-eng/practice/check_diagram_render.py --out render-evidence`. Dùng Chrome đã có qua `--chrome` hoặc sửa đường dẫn trình duyệt. Test cấp YAML qua route API riêng, không cần worker/DB/seed. Không dùng `--only` cho lần kiểm đầy đủ. `--no-screenshots` chạy đủ kiểm tra mà không ghi thêm ảnh; `--motion-only` chỉ kiểm hoạt ảnh, không thay kiểm mọi bước tĩnh.

Tool kiểm không tự tải Neo4j/Java hoặc sửa cấu hình máy. Khi cập nhật SDK/engine, ghi version thực và chạy lại; không coi phiên bản kiểm trên là yêu cầu cố định của toàn khóa.
