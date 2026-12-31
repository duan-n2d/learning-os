# Bổ sung bài chuẩn bị cho ba nháp nền tảng

Đã thêm ba mô-đun vào hai bài hiện có, không tạo bài trùng hoặc thay câu live. Giữ nguyên toàn bộ code và lời giảng cũ; chỉ thêm các phần mới và điều chỉnh metadata thời gian đọc. Đây là đợt17 của chuỗi sửa bài giảng, nối tiếp receipt16 chứ không viết lại bằng chứng cũ.

| Nháp chưa áp dụng | Bài và mô-đun chuẩn bị | Người học làm được sau phần bổ sung | Mốc sớm nhất đề nghị |
|---|---|---|---|
| Foundations36 | `http-api-failures` · Timeout, ledger và kết quả đã lưu | Phân biệt pending/committed/absent với trạng thái chưa rõ; đối soát ba key; kiểm replay, payload conflict và rollback hiệu ứng local | python-api-checkpoint |
| Foundations43 | `baseline-and-metrics` · Liên kết trùng bắc cầu trước khi chia tập | Tính thành phần liên thông bằng Python; kiểm phủ đủ record và không tách nhóm qua train/validation | ml-evaluation-checkpoint |
| Foundations49 | `baseline-and-metrics` · Số fold khả thi phụ thuộc nhãn theo nhóm | Tính cận số fold từ các nhóm chứa hai lớp, đưa cách chia làm chứng và phát hiện cấu hình ba fold không khả thi | ml-evaluation-checkpoint |

Hai phần về nhóm không yêu cầu Neo4j, Cypher hoặc GraphRAG. GraphRAG/Cypher vẫn tùy chọn. Không dùng giải thích trong câu hỏi thay bài giảng; bài có định nghĩa, dữ liệu, code độc lập, đầu ra kỳ vọng, bài tự đổi dữ liệu và giới hạn kết luận.

## Kiểm chứng thực hành

[Native receipt](practice/runtime-evidence/kernel-foundations-prerequisite-review-01/native.json) chạy **đúng ba khối Python hiển thị trong bài**, thêm47 kiểm tra biên và chuyển ba fixture đề xuất sang các hàm trong bài. Bốn khối Python cũ được giữ nguyên hash và chạy lại. Khi bỏ các phần mới và trả metadata minutes về giá trị cũ, toàn bộ nội dung hai bài khớp các bản trước.

- SQLite in-memory: A pending không tạo thêm hiệu ứng; B trả lại R7; C thực hiện một lần rồi replay. Payload khác bị từ chối. Lỗi tiêm trước commit không để lại hàng operation hoặc effect của D; thử lại D tạo một kết quả rồi replay được.
- Nhóm trùng: e1–e2–e3 tạo một component dù customer ID khác nhau. Cạnh lặp, đảo hướng và cycle không làm đổi kết quả. Nối thêm e4 tạo một component duy nhất, không thể chia hai tập không rỗng mà không cắt nhóm. Thiếu record, record trùng hoặc endpoint lạ được kiểm riêng.
- Số fold: vét đủ32 phép gán năm nhóm vào hai folds có witness, còn243 phép gán vào ba folds đều không đáp ứng đủ hai lớp. Kiểm cả nhóm có hai lớp, thiếu nhãn dương, group trùng/lạ, số đếm âm, boolean hoặc rỗng. Không huấn luyện model hoặc suy độ chắc chắn của metric từ phép kiểm này.

Khối HTTP cũ có fixture server loopback và đã chạy lại; thread dừng, port đóng. Các mô-đun mới chỉ dùng Python/SQLite local. SQLite có ghi vào DB fixture trong bộ nhớ, **không ghi DB app/production**. Không gọi model hay API bên ngoài. Transaction local không chứng minh exactly-once cho email/HTTP, không kiểm restart durability hoặc tranh chấp nhiều process. Cơ chế transaction được đối chiếu với [Python sqlite3](https://docs.python.org/3.14/library/sqlite3.html#transaction-control) và [SQLite transaction](https://www.sqlite.org/lang_transaction.html).

## Kiểm render và tái dùng kiểm tra đề xuất

Kiểm Library thật ở ba kích thước, hai theme:12 presentations. Kiểm heading/code khớp, không tràn ngang toàn trang và cuộn được code/table. Thêm ba ảnh viewport thường tại đầu các mô-đun để phân biệt nội dung DOM với khả năng quan sát ảnh full-page dài. Các phép kiểm dùng API GET fixture, không ghi tiến độ học. Không tự suy mọi dòng, pixel hoặc tương tác đều đạt.

Đã xem trực tiếp hai ảnh full-page và ba ảnh viewport. Các tiêu đề, bảng và phần giải thích mới có xuống dòng ở mobile; code dài dùng cuộn ngang. Thanh điều hướng và launcher chat vẫn cố định ở đáy viewport, vì vậy ảnh chụp không chứng nhận mọi dòng luôn nhìn được tại một vị trí cuộn. Không ghi nhận hiện tượng lặp lại đầu bài ở cuối hai ảnh này; không suy điều đó thành bảo đảm cho mọi ảnh dài khác.

Ba đề xuất giữ nguyên payload nên tái dùng đúng30 Worker grading probes và18 Exam presentations đã có, với hash của draft, Worker và UI không đổi. Đây không phải chạy lại các route HTTP/auth/D1. Giới hạn chat bubble che một phần feedback mobile của đề xuất vẫn được giữ trong báo cáo; lô này không sửa app/CSS và không biến giới hạn đó thành “đã hết lỗi”.

## Map và thời lượng

Map10 giữ71 hàng cũ, thêm ba hàng mới, tổng **74 đề xuất đã có bài chuẩn bị và ánh xạ đề nghị**. Kiểm ID lesson tồn tại, các lesson cần học đứng trước checkpoint và heading bắt buộc có trong bài. Ba hàng graph cũ vẫn đánh dấu tùy chọn. Map chưa bao phủ350 câu live, app chưa có bộ lọc runtime theo chapter; không coi metadata map là mốc học đã được cưỡng chế trong sản phẩm.

Catalog kernel mới giữ đủ38 target: **3 đã có nháp và bài chuẩn bị, 35 chưa viết**. 71 nháp trước giữ nguyên. Các đề xuất vẫn chờ duyệt ID, chưa đưa vào YAML câu hỏi. Không đếm số target cộng số nháp thành số câu mới trong bank.

Metadata đọc: HTTP25→50 phút, baseline25→55 phút, cộng55 phút đọc. Ba mô-đun mới ước lượng thêm **60–95 phút thực hành**, tách khỏi giờ đọc và phần thực hành cũ. Đây là dự toán học, không phải thời gian đo của test runner. Quỹ thời gian formal path và điều kiện mốc bậc vẫn cần đối soát sau các lô nội dung tiếp theo.

## Phạm vi hoàn tất

`validate`, `content:check`, đối chiếu350 câu live/74 proposed IDs và chuỗi bài giảng phải đạt khi chốt. Giữ324 thẻ,350 câu và ID bài. Không seed/deploy, không áp dụng migration hoặc tuyên bố toàn track hết trùng.

Theo yêu cầu người dùng, lựa chọn API miễn phí cho AI assistant đã được ghi vào `review-progress.md` để xử lý sau; lô này không cấu hình key/provider hoặc thay fallback.
