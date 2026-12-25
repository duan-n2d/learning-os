# Review 50 câu LLMOps

Đã đọc từng stem/options/answer/explanation của50 câu, sửa50 lời giải và trộn lựa chọn;
giữ stem, nghĩa đáp án đúng, type, difficulty, thứ tự và ID.48 câu single có vị trí đúng12/12/12/12;
hai câu multi giữ các ý đúng. Không từ phân bố này suy độ khó đã được hiệu chỉnh.
Sau lô này đã rà320/350 câu, còn30 câu graph tùy chọn.

## Các sửa chính

- Eval dùng cùng manifest/rubric và các slice, tách tập phát triển/test kín.
  Loại bỏ ca không kết thúc hoặc chỉ báo các cặp judge nhất quán làm thay mẫu số;
  cần báo coverage/abstention và bất đồng.
- Cost per successful task tính tổng phí mọi attempts trong phạm vi đo chia số task đạt.
  Request lỗi có thể bị tính phí tùy hợp đồng; không mặc định mọi lỗi đều mất phí.
  Không có success thì undefined/N/A. Usage và đơn giá/thời điểm là các yếu tố riêng.
- Mean giảm vẫn có thể đi cùng p95 tăng. Ghi phương pháp phân vị, cỡ mẫu, tải/cache/concurrency;
  ba request không chứng minh tail production ổn định.
- Trace cần nối các bước và version, không đồng nghĩa phải ghi raw assembled prompt.
  Dùng metadata tối thiểu, payload đã lọc hoặc tham chiếu snapshot có quyền khi cần;
  kiểm cả nested error/export và retention. Metadata cũng có thể nhạy cảm.
- Phân biệt prompt-prefix cache của provider với response/retrieval cache.
  Cache có write cost/TTL/điều kiện hit theo provider, không bảo đảm luôn tiết kiệm.
  Rollback/TTL không được vượt quyền/xóa hiện hành.
- Judge và nhãn người đều cần kiểm chất lượng; đổi model judge hoặc rubric ngắn không tự hết bias.
  Kết quả paper về một benchmark không được coi là tỷ lệ chính xác chung cho mọi hệ.
- Lỗi stale có thể ở index, cache, packing hoặc state; nguồn đổi không tự cập nhật trọng số model.
  Cùng chiều embedding không chứng minh query/document encoder tương thích.

## Từng câu

| Câu | Nhận xét | Trường thay đổi |
|---|---|---|
| Q1 | So cùng eval manifest/slice; giữ test kín, không tối ưu prompt lặp trên test. | options, explanation |
| Q2 | Đúng đoạn retrieval chưa chứng minh đoạn được pack nguyên vẹn; kiểm trace trước quy lỗi generation. | options, answer, explanation |
| Q3 | Đảo A/B giúp phát hiện position bias; không xóa bất đồng để chỉ báo điểm đẹp. | options, answer, explanation |
| Q4 | Rubric/nhãn người giúp đo bias; ngắn/binary hoặc model khác không bảo đảm hết bias. | options, answer, explanation |
| Q5 | Cost trên task thành công cần tính chi phí mọi attempts, không chỉ trace thành công. | options, explanation |
| Q6 | Prompt prefix cache khác response cache; có write cost/TTL/minimum theo provider, không hứa luôn tiết kiệm. | options, answer, explanation |
| Q7 | Chất lượng, safety và slice cần đạt cùng cost/latency trước chuyển model nhỏ. | options, explanation |
| Q8 | Không mặc định ghi raw assembled prompt; trace metadata/redaction/reference có quyền và retention. | options, answer, explanation |
| Q9 | Giới hạn capability và approval gắn email thực; không chỉ prompt hay recipient allowlist. | options, answer, explanation |
| Q10 | Tách FP/FN với mẫu số đúng, holdout và bất định của số 99%. | options, answer, explanation |
| Q11 | Incremental cần xử lý update/delete/version/ACL; đổi encoder/chunker có thể cần rebuild. | options, answer, explanation |
| Q12 | Cùng chiều không chứng minh encoder tương thích; chuyển index có eval/rollback tương thích. | options, answer, explanation |
| Q13 | Stem khẳng định root cause khi chưa có trace; ghi đề xuất làm rõ đường retrieval riêng. | options, answer, explanation |
| Q14 | Embedding không mặc định ẩn danh; xóa theo lineage và phân biệt active store/backup obligations. | options, answer, explanation |
| Q15 | Freshness index/cache/context là giả thuyết phải kiểm; không nói mọi API không có memory. | options, answer, explanation |
| Q16 | Kỹ năng DE hỗ trợ AI nhưng không là điều kiện đường nghề duy nhất; vẫn cần Python/SQL/eval. | options, explanation |
| Q17 | Portfolio có manifest, metric và lỗi là bằng chứng tốt hơn demo; không bảo đảm tuyển dụng. | options, answer, explanation |
| Q18 | Trace nối task/span, không cấp quyền; gần Q8 về tracing, ghi ứng viên thay. | options, explanation |
| Q19 | p95 có phương pháp/cỡ mẫu; không đổi thành mean hay tỷ lệ đúng. | options, answer, explanation |
| Q20 | Mẫu số là success theo rubric; numerator gồm phí ca fail/retry, zero success ghi undefined. | options, answer, explanation |
| Q21 | Mutation có kiểm soát phải fail đúng lý do; không tiêm lỗi vào production. | options, answer, explanation |
| Q22 | Độ phủ span theo hợp đồng task, phân biệt sampling với mất instrumentation. | options, explanation |
| Q23 | Verbosity bias kiểm nhãn người/ca đối chiếu, không chỉ đổi model judge. | options, answer, explanation |
| Q24 | Thu hồi quyền là cổng độc lập; TTL/cache hit/cost tốt không bù fail quyền. | options, answer, explanation |
| Q25 | Ba quan sát không chứng minh tail ổn định; báo phương pháp và representative load. | options, answer, explanation |
| Q26 | Feedback không là oracle tự động: nhãn, quyền, duplicates, poisoning và tính đại diện. | options, explanation |
| Q27 | Giảm token mà giảm quality phải theo ràng buộc; không xóa eval cũ. | options, answer, explanation |
| Q28 | Rollback manifest tương thích toàn hệ; giữ quyền/xóa hiện hành, không phục hồi ACL cũ. | options, explanation |
| Q29 | Bất đồng judge/người cần kiểm rubric và chất lượng nhãn cả hai, không coi nhãn người luôn đúng. | options, explanation |
| Q30 | Trace retries/timeouts/queue ở tail; quan hệ tăng p95 cần điều tra chứ không suy nhân quả chỉ từ mean. | options, answer, explanation |
| Q31 | Hóa đơn0.8 lần/success0.5 lần làm unit cost1.6 lần; kiểm cùng workload/mục tiêu. | options, answer, explanation |
| Q32 | Contamination theo nhóm nguồn/thực thể/thời gian, không chỉ exact string. | options, answer, explanation |
| Q33 | Redact cả nested error/export; regex có phạm vi, cần rotation nếu secret thật đã lộ. | options, answer, explanation |
| Q34 | Data/workload thay đổi không tự là model parameter drift; kiểm versions/slices. | options, answer, explanation |
| Q35 | Selection bias canary; workload tương đương/strata, báo uncertainty. | options, answer, explanation |
| Q36 | Bản sao không tăng coverage độc lập; mở ca phân biệt lỗi thay vì nhân bản số lượng. | options, answer, explanation |
| Q37 | Timeout không bảo đảm dependency đã dừng; bounded concurrency/backpressure và cleanup. | options, answer, explanation |
| Q38 | Usage và đơn giá theo thời điểm, tách input/output/cache/retry; không dùng giá hiện tại cho quá khứ tùy tiện. | options, answer, explanation |
| Q39 | Metadata tối thiểu đủ debug, bảo vệ access/retention; không ghi raw vô hạn. | explanation |
| Q40 | Judge ưu tiên dài có thể ngược oracle nghiệp vụ; gần Q23, ghi ứng viên thay. | explanation |
| Q41 | Cổng ACL phủ retrieval/cache/tool và thay đổi quyền; schema-pass không là safety-pass. | options, answer, explanation |
| Q42 | Lưu resolved model/version nếu có và alias/config/manifest; provider nondeterminism có thể không tái lập bitwise. | options, answer, explanation |
| Q43 | Tính phí actual theo usage hợp đồng mọi attempts, không mặc định mọi lỗi đều bị tính phí. | explanation |
| Q44 | Coverage/abstention và rubric toàn tập; từ chối đúng có thể là success nếu oracle yêu cầu. | options, answer, explanation |
| Q45 | Response cache version và invalidation khi rollback; prompt prefix cache là cơ chế khác. | options, answer, explanation |
| Q46 | Offline replay kiểm plumbing, chưa chứng minh live model quality hoặc production SLA. | options, answer, explanation |
| Q47 | Blind relabel và lưu lineage để đo anchoring; người chấm cũng cần kiểm chất lượng. | options, answer, explanation |
| Q48 | Cố định yếu tố ngoài model gồm batch/concurrency/warmup/cache/region; sample đủ và thứ tự chạy cân bằng. | options, answer, explanation |
| Q49 | Input drift chỉ là proxy cảnh báo, lấy nhãn để kiểm chất lượng, không tự suy accuracy giảm. | options, answer, explanation |
| Q50 | Portfolio cần manifest/rubric/row results/giới hạn; tái chạy không đồng nghĩa mọi output stochastic giống hệt. | options, answer, explanation |

## Thực hành đã chạy

[Native references](practice/runtime-evidence/llmops-question-review/native-references.json)
ghi9 nhóm quan sát, không network/provider và không sửa DB dự án:

1. Suite B6 thực của `run_offline.py`:145 ca, gồm mutation sai giá trị nhưng đúng cấu trúc,
   oracle phát hiện lỗi, khôi phục pass và kiểm trace fixture.
   [Receipt](practice/runtime-evidence/llmops-question-review/bound-regression-suite.json).
   Đây là replay tổng hợp, không đánh giá model thật hoặc chứng minh bắt mọi regression.
2.20 quan sát thời gian giả: mean595→345ms nhưng nearest-rank p95 tăng100→3000ms.
   Ba quan sát10/20/100 cho p95 nearest-rank100, nội suy inclusive92.
   Đây là số tính tay, không benchmark hoặc đo latency provider.
3. Chi phí giả12/8=1.5, cache stale8/4=2; hóa đơn còn0.8 và success còn0.5 thì unit cost thành1.6 lần.
   Bỏ phí attempt fail cho kết quả2.5 thay vì3 trong fixture; zero success ghi null/N/A.
4. Canary dễ/hard lệch workload cho overall94.5% so baseline75%, nhưng reweight easy/hard50:50
   chỉ72.5%; hard slice giảm60→50%. Không từ ví dụ này suy tác động nhân quả thực.
5. Toy judge luôn chọn vị trí đầu đổi lựa chọn khi đảo A/B: nếu bỏ mọi bất đồng thì không còn cặp
   để kết luận chất lượng. Không gọi đây là kiểm LLM judge thật.
6.20 root span,15 retrieval span bắt buộc đủ thì coverage75%, không phải100%.
   Không chạy collector/exporter OpenTelemetry trong fixture này.
7. Thực thi nguyên code key trong [bài cache](library/cache-cost-worked-example.md):
   tenant/scope/policy/prompt/index đổi thì key đổi; thứ tự scope không đổi key.
   Hàm minh họa chưa nhận model/config và không tự cưỡng chế ACL; giới hạn này được giữ rõ.
8. Redactor hiện có loại email/key giả trong nested error/export, nhưng marker tài khoản khác vẫn còn.
   Negative control xác nhận phạm vi regex, không là detector PII đầy đủ.

## Câu cần quyết định riêng

Q13 gọi retrieval là nguyên nhân gốc chỉ từ triệu chứng output lộ lương.
Cache sai scope hoặc packing chèn nguồn khác cũng có thể gây triệu chứng đó.
Đề xuất thêm trace xác nhận đường retrieval, giữ bối cảnh và đáp án kỹ thuật;
nguyên văn và old→new nằm ở [pending-stem](practice/runtime-evidence/llmops-question-review/pending-stem.json):
`s_c85f17bb9a193afe` → `s_c2993ec4360cbd0a` nếu được duyệt. Chưa áp dụng/đổi ID.

Bốn ứng viên trùng ý: Q1/Q7 so golden set trước đổi, Q5/Q20 cost trên success,
Q8/Q18 trace, Q23/Q40 verbosity bias. Giữ câu đầu, đề xuất thay câu sau sau quyết định năng lực mới.
[Bảng từng ID/lý do](practice/runtime-evidence/llmops-question-review/semantic-candidates.json).
Lũy kế26 nhóm ứng viên đã ghi, chưa phải rà trùng ý toàn bộ bank.
Các ca cache/quyền, injection, judge và offline-vs-live vẫn cần đối chiếu xuyên bank.

## Kiểm code và giao diện

[Worker grading](practice/runtime-evidence/llmops-question-review/worker-grading.json):368 ca
chạy thân hàm grade/normalize thực. [UI/checks](practice/runtime-evidence/llmops-question-review/check.json):
150 lượt desktop/mobile/dark, nội dung/feedback đúng nguồn, không lỗi JS hoặc tràn trang.
Validate/content:check exit0; so đủ350 ID không đổi,87 nguồn giảng khác giữ hash.
Lũy kế2.295 ca worker và960 lượt UI là tổng các receipt từng lô, không một lần chạy320 câu.
Không seed/deploy lô này, chưa nghiệm thu toàn track; release34 câu ở `ba65249` là phạm vi riêng.

## Nguồn sơ cấp

- [Claude prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching):
  hợp đồng prefix/hit/write; không chép đơn giá, model hay TTL cụ thể thành kiến thức bất biến.
- [Judging LLM-as-a-Judge](https://arxiv.org/abs/2306.05685): position/verbosity/self-enhancement bias
  và giới hạn benchmark; không suy tỷ lệ đồng thuận trong paper thành bảo đảm cho ứng dụng.
- [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/),
  [handling sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/):
  correlation/span và giảm dữ liệu ghi, không cấp quyền hay tự xác định mọi PII.
- [Python statistics](https://docs.python.org/3/library/statistics.html): phương pháp phân vị;
  nearest-rank trong fixture được định nghĩa rõ riêng.

Trang GenAI semantic conventions cũ đã chuyển repository; không dùng trang moved như bằng chứng
nội dung spec hiện hành, không đóng cứng tên attribute mới vào YAML.
Các nguồn trên đã đọc web; không đồng nhất web readability với native GET200.
