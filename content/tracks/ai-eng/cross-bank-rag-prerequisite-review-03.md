# B2–B3: dạy đủ phần chuẩn bị của năm nháp RAG/LLM lô03

Sửa ba bài hiện có, không thêm bài hoặc đổi ID: [structured contracts](library/structured-contracts-eval.md), [retrieval worked example](library/retrieval-worked-example.md) và [cheatsheet RAG](library/vector-search-and-rag-cheatsheet.md). Bốn block Python mới và một block cosine được sửa đã chạy thật; bảy block cũ khác giữ nguyên. [Native receipt](practice/runtime-evidence/cross-bank-rag-prerequisite-review-03/native.json) ghi **49 ca biên** và **năm lượt chuyển fixture đề nháp sang hàm của bài học**. Không lấy oracle độc lập của đề thay bằng chứng code trong bài đã chạy.

## Từng phần sửa và lý do

| Bài/section | Trước | Sau | Ví dụ học khác fixture đề |
|---|---|---|---|
| Structured: exact-match | Nhắc exact-match/field score nhưng chưa có counterexample joint | Giữ alignment theo record, tính per-field, micro, exact-match; kiểm schema matrix và policy missing | Ba record/ba field: cùng 1/3 từng field nhưng exact 1/3 so với 0; đề dùng bốn record/hai field |
| Retrieval: cosine | Guard dimension/zero tối thiểu; NaN đi qua và trả NaN, giới hạn được ghi rõ | Chặn NaN/infinity/bool/text, phân biệt zero vector với score0; scale trước norm; integer vượt miền float báo lỗi | Vector mẫu vẫn giữ q=(1,0), score0.8; thêm orthogonal/âm/invalid và extreme finite |
| Retrieval: nDCG | Chỉ có MRR/relevance recall; cheatsheet liệt kê tên nDCG | Gain/discount/ideal/cutoff có công thức và ví dụ, IDCG0 trả None; ID unique/known và grade rõ | Ba tài liệu grade3/2/1 so thứ tự; đề hai tài liệu grade2/1 |
| Retrieval: packing | Định nghĩa/bằng chứng nhiều nguồn, chưa có phép chọn subset số nhỏ | Duyệt tập con, objective coverage riêng, budget đã trừ overhead, giữ mọi optimum bằng coverage | Cost5/3/3,budget6 chọn B+C; đề cost6/4/4,budget8 |
| Cheatsheet: p95 gộp | Có metric latency nhưng chưa dạy gộp population batch khác cỡ | Nearest-rank rõ, count từng request, không trung bình percentile; timeouts/censored policy riêng | Hai request80ms và18 request2ms, so p90/p95; đề10 request100ms và190 request1ms |

Cosine cũ được lưu nguyên trong before copy; native chạy lại và tái lập NaN trước khi xác nhận bản mới chặn input đó. Đây là nâng hợp đồng ví dụ đã tự ghi giới hạn, không sửa âm thầm receipt cũ để nhận trước đây đã có guard. Bốn block khác được thêm vào section thích hợp; không nhân bản thêm hàm cosine thứ hai hoặc chép nguyên đề vào bài.

## Kiểm chứng thực hành

Mỗi block được chạy với namespace riêng, không dựa biến notebook hoặc block trước. Hàm trong bài chạy lại trên đúng năm oracle đề: matrix X/Y, D1/D2/D3 có NaN, population200 request, nDCG grade2/1 và packing budget8. Kết quả khớp native đề lô03; bản nháp/đáp án/ID không đổi.

Ca biên gồm integer vượt miền float, NaN/infinity, dimension, zero/orthogonal/âm, vector finite rất lớn và subnormal; matrix rỗng/ragged/numeric-bool và record chỉ đúng một phần; nDCG unknown/duplicate ID, grade âm/bool, cutoff0, ideal0, nguồn tốt bị bỏ sót; latency rỗng/âm/bool/NaN, percentile sai miền/type, ties, thêm request chậm; packing zero budget, ID trùng, cost0, pool rỗng, nhiều optimum và chặn ví dụ quá12 chunk.

Packing là exhaustive oracle cho tập nhỏ, không thuật toán production trên corpus lớn. Token cost, relevance grade và latency đều giả định; chưa chạy tokenizer, embedding/ANN hoặc benchmark nhà cung cấp. Không kiểm quyền bằng metadata do LLM tự khai; quyền/truth là gate trước packing. Không có model call hoặc ghi DB ứng dụng/production.

## Render, ID và vị trí học

[Render receipt](practice/runtime-evidence/cross-bank-rag-prerequisite-review-03/render.json): **18 presentation Library**, ba viewport ×hai theme ×ba bài; headings/code khớp, không page error hoặc overflow ngang toàn trang, code/table có thể cuộn tới cuối. Đã xem cả ba ảnh mobile light. Đây là viewport emulation với GET fixture; chưa kiểm mọi hit target, sticky-overlay, thiết bị thật hoặc công nghệ hỗ trợ. Không có sơ đồ mới trong ba bài này.

Grading/UI của năm đề không chạy lại vì đề, Worker và Exam UI không đổi: tái dùng 50 probe body Worker/30 presentation đã đóng băng ở lô03, với SHA được kiểm lại và ghi receipt tham chiếu. Không nâng scope thành kiểm Worker HTTP/auth/D1 thật. [Map04](question-draft-assessment-map-04.md) bổ sung năm hàng, tổng47 proposal; graph vẫn3 hàng tùy chọn, không tính điều kiện bậc. App chưa cưỡng chế chapter/prerequisite, chưa ánh xạ đủ350 câu hiện hành.

Mốc đề xuất: exact-match sau `llm-eval-baseline` trước `llm-apps-checkpoint`; finite/nDCG sau `rag-chunk-retrieve`/`rag-eval-failures` trước `rag-checkpoint`; percentile/packing sau phần benchmark/budget và quyền trước `rag-data-checkpoint`. Map là kế hoạch lọc theo prerequisite, không làm domain test hiện tại tự có bộ lọc chapter.

324 ID thẻ,350 ID câu và ID bài giữ nguyên; cả47 ID đề xuất chưa áp dụng. [Catalog06](question-cross-bank-draft-progress-06.json) ghi18/42 target thêm đã có đề và chủ đề chuẩn bị được dạy; còn24 chưa có đề đầy đủ. Điều đó chưa chứng minh không còn trùng ý hoặc độ khó đã được hiệu chuẩn. Projection vẫn thiếu1 khó RAG và2 khó SQL nếu giữ quota.

## Thời lượng và trạng thái phát hành

Reading metadata ba bài tăng từ35+30+8=73 lên45+65+20=130 phút, tăng57 phút. Retrieval chia ba lượt20–25 phút. Thực hành riêng đã nêu ở retrieval45–75 phút và cheatsheet15–25 phút; dự trù thêm15–25 phút cho matrix/join case ID, tổng75–125 phút là ước lượng thiết kế, chưa đo với người học. Không cộng lần hai vào giờ bậc rồi nhận bảng66 lesson đã khớp; cần hiệu chỉnh tổng sau khi chốt đề/thẻ.

Đợt `644a097` trước đó đã deploy phiên bản trước của các bài liên quan. Ba bản sửa trong lô này **chưa commit/seed/deploy**. Không đổi live stem/ID hoặc coi nội dung đã lên production. Chuỗi teaching được nối bằng transition mới, giữ nguyên before copies, receipt và guard của các lô trước.
