# B4: NULL, LEFT JOIN và grain khi tổng hợp

Cập nhật tiếp theo: [lô B4 an toàn](b4-safety-prerequisite-review.md) đã bổ sung hai bài policy/output sink.
Các số8/80 và trạng thái safety chưa rà bên dưới là thời điểm B4 SQL; receipt SQL giữ nguyên,
teaching chain hiện nối thêm transition safety.

Đã sửa hai bài SQL trong phạm vi Text-to-SQL bắt buộc đã duyệt. Không đổi bank/deck/path, sơ đồ, stem/front hoặc ID. Ba đề nháp text-to-sql Q29/Q36/Q38 vẫn chưa được duyệt và chưa áp dụng.

| Bài | Khoảng trống | Bổ sung |
|---|---|---|
| [SQL tối thiểu](library/sql-minimum.md) | Mới dạy IS NULL, chưa đủ NOT IN/NOT EXISTS/UNKNOWN | Bảng TRUE/FALSE/UNKNOWN; script SQLite với danh sách loại trừ có NULL; hai truy vấn theo chính sách candidate ID không NULL; giải thích trường hợp tập loại trừ rỗng và nullable outer ID; rút summary lặp mở đầu |
| [SQLite ticket lab](library/sqlite-ticket-lab.md) | SUM(DISTINCT) mới là bài tự làm; LEFT JOIN chưa có ON/WHERE cụ thể | Chạy hai ticket cùng amount để phân biệt giá trị/identity; so ba query ON, WHERE, WHERE OR IS NULL; thêm bài không event và tổng mọi ticket so với tổng chỉ ticket có event; bỏ đoạn nhắc lặp bài tập |

Không viết lại bài data engineering: vẫn liên kết semantic layer và Text-to-SQL dùng chung. Hai bài thêm fixture phân biệt lỗi ở ứng dụng ticket. Không dùng SQLite để nhận xét hiệu năng/đặc tính của warehouse khác.

## Kết quả thực thi

[Native receipt](practice/runtime-evidence/b4-prerequisite-review/native.json): Python dùng **SQLite 3.50.4** thực tế, không mock query engine. Chạy nguyên **bốn block Python**, chạy thêm **bốn SELECT trình bày trong hai block SQL**, và **18 ca biên**:

- Fixture tiền gốc: join bốn hàng tạo tổng 500, tổng ticket A đúng 300. Tạm cho hai ticket cùng amount 100: SUM(DISTINCT amount)=100, EXISTS ở grain ticket=200, COUNT(DISTINCT ticket ID)=2; cuối block khôi phục amount gốc.
- LEFT JOIN với E1: ON giữ T001/E1, T002/NULL, T003/NULL; WHERE chỉ T001; OR IS NULL giữ T001/T003 nhưng vẫn mất T002. Biến thể E4 và event không tồn tại kiểm cả ba query, không chỉ một ví dụ tình cờ pass.
- Thêm T004/A amount 100 không event: tổng mọi ticket A=400, tổng chỉ ticket có event vẫn300; LEFT JOIN vẫn giữ T004.
- Bảng chân trị và NOT IN có excluded NULL: query naïve rỗng, hai query theo chính sách nonnull trả B. Bỏ NULL ở excluded rồi làm excluded rỗng để kiểm trường hợp riêng. Bỏ guard outer ID khi excluded có A/NULL giữ thêm candidate NULL; không gán đó là cùng chính sách.

Các database là `:memory:` với dữ liệu giả. Helper đóng connection sau kiểm; không ghi database ứng dụng/production hoặc gọi model. Fixture không phải runner sandbox, kiểm authorizer/read-only/tenant isolation hay chứng minh mọi SQL tương đương. Dòng FOREIGN KEY trong DDL cũ vẫn không tự bảo đảm SQLite đã bật enforcement; bài giữ cảnh báo rõ, không nhận kiểm ràng buộc mà chưa chạy.

## Render và validation

[Render receipt](practice/runtime-evidence/b4-prerequisite-review/render.json): hai bài × ba viewport (390×844, 844×390, 1440×1000) × light/dark = **12 presentation**. Đối chiếu cả Python lẫn SQL code fences, đủ heading, không trùng heading, không overflow toàn trang và cuộn ngang được các khung code dài. API chỉ GET qua fixture; không ghi D1 hoặc gọi AI.

Helper render v1 được giữ nguyên cho receipt B2/B3; `render_library_revision_v2.py` thêm hỗ trợ so toàn bộ code fence vì lab có cả SQL và Python. Không sửa hash của receipt cũ. Sau khi xem hai ảnh mobile lượt đầu, đã rút đoạn bài tập nhắc lặp và bổ sung ca T004; chạy lại native/render trên source cuối. Lượt cũ, helper cũ của native và hai bản bài giảng được lưu trong `initial-render/`, không coi ảnh cũ là kiểm source cuối.

`npm run validate`, `npm run content:check` đạt sau chỉnh cuối. Node so đủ350 object câu hỏi và29 ID nháp:0 ID hiện hành đổi. Không sửa code app nên không chạy thêm build/typecheck. Chưa kiểm thiết bị thật/công nghệ hỗ trợ, hit-test mọi control hoặc render lại toàn bộ sơ đồ.

## Trước checkpoint và thời lượng

Các bài đã được dẫn ở lesson SQL trước `sql-apps-checkpoint`. Khi duyệt đề nháp, kiểm Q29 sau phần grain/SUM(DISTINCT), Q36 sau ON/WHERE và Q38 sau NULL/anti-join, đồng thời đối chiếu assessment-map. Chưa sửa danh sách checkpoint bằng ID chưa duyệt và chưa nhận domain test tự chọn đã đúng mọi bậc.

Giờ đọc dự kiến: SQL tối thiểu10→20 phút, lab15→30 phút, tổng50 phút, tăng25 phút. Chia lab thành phiên dựng dữ liệu/grain và phiên join/biến thể; không ép đọc/chạy toàn bộ trong một lesson25 phút. Dành thêm khoảng25 phút thực hành anti-join và25 phút thực hành join/tổng tiền, tách khỏi giờ đọc. Chưa tự cộng vào tổng blueprint có thể chồng hoạt động hoặc đo thời gian người học.

## Phiên bản và phần còn lại

[Transition B4](practice/runtime-evidence/b4-prerequisite-review/transition.json) nối B3; [teaching chain](practice/runtime-evidence/teaching-review-chain.json) hiện B1→B2→B3→B4. Từ card first-pass có8/88 source đổi,80 source còn nguyên byte. Danh tính324 thẻ/350 câu và đường dẫn/ID bài không đổi; B1–B3 giữ nguyên receipt.

```sh
python content/tracks/ai-eng/practice/check_teaching_review_chain.py
node content/tracks/ai-eng/practice/check_question_draft_ids.mjs
```

Các chủ đề chuẩn bị của cả10 nháp lô02 (LLM/RAG/SQL) nay đã có giải thích/ví dụ tương ứng; điều đó chưa thay việc audit trùng ý của đề, chốt thứ tự checkpoint, duyệt ID và kiểm worker/UI khi áp dụng. Các lô safety/agents/ops/graph còn cần đối chiếu prerequisite, và audit xuyên bank/23 thẻ/toàn track chưa hoàn tất. Chưa seed, commit hoặc deploy lô bài giảng mới.

Nguồn đã đối chiếu: [SQLite expressions — IN/NOT IN/EXISTS](https://www.sqlite.org/lang_expr.html), [SQLite SELECT — outer join và WHERE](https://www.sqlite.org/lang_select.html). Đây là nguồn ngữ nghĩa; các kết quả số ở trên đến từ query thực thi trên fixture, không phải suy từ mô tả nguồn.
