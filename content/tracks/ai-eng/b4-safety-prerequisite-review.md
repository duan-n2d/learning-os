# B4 an toàn: policy dữ liệu và output sink có kiểm thực tế

Cập nhật tiếp theo: [B5 cancellation/MCP đã bổ sung](b5-prerequisite-review.md). Các số10/78
và trạng thái agents còn thiếu dưới đây là thời điểm lô an toàn; receipt giữ nguyên,
teaching chain hiện nối thêm B5. Ops/graph vẫn còn phần chuẩn bị cần rà.

Đã sửa hai bài trong chương An toàn & đạo đức riêng, không ghép vào multi-agent. Không đổi bank/deck/path, sơ đồ, stem/front hoặc ID. Năm đề nháp safety vẫn chưa áp dụng; các policy giả định trong bài không phải đánh giá tuân thủ pháp luật.

| Bài | Bổ sung trước khi dùng kiến thức |
|---|---|
| [PII, quyền và bias](library/pii-rights-bias.md) | Record đúng subject/purpose/scope/version/hiệu lực; restore backup và replay deletion ledger trước mở cổng đọc; confusion counts theo nhóm và mẫu số FPR; rút summary lặp mở đầu |
| [Injection và ranh giới](library/injection-boundaries.md) | CSV quoting khác kiểu dữ liệu của spreadsheet; kiểm Excel thật và giới hạn của đường import/ghi text; HTML mẫu dùng textContent; tách output sink khỏi quyền tool và PII; rút summary lặp mở đầu |

Các phần PII/bản quyền/căn cứ nguồn cũ được giữ. Không coi consent là căn cứ duy nhất/đủ trong mọi hoàn cảnh, hoặc thay approval của một hành động tool bằng consent. Scope/version của record phải đến từ nguồn backend tin cậy. Việc thêm policy/counts vào bài không tự đăng ký hoặc thay policy của app.

## Python và restore thực tế

[Native receipt](practice/runtime-evidence/b4-safety-prerequisite-review/native.json) ghi **bốn block Python** trích nguyên từ Markdown và **sáu ca biên bổ sung** đạt:

- Consent: sai purpose/version/scope, bị rút, đến hạn và sai subject đều bị chặn theo policy giả định; một tick trước hạn còn được phép. Record được giả định đã xác thực/schema hợp lệ, không nhận dict tùy ý từ model làm bằng chứng.
- SQLite backup API thật phục hồi hai nguồn cùng dẫn xuất chunk/cache mô phỏng trong bộ nhớ. Cổng đọc ban đầu đóng; replay xóa S2 trong transaction rồi kiểm sources/derived trước mở. Fault sai ledger version hoặc exception giữa replay vẫn giữ ready=false và từ chối đọc. Không dùng assert làm cổng kiểm version/postcondition; assert chỉ kiểm kỳ vọng bài tập.
- Hai nhóm đều50 ca nhưng có20/40 actual-negative, FPR lần lượt10%/20%. Không actual-negative trả None, không gán0; thêm ca FPR0/1. Đây là tỷ lệ quan sát, chưa chứng minh causal bias hay công bằng toàn hệ.
- CSV QUOTE_ALL đọc lại vẫn là chuỗi `=1+1`; bytes CSV này khớp chính file đưa vào Excel.

Database là SQLite `:memory:` với dữ liệu giả. Cache/chunk ở đây là bảng mô phỏng, không phải replay trên vector DB/cache phân tán thật. Một boolean trong script không điều phối nhiều worker hoặc mọi đường đọc; phiên bản/watermark và ledger tin cậy ngoài backup vẫn là yêu cầu hệ thống thực tế. Không ghi D1/database app.

## CSV: consumer thật, không sửa kỳ vọng để nhận import đã an toàn

[Receipt Excel](practice/runtime-evidence/b4-safety-prerequisite-review/excel-consumer-python.json) dùng **Excel16.0 build15601.0** sẵn có, một instance COM riêng, macro automation tắt và không cập nhật external link. Chỉ mở file giả của bài, công thức vô hại `=1+1`; không dùng công thức gọi mạng/chương trình hoặc workbook cá nhân.

| Đường thử | HasFormula | Value2 quan sát | Kết luận trong phạm vi này |
|---|---|---|---|
| OpenText General, CSV quote mọi ô |True|2|CSV quoting không ép ô text|
| FieldInfo yêu cầu Text qua COM, đuôi csv |True|2|Không nhận mitigation đạt|
| FieldInfo yêu cầu Text qua COM, bytes giống hệt nhưng đuôi txt |True|2|Không nhận mitigation đạt|
| Workbook mới, NumberFormat=@ trước gán Value2 |False|=1+1|Ô literal của fixture được giữ|
| Lưu XLSX của ca trên và mở lại |False|=1+1|Đường lưu/mở lại này giữ literal|

Không kết luận mọi đường import Text bằng UI đều hỏng, không chẩn đoán nguyên nhân Excel/COM chỉ từ các request này, không nói XLSX nói chung không chạy công thức. Chưa kiểm mọi prefix, locale, ứng dụng spreadsheet hoặc vòng save/reopen CSV. Tuyến mặc định của người học vẫn dùng Python/browser và dữ liệu giả, không bắt mua Excel; nhánh spreadsheet kiểm trên consumer sẵn có.

Các thử import ban đầu không tạo ô text nên đã lưu helper/artifact riêng ở `csv-fieldinfo-attempt/`, `nested-fieldinfo-attempt/`, `typed-import-attempt/`; không lấy chúng làm bằng chứng mitigation đạt. Một probe PowerShell COM đầu bị treo, không sinh receipt thành công: đã dừng đúng Excel PID được tạo bởi probe sau kiểm command line/creation time và dừng wrapper của probe, không kill các Excel khác. Script cũ giữ dạng `.ps1.txt`, không nằm trong helper hoạt động.

Helper Python cuối dùng DispatchEx, từ chối PID đã tồn tại trước, giữ process handle riêng và watchdog60 giây sau khi đã nhận diện instance; không phải bảo đảm timeout cho mọi bước khởi tạo COM. Chỉ process được tạo bởi helper thuộc phạm vi cleanup. Kết quả xác nhận instance đó đã thoát. Không nhận đã giám sát/chặn mọi network background của Office; fixture không chủ động gọi mạng.

## DOM và render bài giảng

**Bốn ca Chrome thật** trong native receipt:

1. Chạy nguyên HTML bài: textContent giữ dấu thẻ, không tạo phần tử b.
2. Chuỗi img/event-handler đặt qua textContent không tạo img/hành vi.
3. Positive control cố ý dùng innerHTML trong trang kiểm riêng: handler chỉ đặt biến probe local; xác nhận browser thật có parse/thực thi ở sink sai.
4. DOMPurify3.5.0 với allowlist b/không attribute giữ b hợp lệ, bỏ img và handler.

Không có request external từ browser trong các ca này. Đây là kiểm sink/cấu hình ví dụ, không audit toàn pipeline Markdown của app hoặc chứng nhận mọi XSS đã bị chặn. Không sử dụng dữ liệu hoặc secret thật.

[Library render](practice/runtime-evidence/b4-safety-prerequisite-review/render.json): hai bài × ba viewport (390×844,844×390,1440×1000) × light/dark = **12 presentation**. Đối chiếu nguyên văn Python/HTML code fences, heading không trùng, không overflow toàn trang và code cuộn ngang tới cuối. Đã xem hai ảnh mobile. Bảng FPR rộng hơn viewport nên [kiểm thêm2 ca cuộn bảng](practice/runtime-evidence/b4-safety-prerequisite-review/table-render.json) tại390×844 light/dark: cột FPR cuối tới được, nhìn đủ10%/20%; đã xem ảnh light ở vị trí cuộn phải.

API Library chỉ GET qua fixture; không D1/AI write. Chưa kiểm thiết bị thật/công nghệ hỗ trợ hoặc hit-test mọi overlay/control. Lượt này không chạy lại toàn bộ suite8 injection/6 ACL/6 PII của dự án B4; các ca bổ sung không thay coverage của suite đó.

## Checkpoint, thời lượng và phiên bản

Hai bài đã được liên kết trước `safety-ethics-checkpoint`. Khi duyệt Q11/Q32/Q37/Q29/Q38 vẫn cần chốt assessment-map/thứ tự học, kiểm lại semantic, worker và UI của đề mới. Không thay câu hoặc tự nhận domain test đã đúng bậc. Prerequisite safety đã có giải thích/fixture; agents/MCP, ops và graph còn cần đối chiếu.

Giờ đọc dự kiến: PII10→30 phút, injection10→25 phút, tổng55 phút, tăng35 phút. Chia PII thành phiên purpose/record, restore, rồi FPR; phần output sink có thể chạy trong phiên thực hành riêng. Dành thêm khoảng20 phút policy/FPR,25 phút restore và25 phút CSV/DOM; không gộp tất cả vào một lesson25 phút hoặc tự cộng vào tổng blueprint có hoạt động chồng nhau.

[Transition safety](practice/runtime-evidence/b4-safety-prerequisite-review/transition.json) nối B4 SQL; [teaching chain](practice/runtime-evidence/teaching-review-chain.json) hiện có5 transition. Từ card first-pass có10/88 source bài học đổi,78 nguồn còn nguyên byte. 324 ID thẻ/350 ID câu, đường dẫn/ID bài và mọi nháp giữ nguyên; các receipt cũ không viết lại. `validate` và `content:check` đạt; Node so350 object câu/29 ID nháp,0 ID hiện hành thay đổi.

```sh
python content/tracks/ai-eng/practice/check_teaching_review_chain.py
node content/tracks/ai-eng/practice/check_question_draft_ids.mjs
```

Chưa seed, commit hoặc deploy lô này. Audit trùng ý xuyên bank, quyết định23 thẻ và nghiệm thu toàn track còn mở. Nguồn đã đối chiếu: [OWASP CSV Injection](https://owasp.org/www-community/attacks/CSV_Injection), [OWASP DOM XSS](https://cheatsheetseries.owasp.org/cheatsheets/DOM_based_XSS_Prevention_Cheat_Sheet.html), [textContent](https://developer.mozilla.org/en-US/docs/Web/API/Node/textContent), [Excel OpenText](https://learn.microsoft.com/en-us/office/vba/api/excel.workbooks.opentext), [Excel column types](https://learn.microsoft.com/en-us/office/vba/api/excel.xlcolumndatatype).
