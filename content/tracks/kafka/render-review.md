# kafka — kiểm render nội dung hiện có

Ngày 2026-12-04. Lượt này sửa lỗi trình bày được đo trên app, không thay blueprint đang chờ duyệt và không sinh bài/câu mới.

## Lỗi trước sửa và thay đổi

kafka-event-flow có hai lỗi: nhãn other keys đè Partition 0 và Consumer chồng Data sink. Đã chuyển nhãn thành note ở bước phân partition và đưa Consumer từ x=80 sang x=76. Không đổi key, tên node, hướng cạnh, flow, nội dung body, check hoặc ID. Hai bài library không sửa.

Lần chạy đầu có **18 lượt phát hiện hình học**, lặp theo bước/chế độ. Đây không phải 18 lỗi nguyên nhân độc lập. Bằng chứng lỗi giữ ở `practice/runtime-evidence/initial-all-diagrams/render-results.json`.

## Độ phủ đạt sau sửa

| Hạng mục | Độ phủ |
|---|---:|
| Learn | 2 bài / 10 step |
| Toàn bộ step × desktop/mobile/dark | 30 trạng thái duy nhất |
| Motion bình thường | 2 bài |
| Library × desktop/mobile/dark | 2 bài / 6 lượt |
| ID thẻ đã đối chiếu | 25; thay đổi 0 |
| ID câu đã đối chiếu | 12; thay đổi 0 |

Đã kiểm đúng tập mọi lesson/bước/chế độ, hash nguồn, số node/cạnh theo show, chữ trong hộp, node/nhãn chồng nhau, viewBox, tràn ngang trang, lỗi JavaScript và chấm chuyển động. Bằng chứng cuối đều khớp source hiện hành.

Nội dung API lấy từ YAML/Markdown qua browser route interception; dùng React/CSS/SVG thật tại `127.0.0.1:4182`. Các PUT progress chỉ được trả bằng fixture, không ghi D1. Library chỉ có GET. Không gọi API AI hoặc nền tảng dữ liệu thật.

Các file nguồn sửa trong lô:

- `learn/kafka-event-flow.yaml`.

## Bằng chứng

- `practice/runtime-evidence/current-render-check.json`: kiểm đối chiếu nguồn và độ phủ.
- `practice/runtime-evidence/final-all-diagrams/render-results.json`: mọi bước ở cả ba chế độ.
- `practice/runtime-evidence/initial-library-render/article-render-results.json`: toàn bộ library.
- `practice/runtime-evidence/presentation-amendment.json`: bản nguồn/hash trước và sau sửa.
- `practice/runtime-evidence/render-validate.log` và `render-content-check.log` trong track dp600: validate/content:check toàn repo exit 0.

Đã xem contact sheet desktop kafka-event-flow sau sửa, thấy Consumer và Data sink tách nhau, nhãn other keys nằm ở note. Các ảnh còn lại được kiểm bằng DOM/SVG; không tuyên bố đã nhìn từng ảnh.

## Giới hạn và phần còn thiếu

Render đạt không chứng minh kiến thức đúng, lab chạy được trên Fabric/Kafka thật, câu hỏi hết trùng ý hoặc người học qua bậc. Chưa nghiệm thu toàn track. Kế hoạch theo bậc, câu hỏi cần bổ sung và các mốc học vẫn chờ bước blueprint/track point; các số kiểm kê ban đầu giữ để đối chiếu, không bị ghi đè.

Không seed/deploy. Code ứng dụng không đổi. Chỉ helper kiểm render dùng chung có thêm tùy chọn `--all-dark-steps`, để kiểm mọi bước dark thay vì chỉ bước cuối; mặc định cũ giữ nguyên.
