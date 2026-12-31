# Review 44 thẻ đánh giá, LLMOps và dữ liệu vận hành

Đọc và sửa back/example của 44 thẻ `ai-career-llmops`, giữ front, deck, thứ tự,
reading, tags và ID. Sau lô này đã review 299/324 thẻ, còn 25 graph tùy chọn.
Đây là first pass từng thẻ, chưa nghiệm thu toàn track hoặc xác nhận không còn trùng ý.

## Sửa kiến thức chính

- Offline eval không chỉ diễn ra trước deploy; online feedback giảm không tự chứng minh
  nguyên nhân là release. Golden set cần review nhãn/quyền/version, không phải mọi bug
  đều được thêm tự động hoặc cứ nhiều ca là tốt.
- Held-out không còn độc lập nếu kết quả đã dùng để tune. Recall, hit, recall ANN và MRR
  dùng đơn vị/mẫu số khác nhau. MRR cần no-hit/cutoff/tie; first hit không đo đủ nhiều nguồn.
- Faithfulness, factual correctness và relevance là ba chiều khác nhau. Nguồn sai vẫn có thể
  hỗ trợ một claim sai. Judge/model khác họ hoặc rubric thang ngắn chưa bảo đảm ít bias hơn.
  Đảo A/B rồi bỏ mọi cặp bất đồng có thể khiến tập giữ lại rỗng, không là chấm hoàn hảo.
- Trace có thể thiếu do instrumentation/sampling/export. Không suy thiếu span là bước chưa chạy,
  hoặc có source ID là đã biết nguyên nhân câu trả lời sai. Span song song không cộng thời gian
  như một chuỗi tuần tự; không mặc định ghi đủ token/payload.
- Chi phí mỗi task thành công tính tổng chi phí trong scope, cả retry và task thất bại,
  chia số task thành công không đếm lặp. Nếu mẫu số 0 thì ghi không xác định, không gán 0.
  Prefix cache có phí/điều kiện khác response cache; không hứa write đầu tiên luôn tiết kiệm.
- TTFT khác first byte/metadata và completion time. P95 phụ thuộc phương pháp/cỡ mẫu/cửa sổ,
  không là worst-case hoặc bảo đảm cho từng người. Model routing phải tính cả nhánh lỗi/fallback.
- Content hash không thay phiên bản model/parser/chunk/policy. Incremental pipeline cần xử lý
  tín hiệu xóa, event đến muộn, quyền thu hồi và cache. SLA/SLO cần scope đường phục vụ,
  không chỉ timestamp upsert/index.
- Approval gắn đúng actor/action/recipient/version; người duyệt không thay quyền backend.
  Bỏ các hứa hẹn nghề nghiệp như portfolio 60 câu luôn hơn demo khác, AI/ML role tách tuyệt đối,
  hoặc đi từ DA/DE tự có năng lực AI. Dữ liệu giả hợp lệ vẫn dùng được để minh chứng dự án.

## Review từng thẻ

| Deck / thẻ | Front | Nhận xét nội dung cũ / sửa | Trường đổi |
|---|---|---|---|
| ai-career-llmops / 1 | LLMOps | Giữ định nghĩa đúng; thêm dữ liệu, quyền và config vào bộ artifact, ví dụ đích kèm dịch Việt. | back, example |
| ai-career-llmops / 2 | Offline evaluation | Offline không chỉ chạy trước deploy và bộ ca không bất biến mãi; thêm version, điều kiện so và giới hạn tổng quát hóa. | back, example |
| ai-career-llmops / 3 | Online evaluation | Thêm mẫu số, workload và nhiễu; không suy quan hệ nhân quả chỉ từ feedback giảm sau release. | back, example |
| ai-career-llmops / 4 | Golden set | Bỏ mặc định set phải nhỏ hoặc mọi bug tự thêm; cần quyền dữ liệu, review nhãn và bộ nghiệm thu độc lập. | back, example |
| ai-career-llmops / 5 | Regression test (cho LLM) | Thêm so theo ca/nhóm, gate an toàn, chi phí và latency; tổng điểm tăng không bù regression nghiêm trọng. | back, example |
| ai-career-llmops / 6 | Held-out set | Bỏ tỷ lệ 30% như mặc định; giữ giao thức độc lập và ghi nghi trùng Test split B1, chưa xóa/gộp. | back, example |
| ai-career-llmops / 7 | Recall@k | Giữ recall/hit/ANN riêng, thêm oracle, ID trùng và ca không có evidence đúng; ghi trùng mục tiêu với thẻ B3. | back, example |
| ai-career-llmops / 8 | MRR (Mean Reciprocal Rank) | Thêm mẫu số, no-hit, cutoff/tie và ví dụ MRR tính tay; first hit không đo đủ nhiều nguồn. | back, example |
| ai-career-llmops / 9 | Faithfulness (groundedness) | Giữ unsupported khác incorrect; thêm nguồn lỗi thời, đơn vị claim và giới hạn judge, không áp migration cũ. | back, example |
| ai-career-llmops / 10 | Answer relevance | Thêm phản ví dụ ngày giao hàng/hoàn tiền; relevance không thay completeness, correctness hoặc faithfulness. | back, example |
| ai-career-llmops / 11 | LLM-as-judge | Bỏ số 50 như bảo đảm hiệu chuẩn đủ; nhãn người cũng cần review và kiểm bất đồng theo nhóm. | back, example |
| ai-career-llmops / 12 | Position bias (judge) | Sửa chỉ giữ cặp nhất quán thành phải báo coverage/bất đồng; tập giữ lại rỗng không có accuracy hoàn hảo. | back, example |
| ai-career-llmops / 13 | Verbosity bias | Câu dài thắng riêng lẻ chưa chứng minh bias; kiểm chất lượng tương đương, không hứa rubric ngắn tự sửa được. | back, example |
| ai-career-llmops / 14 | Self-preference bias | Đổi họ model không bảo đảm hết self-preference; kiểm có che nguồn và đối chiếu nhãn đã review. | back, example |
| ai-career-llmops / 15 | Rubric | Thang nhị phân không mặc nhiên hơn thang 1–10 có mô tả rõ; thêm mức điểm, abstain và đơn vị claim. | back, example |
| ai-career-llmops / 16 | Trace và span (LLM) | Sửa trace luôn đầy đủ request; thêm sampling, export, topology và thời gian span song song, không lưu secret mặc định. | back, example |
| ai-career-llmops / 17 | Observability (ứng dụng LLM) | Có trace chưa chứng minh nguyên nhân; thiếu span chưa chứng minh bước không chạy, cần đối chiếu coverage. | back, example |
| ai-career-llmops / 18 | Prompt versioning | Versioning cần bộ artifact tương thích; quay riêng prompt không quay dữ liệu, quyền hoặc external effect. | back, example |
| ai-career-llmops / 19 | Canary release | 5% chỉ là minh họa; xét workload, đơn vị phân bổ, gate và rollback, không suy nhân quả từ trung bình. | back, example |
| ai-career-llmops / 20 | Cost per successful task | Sửa tử số/mẫu số: tính cả retry và task thất bại, chia task thành công duy nhất; giá chỉ là đơn vị giả. | back, example |
| ai-career-llmops / 21 | Prompt caching | Bỏ bảo đảm cache luôn rẻ/nhanh; kiểm usage và điều kiện API, tách prefix cache khỏi response cache. | back, example |
| ai-career-llmops / 22 | Model routing | Model nhỏ/lớn không luôn tương ứng rẻ/tốt; tính lỗi router, fallback và toàn chi phí tác vụ. | back, example |
| ai-career-llmops / 23 | Time to first token (TTFT) | Tách first byte/metadata khỏi token đầu ra; nêu clock và completion latency, không hứa streaming giảm suy luận. | back, example |
| ai-career-llmops / 24 | Latency p95 | P95 phụ thuộc phương pháp, cỡ mẫu và cửa sổ; không là worst-case hoặc SLA cho mọi người dùng. | back, example |
| ai-career-llmops / 25 | Guardrails | Giữ nhiều lớp theo threat model; thêm quyền runtime và FPR/FNR, schema-pass không là safety-pass. | back, example |
| ai-career-llmops / 26 | Prompt injection | Giữ ranh giới chỉ dẫn/authority và giảm hậu quả; không tự áp migration Prompt injection đang chờ. | back, example |
| ai-career-llmops / 27 | Indirect prompt injection | Nguồn được phép đọc vẫn có thể chứa chỉ dẫn trái quyền; quyền đọc khác quyền làm theo dữ liệu. | back, example |
| ai-career-llmops / 28 | Red teaming | Thêm phạm vi thử được phép, dữ liệu giả và cách tái hiện; không tìm ra lỗi chưa chứng minh không còn lỗi. | back, example |
| ai-career-llmops / 29 | False positive của guardrail | Thêm mẫu số FPR/FNR; phân biệt tỷ lệ trên ca hợp lệ với phần chặn sai trong số bị chặn. | back, example |
| ai-career-llmops / 30 | Human-in-the-loop | Approval gắn actor/action/recipient/version và còn hiệu lực; human không thay quyền backend hoặc luôn đúng. | back, example |
| ai-career-llmops / 31 | Embedding pipeline | Bổ sung quyền, version, tín hiệu xóa và kiểm đường serving; lịch chạy hourly không chứng minh freshness. | back, example |
| ai-career-llmops / 32 | Incremental re-embedding | Content hash chưa đủ khi encoder/parser/chunk/metadata đổi; phân biệt cập nhật metadata với re-embedding. | back, example |
| ai-career-llmops / 33 | Content hash | Sửa same hash luôn khỏi gọi embed; xét chuẩn hóa, config, quyền và collision, không gộp tenant bằng hash. | back, example |
| ai-career-llmops / 34 | Đổi mô hình embedding | Giữ hợp đồng encoder tương thích; thêm metric, preprocess và cutover/rollback tôn trọng quyền/xóa hiện hành. | back, example |
| ai-career-llmops / 35 | Freshness SLA (RAG) | Tách SLA/SLO và cửa sổ; đo từ sự kiện nguồn tới query/cache thực dùng, không chỉ timestamp index. | back, example |
| ai-career-llmops / 36 | Lineage cho câu trả lời | Lineage cần evidence/span/version/coverage; ID không tự chứng minh hỗ trợ claim hoặc quan hệ nhân quả. | back, example |
| ai-career-llmops / 37 | ACL trong metadata (RAG) | Filter retrieval chưa bảo vệ toàn luồng; kiểm provenance quyền và thu hồi qua parent/rerank/cache/output. | back, example |
| ai-career-llmops / 38 | PII trong vector store | Vector có thể giữ hoặc cho suy ra PII, không phải lúc nào cũng có PII; mask/mã hóa không chứng minh ẩn danh. | back, example |
| ai-career-llmops / 39 | Ma của tài liệu cũ (stale chunk) | Xóa theo doc_id đơn thuần chưa đủ; kiểm event ordering, stale cache, tránh xóa bản mới hoặc làm sống lại bản cũ. | back, example |
| ai-career-llmops / 40 | AI Engineer | Định nghĩa theo phạm vi track; AI/ML/software/data roles có thể chồng nhau, không đưa khẳng định tuyển dụng hiện thời. | back, example |
| ai-career-llmops / 41 | Data Engineer (so với Data Analyst) | Giữ so vai trò có điều kiện; chất lượng/ngữ nghĩa/quyền dữ liệu là trách nhiệm chung, không chỉ của DE. | back, example |
| ai-career-llmops / 42 | Portfolio project có đo lường | Bỏ hứa 60 câu luôn hơn demo khác; dữ liệu giả hợp lệ, baseline và tái lập quan trọng hơn số lượng ca. | back, example |
| ai-career-llmops / 43 | T-shaped skills | Giữ ẩn dụ chiều sâu/chiều rộng; lộ trình DA→DE không tự chứng minh năng lực AI. | back, example |
| ai-career-llmops / 44 | Chuyển nghề dần trong công việc hiện tại | Giữ dự án nhỏ có phép và số đo; pilot LLM không là bước bắt buộc hoặc bảo đảm chuyển nghề. | back, example |

## Thực hành có bằng chứng

[Native receipt](practice/runtime-evidence/b6-card-review/native-references.json) có 16 nhóm:

- [Reference regression suite](practice/runtime-evidence/b6-card-review/bound-regression-suite.json):
  145 kiểm trên implementation bài thực hành; cố ý đổi giá trị semantic để phát hiện regression,
  rollback về replay gốc và kiểm trace không chứa raw fixture payload. Không gọi provider/model.
- Recall 1/2, hit 1; MRR `(1 + 1/2 + 0)/3 = 0,5`; ID lặp không đếm thêm evidence.
  Các nhãn relevance/claim được viết tay cho fixture, không là classifier hoặc judge thật.
- Tập pair nhất quán rỗng không có retained accuracy. Toy length-only selector cho thấy thiết kế
  negative control, không đo bias thật của model. FPR 2/10 và FNR 1/5 cùng bằng 20%,
  khác tỷ lệ chặn 6/15 hoặc phần chặn sai 2/6 trong số đã chặn.
- Tất cả attempt tốn 12 đơn vị, 4 task thành công nên chi phí là 3; bỏ chi phí task thất bại
  cho số sai 1,75. Mẫu số đếm task duy nhất dù task A có retry.
- Giá giả: cache write 1,90, read 0,60, không cache 1,40. Write đầu đắt hơn nhưng hai request
  đủ điều kiện có tổng 2,50 so với 2,80. Không có giá hiện hành hoặc cache hit/latency provider thật.
  Usage mẫu gồm read 80, write 10, input 10, tổng input 100.
- Routing thử nhánh 0,1 rồi fallback 0,4 tốn 0,5, hơn gọi thẳng 0,4 trong fixture.
  Sự kiện metadata ở 20 ms khác token trả lời đầu ở 80 ms và hoàn tất ở 200 ms;
  đây là timeline được tạo, không đo TTFT của một model.
- Hai mẫu 20 ca có mean 595→345 nhưng p95 nearest-rank 100→3.000.
  Ba giá trị `[10,20,100]` cho p95 nearest-rank 100 và inclusive interpolation 92.
- Canary lệch workload nhìn được 100/110 ≈ 90,9%, nhưng tái trọng số easy/hard bằng nhau
  chỉ 72,5% so với baseline 75%; hard slice giảm 60%→50%. Không suy significance/causality.
- **OpenTelemetry SDK thật** với SimpleSpanProcessor/InMemorySpanExporter trong thư mục
  dependency riêng ngoài repo. [Bốn span xuất được](practice/runtime-evidence/b6-card-review/otel-spans.json)
  gồm hai root, hai child; kiểm parent và trace ID. Timestamp do fixture gán: root 100 ms,
  tổng hai child chồng nhau 120 ms. Một task cố ý thiếu retrieval span dù đã thực hiện bước
  retrieval giả, nên required coverage là 1/2. Không phải benchmark thời gian thật, collector
  từ xa hoặc instrumentation app production. Chỉ attach fake ID/version đã chọn, không suy SDK
  tự che dữ liệu nhạy cảm.
- SQLite tạm chứng minh cache cũ vẫn trả lời sau khi doc bị thu hồi/xóa nếu không kiểm lại;
  join version/active/tenant từ chối và event v1 không phục hồi tombstone v2.
  Không chứng minh mọi replica/backup đã xóa vật lý.
- Text hash giữ nguyên nhưng encoder/policy đổi phải xét lại hợp đồng; fixture key phản ánh
  các thành phần đó, không thay code cache production. Receipt cũ 75% coverage được bind hash
  riêng, không trộn với coverage 50% của SDK fixture mới hoặc viết lại bằng chứng cũ.

## Render và bảo toàn nguồn

[Check/render](practice/runtime-evidence/b6-card-review/check.json): 44 thẻ × 3 chế độ
desktop/mobile/dark = 132 lượt lật, 264 mặt và 3 lượt danh sách.
React Deck/Review thật, fixture chặn mọi API write; không D1/FSRS/provider calls.
Kiểm khớp front/back/example, lỗi trang và overflow ngang; không chứng minh mọi vị trí cuộn
tránh chat bubble. [Ghi chú UI còn lại](card-render-ui-notes.md) vẫn áp dụng.

Validate/content:check exit 0, log/hash trong receipt. Giữ 324 ID thẻ/350 ID câu;
87 nguồn giảng khác không đổi byte. Tổng B1–B6: 897 lượt lật, 1.794 mặt, 27 lượt danh sách.
[Audit nguồn hiện hành](practice/runtime-evidence/content-review-current-audit.json) phát lại
overlay trên manifest question-first-pass và giữ nguyên receipt cũ.

Ghi chú review được chỉnh khoảng cách/cách diễn đạt trước kiểm UI, không đổi thêm card text
hoặc snapshot gốc; [amendment](practice/runtime-evidence/b6-card-review/editorial-notes-amendment.json)
có hash và từng note trước/sau. Không sửa lại receipt của các lô trước.

## Trùng ý và phần cần quyết định

[Bảng ID/cặp cụ thể](practice/runtime-evidence/b6-card-review/semantic-candidates.json):

| Nhóm | Kết luận/đề xuất chưa áp dụng |
|---|---|
| Recall@k / Recall@k (retrieval) B3 | Cùng mục tiêu học. Giữ bản B3 làm canonical; đề xuất bỏ thẻ B6 và dùng tham chiếu ôn. Chưa retire ID hoặc xử lý SRS. |
| Held-out set / Test split B1 | Nghi trùng cùng mục tiêu độc lập với tuning. Ưu tiên bản B1; kiểm xem giao thức giữ bộ eval ở B6 có đủ khác để giữ riêng trước quyết định retire. |
| Stale chunk / Stale data B3, liên quan Tombstone B3 | B6 lặp chẩn đoán serving cũ và ví dụ late event của tombstone. Đề xuất gộp tham chiếu vào bài troubleshooting, chưa xóa thẻ. |

Giữ các mục có năng lực khác: MRR đo first hit khác recall; faithfulness khác relevance;
hash khác document version; prompt cache khác response cache; ACL metadata/thu hồi khác
predicate retrieval nhưng cần rà lại toàn luồng ở audit semantic cuối. PII vector store là
bề mặt rủi ro cụ thể, không thay nguyên tắc minimization B4. Human-in-the-loop tập trung
approval binding, khác queue có owner/deadline ở B4.

Không áp migration 23 trường hợp gốc, không đổi front/stem hoặc seed ngầm.
Chưa được gọi là hết trùng chỉ vì toàn bộ front hiện tại khác chuỗi.

## Nguồn chính thức

- [OpenTelemetry trace](https://opentelemetry.io/docs/concepts/signals/traces/) và
  [Python instrumentation](https://opentelemetry.io/docs/languages/python/instrumentation/):
  topology/parent/context và SDK; không suy trace luôn đầy đủ.
- [Anthropic prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching):
  điều kiện prefix cache, usage read/write/uncached; không dùng giá thật cố định trong thẻ.
- [MT-Bench/Chatbot Arena judge paper](https://arxiv.org/abs/2306.05685):
  giới hạn judge gồm position, verbosity và self-enhancement; không áp kết quả paper thành
  độ đúng của judge hiện tại hoặc bảo đảm đổi model là hết bias.
- [Python statistics](https://docs.python.org/3/library/statistics.html#statistics.quantiles):
  phương pháp quantile. Thẻ công bố method và cỡ mẫu thay vì hứa p95 cho mọi người dùng.
- [Scikit-learn evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html):
  quy ước đánh giá/mẫu số; không thêm framework vào bài thực hành hoặc training từ đầu.

Đối chiếu ngày 2026-12-04. Hướng nghiệp là phạm vi học tập của track, không phải báo cáo
thị trường tuyển dụng hoặc bảo đảm kết quả chuyển nghề. Lô B6 chưa seed/deploy.
