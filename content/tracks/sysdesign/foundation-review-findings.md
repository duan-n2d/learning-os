# System Design — review hai bài nền tảng hiện có

Phạm vi ngày 2026-12-04: đọc toàn bộ `request-lifecycle` (8 step/2 check) và
`latency-throughput` (8 step/3 check), đối chiếu câu đầu của domain foundations.
Chưa sửa bài/câu, chưa review cả bậc hoặc toàn bộ 30 learn. Đây là phát hiện để
sửa sau khi chốt blueprint, không phải bài giảng mới đã phát hành.

| Bài / chỗ | Nhận xét chi tiết | Cách sửa cần thực hiện |
|---|---|---|
| Request lifecycle, learn goal và check 1 | DNS → TCP → TLS → HTTP là mô hình HTTPS trên TCP. Check chỉ ghi HTTPS/TLS 1.3, thiếu điều kiện TCP; HTTP/3 dùng QUIC nên không thể áp công thức hai bắt tay riêng cho mọi HTTPS | Ghi mô hình HTTP/1.1 hoặc HTTP/2 qua kết nối TCP mới, không early data/resumption. Giữ HTTP/3 như đối chiếu giới hạn, không bắt người mới học giao thức sâu trước bài này |
| Cùng bài, số ms DNS/cache/database | Các mức “vài chục ms”, “dưới 1 ms” và “chậm nhất khi tải tăng” dễ thành cam kết chung | Đánh dấu số minh họa theo môi trường và cách đo; thêm một trace giả có bảng DNS/connect/TLS/server/transfer. Phân biệt thời gian cache hit với thời gian toàn request |
| Cùng bài, cache hit | “Có thì xong, không đụng database” đúng cho đường đọc dữ liệu đã mô tả, chưa đủ để mô tả mọi bước xác thực hoặc side effect của request | Giới hạn vào dữ liệu product:42 trong ví dụ; giải thích các việc khác của app vẫn có thể cần nguồn khác |
| Latency/throughput, Little | L được gọi là request “đang xử lý”, sau đó gợi như số thread/worker. L của hệ gồm cả chờ và thực thi; cần cùng boundary với W và tốc độ hiệu dụng, nêu điều kiện trung bình/hệ ổn định | Dùng “request đang ở trong hệ”; tách in-flight, queue và executing. Không suy số thread bắt buộc chỉ từ L=λW |
| Cùng bài, fan-out | 1−0,99^100≈63% chưa ghi giả thiết độc lập và cùng ngưỡng chậm, cùng một kiểu chờ toàn bộ nhánh | Nêu giả thiết của phép nhân. Đối chiếu trường hợp các nhánh chậm hoàn toàn cùng lúc: xác suất ít nhất một nhánh chậm chỉ 1%, dù mỗi nhánh vẫn chậm 1% |
| Cùng bài, utilization | Gần 100% thường gây xếp hàng mạnh khi thời gian đến/xử lý biến thiên, nhưng không là định luật cho mọi trace xác định | Giới thiệu đây là xu hướng trong mô hình có variability; không dùng một con số utilization để dự đoán mọi hệ thống |
| Cùng bài, p99 và SLO | p99 không phải độ trễ tệ nhất tuyệt đối hoặc của mọi người dùng; một request nhiều bước/người dùng nhiều request không đồng nghĩa tỷ lệ user chậm bằng tỷ lệ request chậm | Giữ định nghĩa phân vị và khoảng quan sát. Chọn chỉ số theo yêu cầu, không dạy “luôn p99 thay mean” như quy tắc thay thế mọi phép đo |

## Phép kiểm đã chạy

`practice/check_foundation_assumptions.py` dùng số hữu tỷ và trace tổng hợp,
không đo máy chủ thật hoặc mạng thật:

- 100 request có thời gian ở trong hệ 0,1 giây, trong đó thực thi 0,05 giây.
  Cửa sổ quan sát 5,05 giây bắt đầu/kết thúc rỗng: L hệ ≈1,9802 và L thực thi
  ≈0,9901. L=λW đúng chính xác với cùng boundary; hai đại lượng không thể được gọi
  cùng là số request đang thực thi. Đây là phép kiểm trace hữu hạn, không giả làm
  một đo đạc steady-state production.
- 100 nhánh, mỗi nhánh có xác suất chậm 1%: độc lập cho khoảng 63,3968%; chậm hoàn
  toàn tương quan cho 1%. Phản ví dụ xác định cho thấy không thể bỏ điều kiện độc
  lập khỏi công thức đang dạy.
- Quorum tối thiểu cho N=2..7 đều có giao nhau, cả N chẵn và lẻ. Kiểm tổ hợp này
  không chứng minh toàn bộ Raft đúng; nó chỉ bác suy luận rằng giao majority đến
  từ riêng tính lẻ của số node.

Bằng chứng: `practice/runtime-evidence/foundation-assumption-check.json`, kèm
hash ba file nguồn được đọc. Không thay stem/ID của câu foundations đầu tiên;
nếu cần làm rõ stem, phải lập old→new và xin duyệt trước khi áp dụng.

## Nguồn chính thức/ban đầu đã đối chiếu

- [RFC 9114](https://www.rfc-editor.org/rfc/rfc9114.html): HTTP/3 dựa trên QUIC;
  làm cơ sở giới hạn mô hình request đang mô tả TCP.
- [The Tail at Scale — Google Research](https://research.google/pubs/the-tail-at-scale/):
  tài liệu của tác giả về khuếch đại đuôi khi fan-out; các con số phản ví dụ ở trên
  do script tự tính, không phải số đo sao chép từ nghiên cứu.
- [Queueing relationships — giáo trình tại MIT, mục 4.4](https://web.mit.edu/urban_or_book/www/book/chapter4/4.4.html):
  phân biệt số khách trong hệ, tốc độ và thời gian ở trong hệ. Script kiểm cùng
  boundary trên trace; chưa chạy mô hình hàng đợi mạng sản xuất.

Các nhận xét về số ms, cache hit và lựa chọn SLO là đánh giá phạm vi của ví dụ
đang viết, chưa là benchmark độc lập. Không gán trạng thái kiến thức đã sửa hoặc
người học đã đạt cho hai bài này chỉ vì render chạy được.
