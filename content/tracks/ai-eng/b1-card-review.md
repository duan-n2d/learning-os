# Review từng thẻ Bậc1: Python/API và đánh giá ML

Đã đọc đủ50 thẻ trong `ai-python-api` và `ai-ml-evaluation`, sửa back/example;
giữ front, deck, thứ tự, reading/tags và mọi ID. Ví dụ tiếng Anh kèm dịch Việt,
gắn với ticket/API hoặc số tính tay; thẻ vẫn là định nghĩa ngắn, không thay bài giảng.

## Sửa kiến thức và cách diễn đạt

- JSON null khác khóa bị thiếu; Content-Type có ở request/response và không là schema validation.
  CSV header theo hợp đồng, quoted field cần parser, ID0012 phải giữ như chuỗi.
- Read timeout theo client, không tự là total deadline.429 có thể không có Retry-After;
  header có dạng số giây hoặc HTTP-date và không cho phép vượt budget.
- Exponential backoff khác chỉ tăng thời gian bất kỳ; jitter **giảm khả năng** đồng bộ,
  không bảo đảm tránh hết va chạm. Idempotency key cần phía thực thi cưỡng chế và bind payload.
- venv không là sandbox; pinning không tự đủ tái lập Python/OS/artifact;
  env variable và secret scan không bảo đảm secret chưa bị lộ.
- Định nghĩa overfitting cũ quá hẹp khi chỉ nói dữ liệu chọn cấu hình; sửa gồm train/tuning.
  Data leakage trong ML/eval được phân biệt với dữ liệu riêng tư bị lộ.
- Precision cao hơn không bảo đảm số FP tuyệt đối giảm. TP/FP/FN nêu rõ lớp dương;
  công thức cùng fixture TP2/FP1/FN1/TN6, có quy ước mẫu số0 và kiểu average.
- Agreement không là accuracy; error slice phải có mẫu số gồm ca đúng/sai;
  task success gồm timeout theo giao thức, không áp mẫu số đó cho mọi conditional metric.
- Mock response không tự gây network timeout; deterministic fixture không làm model/network
  thành tất định hoặc chứng minh chất lượng dịch vụ thật.

## Nhận xét từng thẻ

| Deck / thẻ | Front | Nhận xét nội dung cũ / sửa | Trường đổi |
|---|---|---|---|
| ai-python-api / 1 | HTTP method | Định nghĩa cũ đúng ở mức cơ bản; thêm phân biệt method với quyền, dùng ticket cụ thể. | back, example |
| ai-python-api / 2 | HTTP status | Làm rõ status không thay schema/task success; ví dụ 401 cũ không sai nhưng chưa minh họa ranh giới này. | back, example |
| ai-python-api / 3 | JSON object | Bổ sung khóa là string và chính sách khóa trùng; parse trước validation vẫn giữ nguyên ý. | back, example |
| ai-python-api / 4 | JSON null | Sửa ví dụ dễ đồng nhất missing với null; nêu rõ explicit key và absent key. | back, example |
| ai-python-api / 5 | Content-Type | Làm rõ dùng ở cả request/response và khác validation; không chỉ định dạng dữ liệu gửi đi. | back, example |
| ai-python-api / 6 | Request header | Thêm trường thực tế và trust boundary; không coi mọi metadata/header là nguồn quyền đáng tin. | back, example |
| ai-python-api / 7 | Query parameter | Giữ vị trí tham số, thêm ví dụ ký tự & để kiểm URL encoding. | back, example |
| ai-python-api / 8 | Request body | Thêm ví dụ sai type và giới hạn; body không đồng nghĩa đối tượng JSON ở mọi API. | back, example |
| ai-python-api / 9 | Connection timeout | Định nghĩa cũ cơ bản đúng; bổ sung khác read/total timeout. | back, example |
| ai-python-api / 10 | Read timeout | Làm cụ thể hợp đồng read timeout và tách deadline toàn tác vụ; không gắn ngữ nghĩa HTTPX cho mọi client. | back, example |
| ai-python-api / 11 | HTTP 429 | Bổ sung header tùy chọn và budget; không mặc định cứ429 là tự retry được mọi thao tác. | back, example |
| ai-python-api / 12 | Retry-After | Bổ sung hai định dạng và ca vượt budget; không coi Retry-After chỉ dùng cho429. | back, example |
| ai-python-api / 13 | Exponential backoff | Định nghĩa cũ chỉ nói tăng nên chưa phân biệt tuyến tính; làm rõ exponential và cap. | back, example |
| ai-python-api / 14 | Retry jitter | Sửa khẳng định tuyệt đối prevents trong ví dụ cũ thành giảm xác suất đồng bộ. | back, example |
| ai-python-api / 15 | Idempotency key | Khóa không tự tạo exactly-once; ví dụ thêm payload binding, giữ ID thẻ. | back, example |
| ai-python-api / 16 | CSV header | Làm rõ header theo hợp đồng và bản ghi không luôn là dòng vật lý; thêm ID có số0 đầu. | back, example |
| ai-python-api / 17 | Schema validation | Ví dụ cũ 'invalid amounts' quá rộng; phân biệt schema với business validation. | back, example |
| ai-python-api / 18 | Environment variable | Định nghĩa cũ đúng; bổ sung giới hạn bảo vệ và ví dụ không chứa secret thật. | back, example |
| ai-python-api / 19 | Virtual environment | Làm rõ venv khác security sandbox; không yêu cầu học framework. | back, example |
| ai-python-api / 20 | Dependency pinning | Không hứa pin trực tiếp là đủ tái lập; thêm môi trường và dependency gián tiếp. | back, example |
| ai-python-api / 21 | Exception boundary | Làm rõ lỗi dự kiến/trạng thái, không khuyến khích swallow mọi exception. | back, example |
| ai-python-api / 22 | Input normalization | Ví dụ strip spaces cũ cần điều kiện hợp đồng; thay bằng phản ví dụ giữ identity. | back, example |
| ai-python-api / 23 | Pagination | Sửa cách đọc tới hết không có budget; thêm ca cursor lặp và không suy pagination luôn snapshot-consistent. | back, example |
| ai-python-api / 24 | Mock response | Response giả đơn thuần không tạo network timeout; sửa ví dụ và phân biệt mock response với exception fixture. | back, example |
| ai-python-api / 25 | Secret scanning | Giữ mục tiêu quét nhưng bỏ suy luận green scan là an toàn tuyệt đối. | back, example |
| ai-ml-evaluation / 1 | Training split | Định nghĩa cơ bản đúng; thêm ca baseline học thông tin từtrain và tách khỏi test. | back, example |
| ai-ml-evaluation / 2 | Validation split | Làm rõ vai trò selection và overfit validation, không lẫn chấm nghiệm thu cuối. | back, example |
| ai-ml-evaluation / 3 | Test split | Giữ vai trò test, thêm điều kiện contamination thay vì chỉ mở test sau khóa prompt. | back, example |
| ai-ml-evaluation / 4 | Baseline | Baseline không đồng nghĩa luôn đơn giản/yếu; nhấn cùng điều kiện để so có ý nghĩa. | back, example |
| ai-ml-evaluation / 5 | Data leakage | Phân biệt leakage trong đánh giá với lộ dữ liệu/PII; thêm thời điểm khả dụng. | back, example |
| ai-ml-evaluation / 6 | Overfitting | Sửa định nghĩa cũ chỉ nói dữ liệu chọn cấu hình; bao gồm train và không khẳng định mọi chênh lệch là overfit. | back, example |
| ai-ml-evaluation / 7 | Confusion matrix | Giữ định nghĩa, bổ sung positive label và fixture10ca chung cho metric. | back, example |
| ai-ml-evaluation / 8 | True positive | Ví dụ cũ chỉ nêu ticket khẩn, chưa nói rõ prediction; bổ sung đủ hai điều kiện. | back, example |
| ai-ml-evaluation / 9 | False positive | Định nghĩa cũ đúng; thêm phân biệt count với rate để tránh nhầm mẫu số. | back, example |
| ai-ml-evaluation / 10 | False negative | Làm rõ prediction âm thay vì nói chung missed emergency; không mặc định abstention bị bỏ khỏi metric. | back, example |
| ai-ml-evaluation / 11 | Precision (classification) | Sửa ví dụ suy precision cao làm số false alerts luôn giảm; phân biệt tỷ lệ với số tuyệt đối. | back, example |
| ai-ml-evaluation / 12 | Recall (classification) | Giữ ý đúng, thêm công thức/mẫu số và zero-support policy. | back, example |
| ai-ml-evaluation / 13 | F1 score | Làm rõ cùng lớp/kiểuaverage; macroF1 không mặc định là harmonic mean của macroP và macroR. | back, example |
| ai-ml-evaluation / 14 | Class imbalance | Giữ điều kiện có thể che lỗi, thêm ví dụ100ca kiểm được thay vì chỉ khẩu hiệu. | back, example |
| ai-ml-evaluation / 15 | Majority-class baseline | Làm rõ majority từtrain, không chọn theo phân bốtest; so khác cardClassimbalance là một baseline cụ thể. | back, example |
| ai-ml-evaluation / 16 | Group split | Tách group khỏirow, bỏ suy chống mọi rò rỉ; group phù hợp mục tiêu triển khai. | back, example |
| ai-ml-evaluation / 17 | Temporal split | Chỉ sắp thời gian chưa đủ nếufeatureavailability/labelwindow sai; thêm phảnví dụ cụ thể. | back, example |
| ai-ml-evaluation / 18 | Cross-validation | Giữ ý lặp chia phù hợp, thêm fold-local preprocessing; không mặc địnhrandomKfoldmọitácvụ. | back, example |
| ai-ml-evaluation / 19 | Feature | Thêm availability/quyền, phân biệt input tùy ý với feature hợp lệ. | back, example |
| ai-ml-evaluation / 20 | Target label | Nhãn mục tiêu không tự là chân lý chắc chắn; làm rõ quality/oracle. | back, example |
| ai-ml-evaluation / 21 | Label agreement | Sửa thiếu ranh giớiagreementvsaccuracy, không lấy10mẫuđểtuyênbốđộtincậy. | back, example |
| ai-ml-evaluation / 22 | Error slice | Làm rõslicechứa cảđúng/sai đểtỷlệcómẫusố, không lẫn một danh sách lỗi. | back, example |
| ai-ml-evaluation / 23 | Evaluation denominator | Mẫu số không chỉ tên tập; định rõmetrictoàntask, không áp mọiconditionalmetriccùngmẫusố. | back, example |
| ai-ml-evaluation / 24 | Test contamination | Bao gồm trùngnguồn/prompt chứ không chỉxemkếtquả rồi tune; không tựxóalịch sửtest. | back, example |
| ai-ml-evaluation / 25 | Deterministic fixture | Phân biệt fixture đầu vào/oracle với mock response của dependency; không đồng nhất fixturecốđịnhvớihệthốngtấtđịnh. | back, example |

Từng bản cũ/mới và trường đổi được lưu nguyên tại
[review.json](practice/runtime-evidence/b1-card-review/review.json).
Không phải mọi nội dung cũ đều sai: bảng trên phân biệt thiếu điều kiện, ví dụ mơ hồ,
định nghĩa quá hẹp với khẳng định quá mức cần sửa.

## Kiểm thực hành

[Native references](practice/runtime-evidence/b1-card-review/native-references.json)
ghi14 nhóm quan sát, không model/provider hoặc DB dự án:

1. Python phân biệt null/missing/empty; parser mặc định lấy khóa JSON trùng cuối,
   guard explicit từ chối; URL query A&B round-trip qua `q=A%26B`.
2. CSV có BOM và field chứa dấu phẩy được đọc theo encoding/parser;
   customer_id0012 giữ nguyên, ép int cho12 làm mất identity.
   JSON Schema loại amount="ten", nhưng schema chỉ kiểm type vẫn nhận số lớn:
   parse/schema không thay business rule.
3. Parse hai dạng Retry-After cùng120 giây và xét budget5 giây.
   Backoff có cap cho1/2/4/4/4;100 jitter delay giả được làm tròn chỉ có62 giá trị,
   minh họa va chạm vẫn có thể xảy ra, không là benchmark retry thực.
4. HTTPX0.28.1 thật gọi server loopback tạm: read timeout0,8 giây nhưng stream từng phần
   hoàn tất khoảng1,22 giây; đường stall gây ReadTimeout. HTTP200 với Content-Type JSON
   nhưng body sai bị parse lỗi; nhận429/Retry-After thật qua socket.
   Package cài trong thư mục tạm riêng, không đổi dependency app hoặc MCP SDK.
5. Fixture10 ticket cho TP2/FP1/FN1/TN6, precision=recall=F1=2/3.
   Phản ví dụ precision1/2→18/20 tăng nhưng FP1→2 cũng tăng.
   Baseline nhãn đa số từtrain đạt95% accuracy/0 recall lớp khẩn trên bộ100 ca giả.
6. Row split làm8 nhóm khách xuất hiện cả hai tập và memorizer đạt100%; group split tách được nhóm.
   Không từ ca giả này suy model thật hoặc mọi leakage đã hết.
   Fit mean trên train10/20 cho15 khác fit cả held-out1000; feature tương lai không khả dụng lúc dự đoán.
7. Hai người cùng gán sai tất cả có100% agreement nhưng0 accuracy;
   ví dụ slice2/10 và task success8/10 kiểm đúng mẫu số.

Định nghĩa venv/pinning/secret scanning được review theo tài liệu, không tuyên bố đã chạy
sandbox/security scanner hoặc chứng nhận chống mọi rò rỉ. Metric tính bằng Python tham chiếu,
không huấn luyện model hoặc gọi runtime scikit-learn.

## Render, ID và phạm vi chưa đạt

[UI/checks](practice/runtime-evidence/b1-card-review/check.json):
50 thẻ ×3 chế độ desktop/mobile/dark =150 lượt lật,300 mặt thẻ,6 lượt danh sách deck.
Front/back/example khớp nguồn, không lỗi JS/tràn ngang; mọi rating bị chặn tại fixture,
không ghi lịch sử học hoặc kiểm FSRS production. Validate/content:check exit0.

Đối chiếu324 ID thẻ và350 ID câu trước/sau không đổi; không chuyển deck, không thêm/xóa thẻ.
Không có front trùng chính xác toàn track. Điều đó **không** chứng minh hết trùng ý:
Test split/Held-out set cần đối chiếu ở B6; fixture/mock/golden set cần phân biệt theo vai trò,
không chỉ đổi tên.23 trường hợp migration thẻ cũ giữ nguyên, không tự khôi phục thẻ trùng.

Đây là50/324 thẻ qua vòng review chi tiết mới. Những báo cáo câu hỏi trước là receipt
theo nguồn tại thời điểm kiểm; manifest hiện hành sẽ cộng các bản sửa thẻ được kiểm,
không viết lại receipt cũ để tạo vẻ chúng đã kiểm nội dung mới.
Không seed/deploy lô này; chưa nghiệm thu toàn track.

## Nguồn sơ cấp

- [RFC9110](https://www.rfc-editor.org/rfc/rfc9110.html),
  [RFC6585](https://www.rfc-editor.org/rfc/rfc6585.html),
  [RFC8259](https://www.rfc-editor.org/rfc/rfc8259.html)
- [HTTPX timeout](https://www.python-httpx.org/advanced/timeouts/)
- [Python CSV](https://docs.python.org/3/library/csv.html),
  [Python venv](https://docs.python.org/3/library/venv.html)
- [scikit-learn metrics](https://scikit-learn.org/stable/modules/model_evaluation.html),
  [pitfalls/leakage](https://scikit-learn.org/stable/common_pitfalls.html)

Đã đọc web, không đồng nhất với native GET200. Giữ khái niệm bền,
không yêu cầu người học theo framework hoặc gắn giá/provider/model hiện hành vào thẻ.
