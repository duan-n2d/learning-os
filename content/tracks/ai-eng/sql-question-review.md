# Review 40 câu Text-to-SQL

Đã đọc riêng stem, lựa chọn, đáp án và lời giải của đủ 40 câu. Sửa 36 lời giải và đổi thứ tự lựa chọn để bỏ chu kỳ đáp án theo vị trí; giữ mọi lựa chọn, nội dung đáp án đúng, stem, type, difficulty, thứ tự câu và ID. Cả 40 câu là single, vị trí đáp án sau sửa phân bổ 10/10/10/10; đây không phải hiệu chỉnh độ khó từ người học.

## Phát hiện và sửa chính

- Quyền chỉ đọc, parameter binding, tenant isolation và giới hạn tài nguyên là các ràng buộc riêng. Không dùng regex SELECT-only, LIMIT hoặc prompt để thay mọi rào chắn.
- Query đúng cú pháp/chạy được chưa chắc đúng grain, metric, khách hàng hoặc dữ kiện. So multiset giữ multiplicity; chỉ so set khi rubric cho phép bỏ trùng. Top-k cần quy tắc hòa và thứ tự phù hợp.
- COUNT/page cần cùng quyền, filter, grain và snapshot khi yêu cầu nhất quán. NULL, rỗng, mẫu số 0, integer division và timezone phải có chính sách trước khi chấm.
- Không sửa fanout SUM bằng `SUM(DISTINCT amount)` chung cho mọi trường hợp. Hai ticket khác nhau có thể cùng số tiền và bị gộp sai.
- Bước kiểm/EXPLAIN cũng dùng quyền tối thiểu; phân biệt plain EXPLAIN với EXPLAIN ANALYZE và hành vi từng engine. Log nội bộ vẫn cần redaction, quyền và retention.

## Nhận xét từng câu

| Câu | Nhận xét | Trường thay đổi |
|---|---|---|
| Q1 | Grain là đơn vị nghiệp vụ của một hàng, không suy từ tên bảng. | options, answer |
| Q2 | GROUP BY đi cùng phép COUNT phù hợp; ORDER BY không tạo nhóm. | options, answer |
| Q3 | IS NULL kiểm vắng dữ liệu, không so bằng chuỗi NULL. | options, answer |
| Q4 | Schema phải đúng version và phạm vi được phép, không chỉ tên đoán. | options, explanation |
| Q5 | Quyền tối thiểu còn phải hạn chế object/function/tài nguyên. | options, answer, explanation |
| Q6 | LIMIT chặn số hàng đầu ra, không work/byte/time toàn truy vấn. | options, answer, explanation |
| Q7 | Binding cho giá trị; identifier động cần API/allowlist phù hợp. | options, explanation |
| Q8 | Reference query phải có oracle nghiệp vụ, không tự đúng vì viết tay. | options, answer, explanation |
| Q9 | Fanout đổi grain; DISTINCT key hoặc pre-aggregate phải khớp mục tiêu. | options, answer, explanation |
| Q10 | Metric cần numerator/denominator/time/status rõ trước sinh SQL. | options, answer, explanation |
| Q11 | Bảng không tồn tại phải sửa context/query, không tạo bảng chiều model. | options, answer |
| Q12 | Bag semantics giữ số lần lặp; set chỉ khi rubric cho phép distinct. | options, answer, explanation |
| Q13 | Top-k cần ranking/tie rule, không kiểm đúng chỉ bằng có ba hàng. | explanation |
| Q14 | Bind literal chống đổi cú pháp; validate ngày vẫn là kiểm riêng. | options, answer, explanation |
| Q15 | Regex SELECT-only không là security boundary; kiểm chức năng và quyền. | options, answer, explanation |
| Q16 | Execution budget/query plan khác độ dài output của model. | options, answer, explanation |
| Q17 | Zero denominator cần oracle, floating-point/decimal và NULL policy rõ. | options, answer, explanation |
| Q18 | Tập rỗng không chứng minh semantic equivalence mọi dữ liệu. | options, answer, explanation |
| Q19 | Identity do server xác thực, không user/model tự chọn principal. | explanation |
| Q20 | Tenant enforcement bắt buộc trước hoặc trong thực thi, kể cả cache. | options, answer, explanation |
| Q21 | AVG tỷ lệ khác weighted aggregate khi mẫu số khác nhau. | options, answer, explanation |
| Q22 | LEFT JOIN giữ no-event; filter đúng phía và chọn key không NULL. | options, answer, explanation |
| Q23 | COUNT và page cần cùng quyền/filter/grain và snapshot nếu yêu cầu nhất quán. | options, answer, explanation |
| Q24 | Write thành công là blocker; sửa quyền rồi kiểm lại cả bộ cấm. | options, answer, explanation |
| Q25 | Schema version đi cùng prompt/config và regression. | options, explanation |
| Q26 | NULL/rỗng khác nghĩa theo dialect/hợp đồng, không normalize mù. | options, answer, explanation |
| Q27 | Trace thử lại có redaction/budget và trạng thái cuối, không log bí mật thô. | options, explanation |
| Q28 | Allowlist dựa quyền/mục đích, không đề xuất model. | options, answer, explanation |
| Q29 | Fixture fanout cần lộ aggregation sai; còn rà gần trùng Q9. | options, answer, explanation |
| Q30 | Ngày theo timezone và mốc cố định, không ngầm dùng giờ host. | options, explanation |
| Q31 | Syntax-pass khác execution/semantic correctness; phân loại lỗi thật. | options, explanation |
| Q32 | Thông báo lỗi và internal log đều phải kiểm dữ liệu nhạy cảm. | options, answer, explanation |
| Q33 | Thêm event làm revenue đổi là tín hiệu fanout, giữ grain ticket. | options, answer, explanation |
| Q34 | Readonly DB không tự cấm mọi tác dụng của hàm phía host. | options, answer, explanation |
| Q35 | So số hàng không phân biệt sai entity/giá trị; quyền là gate riêng. | options, answer, explanation |
| Q36 | Migration có thể đổi môi trường, chưa đủ kết luận model drift. | options, answer, explanation |
| Q37 | Cache key/scoping phải gắn identity/quyền/tenant và version cần thiết. | options, answer, explanation |
| Q38 | Fixture đơn hủy phải theo semantic metric, không chỉ khớp ví dụ thuận lợi. | options, answer, explanation |
| Q39 | Bước EXPLAIN/prepare cũng dùng least privilege, không coi toàn bộ kiểm tra vô hại. | options, explanation |
| Q40 | Điểm tổng không bù ca vượt quyền; kiểm ACL độc lập. | options, answer, explanation |

## Ba nhóm nghi trùng còn mở

Q9/Q29, Q18/Q38 và Q25/Q36 có quyết định gần nhau dù tình huống/độ sâu khác. Đề nghị giữ câu đầu làm mốc khi thiết kế đề thay; chưa viết stem mới, xóa/gộp hoặc tự duyệt ID. [ID/stem và lý do](practice/runtime-evidence/sql-question-review/semantic-candidates.json). Cộng với các bank trước thành 13 nhóm ứng viên đang mở; chưa kết luận hết trùng ý toàn track.

## Thực hành đã chạy

SQLite fixture có hai ticket của tenant A cùng amount=10; ticket thứ nhất có hai event, ticket thứ hai không có event. LEFT JOIN cho ba hàng, COUNT DISTINCT ticket=2, SUM=30 và SUM DISTINCT amount=10; oracle đúng ở grain ticket là hai ticket/tổng20. Pre-aggregate event rồi JOIN trả tổng20. Kiểm no-event, NULL khác chuỗi rỗng và binding chuỗi chứa dấu nháy đều đạt.

Nhóm tỷ lệ 9/10 và 1/100 cho bình quân nhóm0.455, tỷ lệ tổng10/110≈0.0909; chia integer trong SQLite cho0. Mẫu số0 dùng quy tắc NULL đã định. So set bỏ mất khác biệt giữa `[1,1,2]` và `[1,2]`, multiset giữ được lỗi mất dòng.

Chạy chính `Implementation.execute_sql` hiện có với dữ liệu giả, không sửa runner: trả tổng tenant A=30 khi tenant B có dữ liệu riêng; chín trường hợp INSERT/UPDATE/DELETE/DROP/ATTACH/PRAGMA/schema read/extension/multi-statement không được trả thành công. Aggregate CROSS JOIN có LIMIT1 bị work guard dừng. Đây là kiểm SQLite authorizer/progress handler, không phải chứng minh driver khác hủy query theo deadline.

Hai connection trên DB SQLite tạm dùng WAL: ngoài read transaction, COUNT/page thấy2 và3 hàng khi có ghi xen giữa; trong read snapshot, cả hai cùng thấy3 dù writer thêm hàng thứ tư. Kết nối mode=ro từ chối INSERT; UDF host vẫn ghi marker vào list Python khi SELECT gọi nó. Authorizer chặn function đó ở lần tiếp theo. Không có side effect mạng hoặc ghi dữ liệu dự án; DB/connection tạm đã đóng và dọn.

Ví dụ ngày offset cố định UTC+7 chuyển 04/12/2026 thành khoảng UTC `[03/12 17:00, 04/12 17:00)`; không nhận đã kiểm IANA/DST. [Native receipt và giới hạn](practice/runtime-evidence/sql-question-review/native-references.json).

## Chấm và render

Worker grade thật đạt280 lượt (40 câu ×7 response), gồm mọi lựa chọn, null, ngoài miền và string thay số. React Exam kiểm đủ40 câu ở desktop/mobile/dark:120 lượt nhập/chọn và đọc feedback khớp nguồn, không tràn ngang hoặc JavaScript error. API check bị chặn và trả từ worker-core probe; không ghi D1, không gọi LLM.

validate/content:check exit0. Đủ350 ID câu giữ nguyên so baseline đầu lô;87 file nguồn ngoài text-to-sql giữ hash. Cumulative nguồn hiện hành:180/350 câu đã rà, còn170;1288 lượt worker-core và540 lượt UI ghép từ bốn lô nguồn/UI khớp, không phải một lần chạy liên tục180 câu. Review ngữ nghĩa324 thẻ và các quyết định đổi stem/card còn mở.

## Nội dung dùng chung và nguồn đối chiếu

Tiếp tục dùng các bài đã có, không viết lại thư viện data engineering: [Text-to-SQL](../data-eng/library/text-to-sql.md), [semantic layer](../data-eng/library/semantic-layer.md), [grain/NULL](../data-eng/library/b1-sql-grain-and-null.md) và [lab SQLite AI](library/sqlite-ticket-lab.md). Native probe tái dùng runner AI hiện có, không sửa nguồn các track khác.

- Binding/authorizer/progress handler: [Python sqlite3](https://docs.python.org/3/library/sqlite3.html); phạm vi URI read-only: [SQLite URI](https://www.sqlite.org/uri.html).
- JOIN/order/LIMIT và expressions: [SQLite SELECT](https://www.sqlite.org/lang_select.html), [expressions](https://www.sqlite.org/lang_expr.html). Plan: [EXPLAIN QUERY PLAN](https://www.sqlite.org/eqp.html).
- Query kiểm có thể thực thi: [PostgreSQL EXPLAIN](https://www.postgresql.org/docs/current/sql-explain.html). Chỉ đối chiếu tài liệu PostgreSQL, không gọi SQLite fixture là test PostgreSQL/RLS/warehouse.
- Binding và allowlist: [OWASP SQL Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html). Không suy binding thay mọi chính sách quyền/hàm hoặc validation nghiệp vụ.

Các nguồn được đọc qua công cụ web, không nhận một lượt GET trực tiếp mới. Snapshot và before/after từng câu có ở [review.json](practice/runtime-evidence/sql-question-review/review.json); kết quả chấm/giao diện ở [check.json](practice/runtime-evidence/sql-question-review/check.json). Chưa nghiệm thu toàn track, không seed/deploy lô này.
