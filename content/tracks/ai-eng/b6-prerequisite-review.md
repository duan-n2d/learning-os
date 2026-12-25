# B6: latency, sampling, cache và phép so cặp

Ghi chú phiên bản sau lượt này: [graph tùy chọn đã bổ sung và kiểm](optional-graph-prerequisite-review.md),
teaching chain hiện có8 transition/18 bài đổi/70 source giữ nguyên. Các số16/72 và cờ chưa phát hành
bên dưới mô tả thời điểm B6.16 bài B1–B6 đã phát hành riêng tại1abc8b6/c5ac6ed; graph mới chưa phát hành.

Đã sửa bốn bài liên quan B6, giữ cấu trúc/nội dung còn dùng được. Không thêm bài, không đổi bank/deck/path, sơ đồ, stem/front hoặc ID. Bốn đề nháp llmops Q7/Q20/Q18/Q40 vẫn chưa áp dụng; lượt này hoàn thiện bài chuẩn bị, không tự nghiệm thu checkpoint hay toàn track.

| Bài | Phần sửa |
|---|---|
| [Tracing/redaction](library/tracing-redaction.md) | Timeline prepare → hai read song song → answer chờ join; root khác tổng child; counterexample export chỉ success và mẫu số upstream; rút summary lặp mở đầu |
| [Cache/cost](library/cache-cost-worked-example.md) | N gồm lượt ghi đầu, phân biệt≤/< và hòa vốn/rẻ hơn; giả định TTL/prefix/quyền/version, giá giả không phải hóa đơn |
| [Rubric/eval](library/evaluation-rubric-lab.md) | Paired correctness, win/loss/tie và half-credit; accuracy B khác score so cặp; không bỏ ca judge bất định sau khi xem kết quả |
| [LLMOps tổng quan](library/llmops-evaluation-guardrails.md) | Sửa chỉ dẫn chỉ tính ca A/B nhất quán đang mâu thuẫn bài rubric; không coi human label luôn đúng, real data luôn hơn synthetic hoặc vòng lặp eval bảo đảm đội tốt hơn; giữ held-out, sửa nhãn có version/lý do, dùng bằng chứng ngắn |

Không chép bài chi tiết vào LLMOps tổng quan: trang đó vẫn dẫn tracing/rubric/release. Tiếp tục dùng concepts `ai/evaluation`, `ai/llm-observability`, `ai/llmops`; không tạo concept mới chỉ để đổi tên cùng ý. Phần paired được đánh dấu B6 trong bài dùng chung B3/B4/B6, không buộc học nó từ lần đọc B3.

## Code và các số có thể kiểm

[Native receipt](practice/runtime-evidence/b6-prerequisite-review/native.json): chạy nguyên **năm block Python** từ ba bài có code; bài tổng quan không có block Python. **13 ca biên** bổ sung đạt.

- Timeline giả định: prepare20ms, read_ticket70ms và retrieve_policy50ms song song, answer40ms. Root/critical path130ms, tổng child180ms. Làm nhánh ngắn nhanh hơn vẫn130ms; giảm nhánh dài xuống40ms đổi bottleneck và root lý tưởng110ms. Có dependency/join đã nêu, không suy critical path chỉ từ parent tree hoặc cộng p95.
- Hai workload4 và16 task có cùng4 success export. Success rate workload là1 và1/4; nhìn4/4 exported không xác định tỷ lệ toàn workload. Sampling và instrumentation phải được đối soát riêng, không dùng bộ lọc làm mất mẫu số lỗi/usage.
- Chi phí giả:5+(N−1) so với2N, hòa vốn N4 và rẻ hơn ởN5. N3 còn đắt hơn; N0/âm/bool/không nguyên bị từ chối. Không có đơn giá/usage provider thật, không tuyên bố tiết kiệm tiền thực tế.
- Tám cặp correctness: B thắng3, thua1, hòa4; half-credit score5/8, accuracy B1/2. Cả hai cùng sai cho tie/score1/2 nhưng accuracy0; cùng đúng cho cùng score nhưng accuracy1. Đảo A/B cho score3/8. Tập rỗng/định dạng không đúng bị từ chối; chưa kiểm significance hoặc live judge.

## OpenTelemetry SDK thật, mốc thời gian vẫn giả định

Native dùng **OpenTelemetry SDK1.45.3**, tạo/export **25 span**:

1. Một trace root+4 child với mốc nano giây tự đặt theo timeline bài; kiểm cùng trace ID, parent ID, root130ms và tổng child180ms. Đó là SDK/export thật nhưng không thực thi hai IO song song và không phải benchmark latency.
2. Hai provider dùng sampler **ALWAYS_ON** ghi lần lượt4 và16 root. Custom exporter thật nhận đủ tất cả root rồi chỉ giữ outcome success, nên cả hai giữ cùng4 task. Error được đặt status ERROR; không giả missing span thành sampling. Đây là bộ lọc ở exporter sau outcome, không phải Collector tail-sampling pipeline production.

IDs cố định chỉ dành cho kiểm lặp lại, không phải ID generator production. Không gửi trace tới collector/dịch vụ ngoài. Không gọi model, không nối MCP thật của B5 trong lượt này; tên read_ticket/retrieve_policy chỉ tái dùng bối cảnh dự án để đọc timeline. Các gate trace/eval/cost end-to-end cho capstone không được thay bằng phép tính đồ chơi này.

Receipt đầu có cách đặt tên field sampler dễ hiểu nhầm, đã giữ ở `sampler-metadata-clarification/`. Receipt hiện hành ghi rõ `upstream_sampler=ALWAYS_ON`, `head_sampling_dropped_spans=false`: không nói SDK hoàn toàn không có sampler. Không ghi lại receipt cũ cho khớp source.

## Render, kiểm tra và thứ tự học

[Render hiện hành](practice/runtime-evidence/b6-prerequisite-review/render.json): bốn bài × ba viewport (390×844,844×390,1440×1000) × light/dark = **24 presentation**. Renderer v4 hỗ trợ cả trang chỉ có prose và kiểm cuộn bảng/code; các renderer cũ giữ nguyên cho các receipt trước. Đối chiếu đủ heading, code fences nguyên văn, không trùng heading hoặc overflow toàn trang. Ảnh mobile bốn bài đã được xem; lượt cuối xem lại trang LLMOps sau chốt các bullet về golden set/judge. Chưa kiểm thiết bị thật/công nghệ hỗ trợ hoặc hit-test mọi control.

Đợt trước các bullet chốt cuối giữ trong `before-final-guidance-review/`, có source/log/receipt riêng. Lượt hiện hành chạy lại code/SDK/render và `npm run validate`, `npm run content:check`, cả hai exit0. Node so350 object câu hỏi/29 ID nháp:0 ID hiện hành đổi. API Library chỉ GET qua fixture; không D1/AI write. Không sửa code app, không chạy lại build/typecheck.

Path đã dẫn rubric/tracing trước `ops-evaluation-checkpoint`, cache/cost trước `ops-portfolio-checkpoint`; LLMOps tổng quan dẫn các bài chi tiết. Khi duyệt đề mới còn phải chốt assessment-map và vị trí Q7/Q18/Q40 sau mục tương ứng, Q20 sau bài cache. Không tự chèn ID chưa duyệt vào checkpoint hoặc nhận domain test tự chọn đã đúng bậc.

Ước lượng đọc: tracing10→25 phút, cache15→25, rubric15→25, tổng quan giữ9; tổng bốn bài49→84 phút, tăng35. Chia tracing thành timeline/sampling, rubric phần B6 học ở B6. Thực hành bổ sung khoảng30 phút trace/export,20 phút cache và20 phút paired eval, tách giờ đọc; chưa đo thời gian người học hoặc tự cộng vào tổng blueprint có hoạt động chồng nhau.

## Phiên bản và phần còn lại

[Transition B6](practice/runtime-evidence/b6-prerequisite-review/transition.json) nối B5; [teaching chain](practice/runtime-evidence/teaching-review-chain.json) hiện7 transition. So với card first-pass có16/88 source bài học đổi,72 giữ nguyên byte. 324 ID thẻ/350 ID câu, đường dẫn/ID bài và mọi nháp giữ nguyên. Tất cả receipt B1–B5 giữ nguyên.

```sh
python content/tracks/ai-eng/practice/check_teaching_review_chain.py
node content/tracks/ai-eng/practice/check_question_draft_ids.mjs
```

Chưa seed, commit hoặc deploy lô này. Bốn chủ đề prerequisite ops đã có bài/ví dụ; graph tùy chọn còn cần bổ sung, các đề nháp/audit semantic/23 migration thẻ/toàn track chưa nghiệm thu. Nguồn đã đối chiếu: [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/), [sampling](https://opentelemetry.io/docs/concepts/sampling/), [MT-Bench/Chatbot Arena paper](https://arxiv.org/abs/2306.05685), [Fraction](https://docs.python.org/3/library/fractions.html). Quy ước score và số liệu bài là fixture đã nêu, không phải kết quả nghiên cứu hoặc provider benchmark.
