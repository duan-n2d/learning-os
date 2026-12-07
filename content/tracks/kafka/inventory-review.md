# Kafka cho Data Engineer — Bước 0: kiểm kê

Ngày 2026-12-04. Đây là kiểm kê nguồn và khoảng thiếu, chưa phải nghiệm thu nội dung hoặc blueprint mới. Không sửa deck, câu hỏi, library, learn hoặc path trong đợt này; không seed/deploy.

## Tổng quan và mốc ID

**1 deck / 25 thẻ; 12 câu; 2 library; 2 learn / 10 step.** Path có 6 chapter / 11 lesson / 275 phút học khai báo. Chưa có dự toán giờ thực hành riêng đã được review.

Có **25 ID thẻ** và **12 ID câu** duy nhất. Lưu văn bản, hash từng file và ID ở `practice/runtime-evidence/initial-inventory.json`. ID câu neo theo domain cấp file như seed; retag domain từng câu không đồng nghĩa đổi neo file.

Trùng front chuẩn hóa: **0 nhóm**; trùng stem chuẩn hóa: **0 nhóm**. Đây là so khớp chính xác sau bỏ khác biệt hoa/thường và khoảng trắng, chưa phải review trùng ý.

## Deck

| Deck | Thẻ |
|---|---:|
| `kafka-data-engineering-foundations` | 25 |

## Domain và difficulty

| Domain | Dễ/TB/khó | Tổng | Single/multi/text/essay | Trọng số app |
|---|---:|---:|---:|---:|
| `kafka-foundations` | 3/6/3 | 12 | 10/1/1/0 | Chưa khai báo |

Tổng dễ/TB/khó: **3/6/3**. Difficulty hiện là nhãn biên soạn, chưa đo bằng dữ liệu người học. Chưa chọn tỷ lệ/số câu mục tiêu theo bậc ở Bước 0.

## Chapter và toàn bộ lesson path

| Chapter | Lesson | Phút | Checkpoint theo quy ước |
|---|---|---:|---|
| `fundamentals` | `kafka-architecture`, `kafka-retention-compaction` | 50 | Chưa có |
| `ingestion` | `kafka-connect-debezium`, `kafka-sinks-lake` | 50 | Chưa có |
| `contracts` | `kafka-schema-registry`, `kafka-schema-evolution` | 50 | Chưa có |
| `processing` | `kafka-stream-processing` | 25 | Chưa có |
| `reliability` | `kafka-delivery-semantics`, `kafka-lakehouse` | 50 | Chưa có |
| `operations` | `kafka-local-cloud`, `kafka-cdc-portfolio` | 50 | Chưa có |

## Library

| Bài | Phút khai báo | Concept đã gắn |
|---|---:|---|
| `kafka-delivery-semantics` | 9 | `data/kafka`, `data/exactly-once`, `data/idempotency` |
| `kafka-roadmap-for-data-engineers` | 10 | Chưa gắn |

## Learn

| Bài | Phút khai báo | Step | Câu check |
|---|---:|---:|---:|
| `kafka-cdc-contracts` | 12 | 5 | 1 |
| `kafka-event-flow` | 10 | 5 | 2 |

Không cộng cơ học phút learn/library vào phút path: có thể các bài được đọc trong cùng buổi. Cần blueprint xác định thời gian học và thực hành trước khi đưa tổng giờ cho người học.

## Khoảng thiếu và giới hạn đã xác định

- 12 câu đều mang domain kafka-foundations, trong khi 11 lesson dùng fundamentals/ingestion/contracts/processing/reliability/operations. Các tên này không có câu tương ứng; track chưa có exam blueprint khai báo domain.
- Đã gọi thân hàm createExam thật trong VM, dùng pool từ nguồn và DB adapter trong bộ nhớ: sáu filter theo tên domain path đều trả lỗi 400; filter kafka-foundations và không filter đều chọn được 10 câu. Đây là kiểm worker bằng fixture, không phải bằng chứng nút trên UI đang gọi sáu tên này.
- Chưa sửa taxonomy/domain. Phương án sau blueprint có thể thêm domain trên từng câu để giữ neo ID file kafka-foundations, hoặc thống nhất domain path; phải chọn theo tác vụ và phủ kiến thức, không retag toàn bộ câu cho có đủ sáu nhóm.
- Sáu chapter mới có guide ngắn; hai library và hai learn không đủ để tự khẳng định sáu chặng đều có bài giảng chi tiết. Thiếu lab tự chứa cho CDC, schema compatibility, sink, window và vận hành; chưa có kiểm thực hành thực tế trong đợt kiểm kê.
- Các checkpoint, mốc bậc và chuỗi mini-project cần dựng bằng cấu trúc hiện có; tách rõ lab cục bộ với connector/dịch vụ có điều kiện môi trường. Chưa chốt số câu cần thêm trước khi ánh xạ mục tiêu từng bậc.

Bằng chứng domain: `practice/runtime-evidence/domain-filter-check.json`. Script kiểm thân worker thật, không gọi API ngoài hoặc ghi database thật.

## Link và nguồn chưa kiểm

Đã đối chiếu tồn tại 0 tham chiếu nội bộ; không có link nội bộ thiếu đích. Registry có 4 concept được tham chiếu, thiếu đích: 0.

Direct GET: 20/21 URL nguồn trả 200; 1 cần kiểm lại; 0 host ví dụ không truy cập. Kết quả có thời điểm và URL đích ở `practice/runtime-evidence/source-links.json`. HTTP 200 không chứng minh tính đúng của tài liệu hoặc ví dụ.

URL cần kiểm lại:

- https://nightlies.apache.org/flink/flink-docs-stable/docs/connectors/datastream/kafka/

## Bước tiếp theo

Trình duyệt kiểm kê Bước 0, sau đó mới lập blueprint và track point theo 4–6 bậc. Giữ tối đa nội dung, thêm kiến thức thiếu trước chỗ cần dùng, ghi rõ tiêu chí thực hành và từng bài cần ôn. Chưa có bậc nào được đánh dấu review hoàn tất trong đợt kiểm kê này.
