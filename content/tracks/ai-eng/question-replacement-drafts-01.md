# Ba câu thay nền tảng: bản nháp để review

Ba câu này thay kỹ năng được kiểm, không chỉ đổi ví dụ của câu cũ. [Đề, lựa chọn, đáp án và lời giải đầy đủ](question-replacement-drafts-01.json) vẫn nằm ngoài YAML ngân hàng câu hỏi. Chưa được duyệt, chưa áp dụng và chưa đề nghị phát hành.

| Vị trí | ID cũ | ID mới dự kiến | Kỹ năng cũ bị lặp | Kỹ năng mới |
|---|---|---|---|---|
| foundations Q39 | `s_955fb8557ace365c` | `s_6bd5b8dc5ec20ee0` | Giữ số0 đầu ID, đã có ở Q16 | Đọc một record CSV có dấu phẩy và newline trong trường quoted. |
| foundations Q40 | `s_11f7ba6c84e0f98e` | `s_63c492c135d1fece` | Status200 không chứng minh hợp đồng JSON/schema, đã có Q4 | Phân biệt202/pending với hoàn thành job qua status resource được nêu rõ trong hợp đồng. |
| foundations Q41 | `s_eca762ac97e63208` | `s_ad9320062e3afa5e` | Jitter phá retry đồng bộ, đã có Q12 | Parse Retry-After dạng HTTP-date và so thời gian chờ với deadline tác vụ. |

Type `single` và difficulty2 được giữ theo vị trí cũ, không phải độ khó đã được đo trên người học. ID mới được tính bằng cùng anchor track/domain/stem như bộ seed, chưa ghi vào dữ liệu học hoặc D1.

## Đã kiểm thực hành

`python content/tracks/ai-eng/practice/check_question_replacement_drafts.py --check` chạy lại ba ví dụ bằng Python chuẩn:

- `csv.DictReader` trả một ticket, giữ nguyên note gồm dấu phẩy và newline. Cách tách dòng vật lý rồi split dấu phẩy tạo hai phần sai. Parser chuẩn thực sự chạy, không dùng output kỳ vọng làm parser giả.
- Server HTTP loopback thật trả POST202/pending, rồi GET200/pending và GET200/done/result_id. Tổng một POST và hai GET; không tạo job thứ hai khi pending. Server dừng sau kiểm. Đây là API local tự định nghĩa theo hợp đồng đề bài, không phải dịch vụ vendor hoặc benchmark latency.
- `email.utils.parsedate_to_datetime` đọc hai mốc UTC cố định, tính chờ12 giây so với5 giây còn lại và chọn hết ngân sách. Không ngủ thật hoặc gọi provider bị rate limit; chưa kiểm clock skew/header hỏng/độ trễ mạng.

[Receipt hiện hành](practice/runtime-evidence/question-semantic-review/replacement-drafts-01-v2.json) lưu hash bản nháp, nguồn, script, ID mapping và observations. Kiểm không trùng stem chính xác với350 câu hiện hành đạt; điều đó không thay review trùng ý xuyên bank còn dở. Không có thay đổi ID hiện hành hoặc file giảng trong lượt này.

Kiểm chạy lại phát hiện tuple của call trace bị JSON chuyển thành list nên so receipt nguyên kiểu không khớp, dù ba ví dụ runtime đều chạy đúng. Bản checker hiện hành tạo list ngay từ đầu; receipt và checker lần đầu được giữ nguyên tại thư mục bằng chứng, không ghi đè. Thay đổi này sửa việc đối chiếu bằng chứng, không sửa đề, oracle hoặc kết quả HTTP/CSV/deadline.

## Bài chuẩn bị còn thiếu trước khi áp dụng

B1 đã giới thiệu `csv.DictReader` nhưng chưa có ví dụ quoted newline; cần bổ sung tại `python-data-contracts`. HTTP202/status resource cũng chưa được dạy trong `http-api-failures`. B1 đã có Retry-After vượt deadline, còn dạng HTTP-date mới được giải thích ở phần Python B2; cần đưa một ví dụ parse UTC về B1 trước checkpoint nếu dùng Q41 mới. Các bổ sung này chưa thực hiện để giữ nguyên snapshot đang chờ duyệt; không coi ba câu đã sẵn sàng đưa vào test chỉ vì runtime đúng.

Quy tắc202 và hai dạng Retry-After đã đối chiếu [RFC9110 §15.3.3](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3) và [§10.2.3](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3). CSV dialect/newline đối chiếu [tài liệu Python](https://docs.python.org/3/library/csv.html). Cách polling/status JSON là giả định riêng được viết trong đề, không gán thành yêu cầu chung của mọi HTTP202.

Đây là ba đề thay đầu tiên trong29 cặp đã review tại [bảng ngữ nghĩa](question-semantic-review-01.md). Còn26 đề thay cần viết, đối chiếu prerequisite và kiểm oracle; số câu trùng cuối cùng có thể tăng sau audit toàn bank. Chưa xin duyệt một lô chưa đủ nội dung để xem xét.
