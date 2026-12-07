# Năm đề RAG/LLM xuyên bank, lô 03 — chưa áp dụng

Lô này soạn đủ đề, bốn lựa chọn, đáp án, giải thích và oracle cho LLM #37 cùng RAG #50/#47/#10/#49. Đây là năm target trong ledger xuyên bank đã lập, không thêm câu vào bank. Giữ canonical lần lượt Ops #1, Ops #28, Ops #48, Ops #23 và Safety #8; các câu cũ không sai về sự thật chỉ vì bị thay. Mục đích là bỏ phép kiểm lặp và đánh giá một thao tác khác có thể chạy, tính và giải thích được.

[Bản đề JSON](question-cross-bank-drafts-03.json) là nguồn đầy đủ; [native receipt](practice/runtime-evidence/question-cross-bank-drafts-03/native.json) ghi năm oracle và **52 ca biên**. Chưa sửa bài giảng hoặc bank trong lô này. Năm chủ đề chưa có đủ phần chuẩn bị để đưa vào checkpoint; không lấy tên metric có sẵn làm bằng chứng đã dạy phép tính.

| Target | ID cũ | ID đề xuất | Difficulty | Giữ kỹ năng cũ ở |
|---|---|---|---|---|
| LLM #37 | `s_6bcfce2314969d99` | `s_e4f65fec638eaec8` | 2 → 2 | Ops #1 |
| RAG #50 | `s_3135a49bce3277db` | `s_4d0f4c2c5e87e141` | 3 → 2 | Ops #28 |
| RAG #47 | `s_9b09d88eaff23167` | `s_17dc45904bb23a20` | 2 → 2 | Ops #48 |
| RAG #10 | `s_3a00291e231513aa` | `s_60dd9a0f2b35c0e0` | 3 → 3 | Ops #23 |
| RAG #49 | `s_e42dee71366b4335` | `s_6274b5a2596c511f` | 3 → 3 | Safety #8 |

## Từng phép kiểm và ranh giới trùng ý

**LLM #37 — giữ alignment của field theo record.** X và Y cùng accuracy 50% cho mỗi field, micro 4/8, nhưng exact-match lần lượt 2/4 và 0/4. LLM #33 hỏi báo metric theo từng trường và mẫu số; đề mới buộc đọc joint correctness trên cùng record. Không thể nhân hai marginal nếu chưa có giả định độc lập. Native kiểm hoán vị record, perfect/all-fail và từ chối matrix rỗng/ragged hoặc số 0/1 giả làm bool. Trước `llm-apps-checkpoint`, cần một ví dụ giữ case ID và policy missing/refusal/timeout trong bài structured contracts; không ghép field đúng từ ca khác.

**RAG #50 — validity trước ranking.** D1 vuông góc query có cosine 0 hợp lệ; D2 chứa NaN bị loại `non_finite_vector`; D3 là zero vector bị loại `zero_vector`. RAG #44 và Ops #28 nói tương thích encoder/index khi phát hành/rollback, không thay phép kiểm tọa độ này. Native chạy trực tiếp hàm cosine đầu bài retrieval hiện tại: nó trả NaN cho D2, đúng với giới hạn bài đang ghi nhưng chưa đáp ứng contract đề mới. Oracle có guard riêng, có scaling để kiểm vector cực lớn/cực nhỏ mà không nhầm overflow/underflow thành validity. Không nhận oracle riêng là bản sửa bài học. Cần bổ sung finite guard trước `rag-checkpoint`; [Python math.isfinite](https://docs.python.org/3.14/library/math.html#math.isfinite) kiểm khác biệt giữa finite, infinity và NaN.

**RAG #47 — gộp population, không gộp p95.** Gộp 10 request 100 ms và 190 request 1 ms: nearest-rank p95 tại vị trí 190/200 bằng 1 ms. Trung bình hai p95 là 50.5, trung bình có trọng số là 5.95, đều không phải percentile này. Thêm một request chậm làm rank 191/201 và p95 100; vẫn phải báo 10 request chậm/max ngay trong fixture gốc. Ops #19 kiểm định nghĩa, #25 kiểm suy luận từ mẫu nhỏ, #48 kiểm điều kiện benchmark; đề mới buộc tái tính phân vị khi batch khác cỡ. B3 cần dạy phép gộp trước `rag-data-checkpoint`, không ngầm mượn bài B6. [NumPy percentile](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html) liệt kê nhiều phương pháp, mặc định linear; đề này chốt nearest-rank, không gọi nó là mặc định chung. Không chạy benchmark vector DB thật.

**RAG #10 — graded ranking khác first hit.** Với gain 3/1 và discount d=1/log2(3), ideal DCG là 3+d. A xếp L/H có DCG 1+3d, nDCG ≈0.79670758; B xếp H/L đạt 1. Cả hai có reciprocal rank 1. Native kiểm cutoff 1, ranking rỗng, grade bằng nhau, ideal bằng 0 trả undefined theo policy, ID không biết/trùng và grade âm. Đây không phải câu hiệu chuẩn judge như canonical Ops #23. Trước `rag-checkpoint`, cần dạy gain/discount/ideal/cutoff và tie policy. [sklearn nDCG](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.ndcg_score.html) chuẩn hóa discounted gain; không mặc định mọi thư viện tự đổi grade thành `2**grade-1`. Ví dụ này dùng stdlib, không bắt người học cài sklearn.

**RAG #49 — chọn subset dưới budget.** Duyệt cả tám subset xác nhận B+C là nghiệm duy nhất tại budget 8: cost 8, phủ price/refund. Greedy theo score lấy A chỉ phủ price, A+B vượt budget. Tại budget 4 có hai nghiệm đồng hạng B/C; budget 10 có cả A+B và B+C cùng coverage, vì objective không hề yêu cầu cost nhỏ nhất. Claim lặp không tăng coverage. RAG #30 chỉ nhận diện context packing; Safety #8 kiểm gate độc lập điểm chất lượng; đề mới cần tính subset sau khi quyền/truth đã được kiểm. Cần ví dụ số trước `rag-data-checkpoint`. Đây là cost giả lập đã gồm overhead, không đo tokenizer hoặc kiểm enforcement quyền thật.

## Grading, render và giới hạn

[Grading receipt](practice/runtime-evidence/question-cross-bank-drafts-03/draft-worker-grading.json) ghi 50 probe trên body `grade`/`normalize` thực của Worker: bốn lựa chọn, null, ngoài miền, chuỗi, bool và array. [Render receipt](practice/runtime-evidence/question-cross-bank-drafts-03/draft-render.json) ghi 30 presentation của năm đề trên ba viewport và hai theme, so stem/options/explanation với fixture; không có page error hoặc overflow ngang toàn trang. Đã xem cả năm ảnh mobile light. Ảnh đề cuối cho thấy nút chat nổi che một đoạn explanation tại vị trí chụp; chưa sửa app trong lô này và không tuyên bố đạt kiểm occlusion/hit target.

Mọi API trong lượt render đều bị fixture intercept, không gửi ghi dữ liệu học hoặc gọi mô hình. Đây không phải kiểm Worker HTTP/auth/D1, thiết bị thật hay công nghệ hỗ trợ. [Before snapshot](practice/runtime-evidence/question-cross-bank-drafts-03/before.json) là mốc trước kiểm grading/UI bổ sung, không phải một teaching transition và không được thêm giả vào chuỗi bài giảng.

## Difficulty và tiến độ

| Domain | Hiện hành dễ/trung bình/khó | Projection nếu duyệt đủ 47 proposal |
|---|---|---|
| foundations | 35/15/0 | 34/16/0 |
| llm-basics | 24/13/3 | 22/15/3 |
| rag | 10/30/10 | 10/31/9 |
| text-to-sql | 8/24/8 | 8/26/6 |
| safety | 8/24/8 | 8/24/8 |
| agents | 5/20/25 | 5/20/25 |
| llmops | 5/20/25 | 5/20/25 |
| graph, tùy chọn | 3/12/15 | 3/12/15 |

Riêng RAG #50 giảm 3→2 vì chỉ áp dụng contract input trên ba vector nhỏ. Nếu giữ quota hiện có, projection RAG thiếu một câu khó, SQL thiếu hai; không nâng nhãn cho đủ tỷ lệ. Chưa đo độ khó thực với người học. Chưa áp dụng projection vào YAML hoặc seed.

Sau lô này **18/42 target thêm đã có đề đầy đủ**, còn **24** (22 duplicate replacement và 2 scope revision). Cộng 29 nháp ban đầu là **47 proposal** chưa duyệt/áp dụng; 13/18 target thêm có phần chuẩn bị đã dạy, năm mới chưa đủ. Map03 vẫn chỉ ánh xạ 42 proposal đã đối chiếu, không tự mở thành 47 hàng. Rà exact stem/ID không chứng minh hết trùng ý trong 61.075 cặp toàn bank. Toàn track chưa nghiệm thu.

Đợt phát hành `644a097` trước lô này đã đưa 9 bài và 2 concept hoàn thiện lên production; các flag chưa seed/deploy trong receipt cũ mô tả lúc review. Lô năm đề mới này chưa commit, chưa áp dụng, chưa seed/deploy và không được gộp vào lần phát hành đó.
