# Bảy đề nháp Text-to-SQL thay câu trùng ý

Đã soạn đầy đủ bảy câu trong [JSON lô 02](question-cross-bank-drafts-02.json), thuộc bảy target SQL chưa xử lý của ledger xuyên bank. Không sửa bank, lesson, deck hoặc library trong lô này; không áp dụng stem/ID. Nội dung gốc không được kết luận sai sự thật: các câu cũ trùng phép quyết định với canonical về quyền, cache, grain, parameter binding hoặc safety gate. Các chủ đề đó vẫn giữ ở câu canonical/bài giảng.

## Phép kiểm mới và đối chiếu gần nhất

| Câu thay | Thao tác mới | Đối chiếu để tránh đổi tên cùng câu hỏi |
|---|---|---|
| SQL #37 | Tính A/B/C khi cast trước hoặc sau phép chia integer | SQL #21 chọn định nghĩa metric gộp đúng; #17 yêu cầu fixture mẫu số 0. Đề mới có mẫu số 5, definition đúng nhưng vị trí cast làm mất phần lẻ; không dùng kiến thức cache tenant của câu bị thay. |
| SQL #34 | Theo lịch BEGIN → B commit → first read → C commit để tính snapshot | SQL #23 nêu count/page cùng snapshot. Đề mới buộc phân biệt BEGIN deferred với first read và WAL cho writer commit trong lúc read transaction còn mở. Không chỉ hỏi có nên dùng transaction; câu SELECT-only canonical vẫn giữ. |
| SQL #24 | Tính nhóm khách được giữ khi lọc dòng trước SUM hoặc lọc nhóm bằng HAVING | SQL #2 nhận biết GROUP BY chưa đủ xác định A có hai order nhỏ nhưng tổng vượt cổng. Khác nháp SQL #36 về ON/WHERE trong outer join, và khác kiểm quyền ghi của câu cũ. |
| SQL #33 | Đếm hàng join, ID event và attribute có NULL của event thật | SQL #22 chọn cách tìm ticket không event và nhắc hai count. Đề mới có một event tồn tại nhưng thiếu kind, đòi ba phép đếm; không đồng nhất kind NULL với không có event hoặc chỉ sửa fanout SUM. |
| SQL #40 | Tính thứ tự chuỗi timestamp khác thứ tự thời điểm có offset | SQL #30 yêu cầu chốt timezone; đề mới cho offset rõ, buộc thực thi phép chuyển thời điểm thay vì bỏ/đổi nhãn offset. Canonical safety gate không bị xóa. |
| SQL #14 | Tạo literal-prefix LIKE pattern, escape cả ký tự escape trước wildcard | SQL #7 kiểm binding giá trị khác identifier. Đề mới giữ binding ở mọi lựa chọn nhưng khác ngữ nghĩa pattern; bốn pattern cho bốn tập kết quả khác nhau. |
| SQL #19 | Tính EXISTS toàn cục khác EXISTS tham chiếu row ngoài | Nháp SQL #38 kiểm NOT IN/NULL; #29 kiểm grain/SUM DISTINCT. Đề mới cho hai customer nhưng order chỉ thuộc A, thử bỏ correlation. Quyền từ session vẫn ở canonical, không dùng SQL value thay authority. |

Đối chiếu trên là review có chủ đích với các câu gần nhất đã đọc, không phải audit mọi cặp trong 350 câu hoặc 42 đề nháp. Không nhận thay một câu trùng là đã chứng minh các đề mới phân biệt tốt trên người học.

## Kết quả trên SQLite thật

[Native receipt](practice/runtime-evidence/question-cross-bank-drafts-02/native.json) chạy **bảy oracle và 30 ca biên**, SQLite **3.50.4**. Các query đọc là chính query trong oracle đề nháp, không thay bằng phép tính mô phỏng Python.

- Chia số: **0 / 0.0 / 0.4**, SQL types integer/real/real; thêm số âm, mẫu số 0 và SUM trên tập rỗng. Không suy các engine hoặc numeric type khác đều giống SQLite.
- WAL: reader thấy **count=2, A/B**, sau COMMIT thấy **A/B/C**. Một lần đọc trước B commit giữ chỉ A; đọc autocommit riêng có thể cho count 1 rồi danh sách 3 ID. Đây là hai connection interleave có chủ đích trong một process trên file SQLite riêng, không phải benchmark hay test race nhiều thread/engine. Các connection đóng trước xóa thư mục temporary đã xác minh nằm trong vùng evidence.
- WHERE/HAVING: Q1 chỉ **B=11**, Q2 **A=12/B=11**; thêm order C=10 làm nhóm C=12 qua HAVING nhưng từng order vẫn không qua WHERE >10. Aggregate trong WHERE sai của query mẫu báo lỗi.
- COUNT: A **(2,2,1)**, B **(1,0,0)**. Thêm event thật kind NULL cho B đổi key-count thành 1 nhưng kind-count vẫn 0; bỏ toàn events vẫn giữ hai outer row.
- Timestamp: text BINARY **B/A**, instant **A/B**; SQLite chuẩn hóa A về 02:00 UTC, B về 03:00 UTC. Kiểm hai offset cùng instant, tie theo ID và giá trị không parse được trả NULL. Đây không phải strict validator cho mọi date hoặc xử lý vùng DST.
- LIKE: pattern literal đúng chỉ có A; naive có A/B/C; exact không suffix không có hàng; chỉ escape underscore có A/C. Kiểm input có !, %, _, quote. Oracle phụ dùng startswith trên fixture ASCII cùng case; không nhận nó đại diện mọi Unicode/collation.
- EXISTS: không correlation cho A/B, có correlation chỉ A. Với orders rỗng, NULL key, khách ngoài tập hoặc nhiều order của B, kết quả vẫn đúng theo semantics đã nêu; không dùng mô hình để cấp quyền DB.

Lần đầu oracle phụ của prefix `bang!` chỉ kỳ vọng hàng vừa thêm, nhưng hàng cũ bắt đầu cùng prefix cũng phải khớp. Đã giữ helper lần lỗi trong prefix-oracle-attempt và sửa expected theo literal-prefix thật trên toàn fixture; không đổi câu hỏi hoặc nới phép escape cho qua test.

[Node ID checker v2](practice/check_cross_bank_draft_ids_v2.mjs) đối chiếu đầy đủ 350 câu gốc, 29 đề nháp đầu và hai lô thêm 6+7: không va chạm ID, không có stem của 13 đề thêm trùng chính xác sau normalize với nguồn đã so, **0 ID hiện hành đổi**. Kiểm exact không thay rà trùng ý. Validate/content:check đạt; chưa kiểm grading Worker/render của bảy đề mới trong lô này.

## Tái dùng data-eng và phần cần dạy trước

Đã đọc [SQL grain/NULL của data-eng](/library/data-eng/b1-sql-grain-and-null): tái dùng định nghĩa row/group grain, WHERE/HAVING và EXISTS, không chép lại bài. [Transaction ingestion](/library/data-eng/b1-ingestion-and-transactions) tái dùng khái niệm commit/rollback nhưng chưa dạy thời điểm first-read snapshot WAL của câu mới. Hai bài data-eng chỉ được đọc, không sửa; hash được ghi trong native receipt.

Trong ai-eng cần bổ sung counterexample ngắn ở SQL lab/minimum cho bảy kỹ năng trên, nhất là literal LIKE, cast-after, NULL của attribute và lịch snapshot. Trước khi có phần chuẩn bị và review vị trí trong lesson, **bảy đề chưa sẵn sàng đưa vào checkpoint**. Mốc đề xuất là sql-apps-checkpoint sau các bài SQL preparation/semantic layer/execution evaluation cần dùng; không thêm field YAML hoặc coi domain test đã lọc chapter.

Nguồn chính thức: [SQLite expressions](https://www.sqlite.org/lang_expr.html), [SELECT](https://www.sqlite.org/lang_select.html), [aggregate functions](https://www.sqlite.org/lang_aggfunc.html), [isolation](https://www.sqlite.org/isolation.html), [transaction](https://www.sqlite.org/lang_transaction.html), [date/time](https://www.sqlite.org/lang_datefunc.html). Các kết quả số ở trên được lấy từ chạy fixture local; không đo production hoặc model SQL generation.

## Tiến độ và ID

Sau lô này **13/42 target thêm có đề đầy đủ**, còn **29** (27 duplicate replacement, 2 scope revision). Cộng 29 nháp ban đầu là **42 proposal** chưa duyệt/áp dụng, không phải 42 câu đã sửa trong bank. Các stem sai/mơ hồ và quyết định thẻ chờ duyệt vẫn theo dõi riêng. Chưa commit/seed/deploy lô này.

| Câu | ID cũ | ID đề xuất | Difficulty |
|---|---|---|---|
| SQL #37 | `s_307ad7d620df93a0` | `s_7cec2c6adbfe8ac3` | 3 → 2 |
| SQL #34 | `s_db083dbebb0dc677` | `s_c64dcaa74448bc37` | 3 → 3 |
| SQL #24 | `s_389347534ad4bb67` | `s_3a99aab83174f23f` | 2 → 2 |
| SQL #33 | `s_923409eda2637450` | `s_c0d61cb1e7a5cb3d` | 3 → 2 |
| SQL #40 | `s_2ad58f643310a546` | `s_d6cef694023f6214` | 3 → 3 |
| SQL #14 | `s_eaaee1f4b1c5085c` | `s_a92e9e3afb85c23a` | 2 → 2 |
| SQL #19 | `s_bd66ba08c9d24058` | `s_c4fe74fc955a0642` | 2 → 2 |

### Difficulty SQL hiện hành và projection chưa áp dụng

| Phiên bản | Dễ | Trung bình | Khó | Tổng |
|---|---:|---:|---:|---:|
| Hiện hành | 8 | 24 | 8 | 40 |
| Nếu duyệt cả 3 nháp SQL cũ và 7 nháp mới | 8 | 26 | 6 | 40 |

Riêng lô này SQL #37/#33 giảm mức 3→2, năm câu giữ mức cũ; projection không là phân bố đã seed. So bảng 8/24/8 của assessment-map hiện có, projection dư 2 trung bình và thiếu 2 khó nếu giữ quota 40. Cần câu khó thực sự hoặc quyết định lại mục tiêu sau review; không nâng nhãn hai câu đơn giản chỉ để làm đẹp tỷ lệ. Cần đánh giá độ khó thực với người học trước nhận mức đã được hiệu chuẩn.
