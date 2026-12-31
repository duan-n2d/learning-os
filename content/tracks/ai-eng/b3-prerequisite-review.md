# B3: metric truy hồi, encoder role và citation Unicode

Cập nhật sau B4: [hai bài SQL đã bổ sung](b4-prerequisite-review.md). Các số6/82 và phần SQL
còn thiếu bên dưới là trạng thái tại thời điểm B3. Receipt B3 giữ nguyên; checker chain hiện nối B1→B4.

Đã sửa hai bài RAG trong phạm vi ứng dụng LLM/Python đã duyệt. Không thêm bài mới, không đổi bank/deck/path, sơ đồ, stem/front hoặc ID. Năm đề nháp RAG vẫn ngoài ngân hàng câu hỏi; các ví dụ bài giảng dùng số liệu riêng và không phải kết quả benchmark model.

| Bài | Khoảng trống hoặc lỗi cũ | Sửa cụ thể |
|---|---|---|
| [Retrieval worked example](library/retrieval-worked-example.md) | Hàm cosine dùng zip có thể bỏ phần vector lệch chiều; chưa đủ encoder role, hai oracle recall, cutoff/mẫu số MRR | Thêm guard chiều; spy request document/query; code RRF dùng phân số và từ chối ID lặp; tách neighbor/relevance recall; MRR tính cả no-hit và kiểm cutoff |
| [Ingestion/ACL/freshness](library/ingestion-acl-freshness.md) | Citation chưa có đơn vị offset/normalization; summary lặp đoạn mở đầu | Thêm span nửa mở, code point khác UTF-8 byte, NFC/NFD, kiểm source/version/hash/giới hạn span; rút summary |

Không nhân đôi bài tổng quan data engineering; bài ingestion vẫn dẫn về `data-eng/rag-pipeline`. Các phần mới giải thích ranh giới ứng dụng cụ thể. Encoder E là hợp đồng giả định có input_type, không gán tham số này cho mọi provider. Cosine vẫn là hàm minh họa tối thiểu, chưa kiểm mọi vector NaN/Inf hoặc input không hợp kiểu.

## Kiểm chứng

[Native receipt](practice/runtime-evidence/b3-prerequisite-review/native.json) ghi **sáu block Python** trích nguyên từ hai Markdown và **20 ca biên** đạt:

- Cosine từ chối chiều lệch/vector 0; encoder spy từ chối role lạ và trace adapter đúng document/query.
- RRF đúng bảng hạng, từ chối ID lặp trong một danh sách và c âm; ID vắng ở một nhánh nhận đóng góp 0. Ca bằng điểm chỉ kiểm điểm, không tự nhận đã kiểm chính sách tie ordering.
- Ví dụ hai oracle cho neighbor recall=0.5 và relevance recall=1. MRR@3=4/9 trên ba query, gồm ca no-hit; hạ cutoff 2 cho 1/3. Ranking rỗng của câu có nguồn nhận 0, khác tập query rỗng/không có oracle relevant; input phạm vi sai và ID lặp bị từ chối.
- Citation cắt code point đúng A12; cắt UTF-8 cùng offset/NFD ra đoạn khác. Đổi source/version, normalization, đơn vị byte, start âm/boolean, end vượt giới hạn/float hoặc span rỗng đều bị từ chối đúng nhánh.

Không gọi model, embedding service hoặc ANN index thật trong lượt này. Metric được tính trên tập ID/nhãn giả lập; không suy ANN/retriever nào tốt hơn từ một fixture. Hash/integrity không chứng minh nguồn đáng tin, có quyền hay hỗ trợ khẳng định. Các kiểm ACL thu hồi và pipeline thật từ lô trước là bằng chứng lịch sử riêng, không nhận đã chạy lại ở đây.

[Render receipt](practice/runtime-evidence/b3-prerequisite-review/render.json): **12 presentation** của hai Library article trên 390×844, 844×390, 1440×1000, light/dark. So đủ heading và nguyên văn code, kiểm không overflow toàn trang và khung code cuộn ngang tới cuối. Đã xem hai ảnh mobile. API được intercept, chỉ cho GET; không D1/AI write. Chưa hit-test mọi overlay/control hoặc kiểm thiết bị thật/công nghệ hỗ trợ.

Lượt render đầu dừng vì bài retrieval thiếu link nguồn ngoài theo guard của helper; đã thêm link tài liệu `Fraction` dùng trong bài rồi chạy lại nguyên native/render trên bản cuối. Receipt native trước thay link giữ trong `initial-native/`, không dùng làm bằng chứng source cuối. Các logs ban đầu cũng được giữ; logs hiện hành là lượt `validate`/`content:check` sau sửa cuối, cả hai exit0.

## Thứ tự học và thời lượng

Phần vector cơ bản của bài retrieval đã được B2 dùng ở lesson embedding; các mục RRF/metric là phần B3, không yêu cầu đọc tất cả ngay từ B2. Các lesson B3 truy hồi đã dẫn bài này trước `rag-checkpoint`; ingestion có ở chương dữ liệu RAG trước `rag-data-checkpoint`.

Khi duyệt thay câu, Q32 encoder role/Q46 recall/Q43 RRF/Q41 MRR phải được đặt sau mục dạy tương ứng. Q45 span Unicode phải sau bài ingestion, không đưa vào checkpoint RAG đầu nếu người học chưa qua bài đó. App hiện lọc theo domain nên adoption còn phải kiểm assessment-map/danh sách chọn thủ công; lượt này không sửa checkpoint bằng câu chưa duyệt.

Ước lượng đọc: retrieval 15→30 phút, ingestion 10→20 phút, tổng 50 phút, tăng 25 phút. Retrieval nên chia thành các phiên: vector/role, RRF, rồi metric; không ép toàn bài vào một lesson 25 phút. Ước lượng thực hành bổ sung 30 phút metric/adapter và 20 phút citation, tách khỏi giờ đọc. Chưa đo thời gian người học hoặc tự cộng vào tổng blueprint có thể chồng hoạt động.

## Bằng chứng theo phiên bản

[Transition B3](practice/runtime-evidence/b3-prerequisite-review/transition.json) nối B2; [teaching chain](practice/runtime-evidence/teaching-review-chain.json) hiện có B1→B2→B3. So với card first-pass, 6/88 source bài học đổi, 82 còn nguyên byte. 324 ID thẻ, 350 ID câu, đường dẫn/ID bài giữ nguyên. Các receipt B1/B2 và bank/đề nháp không bị ghi lại.

```sh
python content/tracks/ai-eng/practice/check_teaching_review_chain.py
node content/tracks/ai-eng/practice/check_question_draft_ids.mjs
```

Không cộng 12 presentation của các phiên bản để nhận đã render lại mọi thẻ/câu/sơ đồ trên source cuối. Chưa áp dụng đề nháp, seed, commit hoặc deploy lô bài giảng. SQL còn phần chuẩn bị thiếu; audit semantic xuyên bank, quyết định 23 thẻ và nghiệm thu toàn track vẫn chưa hoàn tất.

Nguồn đối chiếu: [Python str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), [Unicode normalization](https://docs.python.org/3/library/unicodedata.html#unicodedata.normalize), [Fraction](https://docs.python.org/3/library/fractions.html). Encoder/metric oracle trong bài được định nghĩa rõ theo fixture, không viện nguồn để biến quy ước ví dụ thành bảo đảm của mọi dịch vụ.
