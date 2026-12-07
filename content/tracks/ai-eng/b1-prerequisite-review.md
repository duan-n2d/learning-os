# B1: bổ sung bài chuẩn bị CSV và HTTP

Cập nhật sau B2: receipt/lượt kiểm B1 dưới đây giữ nguyên. Source hiện hành đã có thêm hai bài B2;
dùng `practice/check_teaching_review_chain.py` để kiểm chuỗi B1→B2. Checker riêng B1 bên dưới
giữ guard của phiên bản sau B1 và không được sửa để nhận phiên bản mới. Xem [review B2](b2-prerequisite-review.md).

Đã sửa hai bài giảng trong phạm vi B1 đã duyệt. Không thêm bài mới, không sửa deck, bank câu hỏi, path hoặc ID. Các câu foundations Q39/Q40/Q41 trong bản nháp vẫn chưa được áp dụng; phần chuẩn bị không đồng nghĩa duyệt thay câu.

| Bài | Thiếu trước sửa | Thay đổi |
|---|---|---|
| [Python data contracts](library/python-data-contracts.md) | Chỉ có CSV các ô đơn giản | Thêm một ticket có dấu phẩy, newline và dấu nháy trong note; đọc/ghi round-trip, phân biệt record/dòng vật lý, newline/encoding/dialect và giới hạn strict/schema |
| [HTTP API failures](library/http-api-failures.md) | Chưa dạy 202/status resource; Retry-After mới có số giây | Thêm job API chạy loopback: một POST, hai GET cùng job; pending khác done; giới hạn poll; parse Retry-After số giây/ngày UTC và so ngân sách. Rút gọn summary đang lặp nguyên đoạn mở đầu |

Hai bài đã được liên kết ở `python-data`, `http-json-api` và `error-handling`, trước `python-api-checkpoint`. Không thay danh sách câu checkpoint khi đề mới còn chờ duyệt. Khi áp dụng đề sau này vẫn cần kiểm lại assessment-map và phạm vi kiểm tra; chưa nhận rằng các prerequisite khác của 26 đề nháp còn lại đều đã hoàn tất.

Ước lượng đọc đã đổi: CSV 15→20 phút, HTTP 10→25 phút. Tổng đọc hai bài hiện 45 phút, tăng 20 phút; đây không phải tăng số lesson 25 phút hoặc tự cộng vào tổng giờ blueprint. Dành thêm khoảng 15 phút thực hành CSV và 25 phút thực hành HTTP để sửa fixture và lưu kết quả. Các con số là ước lượng kế hoạch, không phải thời gian đo từ người học.

## Kiểm chứng trên phiên bản cuối

- Chạy nguyên bốn block Python trích từ Markdown, không chép lại một bản code khác để test.
- Job mẫu dùng `ThreadingHTTPServer` thật trên `127.0.0.1` và `urllib` thật. Ca chuẩn có một POST, hai GET và kết quả R1. Ba ca lỗi riêng: luôn pending → dừng sau ba GET, done với result_id rỗng → lỗi hợp đồng, state lạ → từ chối. Server/thread đóng sau kiểm tra.
- Parse số giây, ngày tương lai/quá khứ, delay bằng 0 và ba header lỗi. Với fixture đồng hồ đồng bộ, chờ 12 giây vượt ngân sách 5 giây nên không lên lịch retry. Không ngủ 12 giây thật và không tuyên bố đã kiểm deadline cứng trước mọi server chậm nhỏ giọt.
- Library React thật: hai bài × ba viewport (390×844, 844×390, 1440×1000) × light/dark = 12 presentation. Kiểm đủ heading, nguyên văn từng code block, link nguồn và không overflow ngang toàn trang. Code dài cuộn trong khung; không suy mọi control/overlay đều đã được hit-test. API dùng fixture và chỉ cho GET; không ghi D1 hoặc gọi AI.
- `npm run validate` và `npm run content:check` đạt. Node kiểm độc lập 350 object câu hỏi và 29 ID dự kiến: 0 ID hiện hành đổi.

Receipt: [native](practice/runtime-evidence/b1-prerequisite-review/native.json), [render](practice/runtime-evidence/b1-prerequisite-review/render.json), [transition hiện hành](practice/runtime-evidence/b1-prerequisite-review/transition.json). Ảnh mobile CSV/HTTP được lưu trong cùng thư mục; đã xem bản render ban đầu và kiểm lại DOM phiên bản cuối sau rút gọn summary. Lượt ban đầu được giữ trong `initial-render/`, không ghi đè để nhận đã chạy phiên bản mới.

## Phiên bản bằng chứng và giới hạn

`content-review-chain.json` và các receipt first-pass/card/question/semantic cũ giữ nguyên. Chúng mô tả 88 source tại thời điểm cũ; từ lượt này chỉ hai library thay đổi, 86 source còn lại nguyên byte. Không đổi hash cũ cho khớp source mới và không nhận đã chạy lại toàn bộ 324 thẻ/350 câu/sơ đồ.

Các checker lịch sử có guard cả 88 file, như `check_content_review_chain.py` và `check_question_replacement_catalog.py`, sẽ từ chối source hiện hành vì hai bài đã sửa hợp lệ. Không chạy writer cũ để ghi lại receipt. Checker hiện hành cho transition này là:

```sh
python content/tracks/ai-eng/practice/check_b1_prerequisite_transition.py
node content/tracks/ai-eng/practice/check_question_draft_ids.mjs
```

Checker transition xác minh hash parent và bản trước, đúng hai diff đã khai báo, bằng chứng native/render đúng source hiện hành, danh tính 324 thẻ/350 câu, các nháp chưa áp dụng và receipt gốc của chúng. Nó không thay audit trùng ý xuyên bank, quyết định 23 thẻ, nghiệm thu các bậc khác hoặc đánh giá năng lực người học. Parser email date chỉ là parser ví dụ, không phải validator đầy đủ grammar HTTP-date. Chưa kiểm thiết bị thật/công nghệ hỗ trợ. Chưa seed, commit hoặc deploy hai bài này.

Nguồn đã đối chiếu: [Python CSV](https://docs.python.org/3/library/csv.html), [RFC 9110: 202](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3), [RFC 9110: Retry-After](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3).
