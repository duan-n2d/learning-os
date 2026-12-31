# Review 40 câu LLM basics

Đọc riêng stem, lựa chọn, đáp án và lời giải của đủ40 câu. Sửa28 explanation và hai lựa chọn đúng ở Q2/Q8 để bỏ khái quát sai; đổi thứ tự lựa chọn và cập nhật answer tương ứng. Giữ toàn bộ stem, type, difficulty, thứ tự câu và ID. Các câu không có lỗi trong phạm vi đọc vẫn có nhận xét riêng.

## Các sửa factual cần chú ý

- Q1: temperature không là đơn vị tính phí, nhưng sampling có thể đổi độ dài output; so usage/config/request trước khi quy nguyên nhân tăng tiền cho ngôn ngữ.
- Q2: bỏ đáp án mọi API LLM là stateless. Request cần dữ liệu hoặc tham chiếu state theo hợp đồng; dịch vụ quản lý state không đồng nghĩa model đã học trọng số mới.
- Q8: refund policy liên quan chủ đề hoàn tiền, không đồng nghĩa hoàn toàn với hoàn trả tiền. Sửa lựa chọn/giải thích, nhưng lỗi gọi cả hai cụm là tiếng Việt còn nằm trong stem và chưa được phép đổi ID.
- Q3/Q14: low/high temperature là xu hướng khi model hỗ trợ, không là bảo đảm lặp tuyệt đối, đúng sự thật hoặc luôn đa dạng.
- Q6/Q9/Q11: tách context budget với usage, exact dot/cosine với ANN/latency, output truncation với refusal/lỗi khác.
- Q22/Q23/Q26/Q38: nullable khác required; Pydantic có coercion mặc định; annotation format date chưa chắc được thực thi. Các mối quan hệ nghiệp vụ vẫn cần kiểm rõ.

## Nhận xét từng câu

| Câu | Nhận xét | Trường thay đổi |
|---|---|---|
| Q1 | Phí cần so usage/model/request; sửa khẳng định temperature không ảnh hưởng token. | options, answer, explanation |
| Q2 | Sửa đáp án khái quát stateless; phân biệt context với state do dịch vụ quản lý. | options, answer, explanation |
| Q3 | Sampling thấp giảm ngẫu nhiên khi được hỗ trợ, không bảo đảm đúng/lặp tuyệt đối. | options, explanation |
| Q4 | Grounding giảm rủi ro, vẫn cần kiểm nguồn và abstention. | options, answer, explanation |
| Q5 | RAG phù hợp freshness, không tự bảo đảm quyền/version hoặc cấm fine-tuning. | options, answer, explanation |
| Q6 | Context budget không gồm trọng số; giới hạn và reasoning tùy model. | options, answer, explanation |
| Q7 | Retrieval cần eval, không mặc định chọn đúng hoặc long context luôn kém. | options, answer, explanation |
| Q8 | Hai ngôn ngữ và nghĩa gần chủ đề, không cùng nghĩa chính xác; stem cần duyệt riêng. | options, answer, explanation |
| Q9 | Unit norm hai phía cho dot=cosine; không cam kết ANN/latency. | options, answer, explanation |
| Q10 | Khác chiều/không gian không thể trộn trực tiếp; cặp encoder cần tương thích. | options, answer |
| Q11 | Truncated output cần xử lý budget và trạng thái, không thêm ngoặc rồi coi thành công. | options, answer, explanation |
| Q12 | Citation có thể sai; temperature0 và model lớn không xóa hallucination. | options, explanation |
| Q13 | Token là đơn vị xử lý/usage phổ biến, không suy mọi dòng phí đều một giá. | explanation |
| Q14 | Đa dạng là xu hướng sampling, không bảo đảm năm tiêu đề khác nhau. | options, answer, explanation |
| Q15 | Context không tự cập nhật trọng số; lưu state và training về sau là việc riêng. | options, answer, explanation |
| Q16 | Attention tổng hợp value, không là oracle xác minh sự thật. | options, explanation |
| Q17 | Tổng trọng số0.25×2+0.75×6=5; kiểm số học cục bộ. | options, answer |
| Q18 | Key vector tính liên quan, không là secret API. | options, answer |
| Q19 | Causal mask chặn vị trí tương lai, không chặn mọi prompt injection. | options, answer |
| Q20 | Logit là điểm trước chuẩn hóa, không là HTTP status. | options, answer |
| Q21 | Softmax cần ổn định số học; tổng1 không là độ đúng factual. | options, explanation |
| Q22 | Nullable và required độc lập; chạy fixture Pydantic v2. | options, answer, explanation |
| Q23 | Missing key khác explicit null, chạy fixture schema. | options, answer, explanation |
| Q24 | Enum giới hạn giá trị, không chứng minh label đúng nguồn. | options, answer |
| Q25 | Schema-pass không là task-pass; xử lý refusal/incomplete riêng. | options, explanation |
| Q26 | Pydantic có coercion mặc định, strictness phải chọn rõ. | options, answer, explanation |
| Q27 | Type hints không tự áp runtime checks trong mọi hàm. | options, answer |
| Q28 | Quan hệ hai ngày là business validation, khác JSON parse. | options, answer, explanation |
| Q29 | Abstention theo rubric và giữ mẫu số đã định. | options, answer |
| Q30 | Prefix JSON không là phản hồi hoàn chỉnh. | options, answer, explanation |
| Q31 | Adapter tách coupling, đổi model vẫn cần eval. | options, answer |
| Q32 | Replay kiểm ứng dụng với output ghi sẵn, không model quality mới. | options, answer |
| Q33 | Field accuracy cần denominator/coverage và chính sách missing/timeout. | options, answer, explanation |
| Q34 | Versioning giúp truy vết, không bảo đảm API trả y hệt. | options, explanation |
| Q35 | Pretraining cập nhật tham số; inference không đồng nghĩa gọi HTTP. | options, answer |
| Q36 | Không mở enum hoặc bỏ case lỗi âm thầm; retry cần budget. | options, answer, explanation |
| Q37 | Cùng dataset/rubric/config; không tune final test. | options, answer, explanation |
| Q38 | Format date có thể chỉ là annotation; chạy kiểm lịch với validator bật. | options, explanation |
| Q39 | Inject client mock để phủ các nhánh, không gọi mạng với key giả. | options |
| Q40 | Thiếu nguồn cần null/status hợp schema, không mượn ID từ example. | options, answer, explanation |

## Stem và trùng ý chưa giải quyết

Q8: `s_676bec88b690ae48` → `s_6865191d5bd45398` **chưa áp dụng**.

Hai cụm “hoàn trả tiền” (tiếng Việt) và “refund policy” (tiếng Anh) được embed bằng cùng một model đa ngôn ngữ. Kỳ vọng hợp lý nhất là gì?

Đề đầy đủ ở [pending-stem.json](practice/runtime-evidence/llm-question-review/pending-stem.json). Đây là sửa mô tả ngôn ngữ, không phải đã duyệt hoặc thay một câu trùng.

Thêm hai nhóm ứng viên trùng quyết định: LLM Q15/Q35, và foundations Q42/LLM Q32. Cộng ba cặp của bank nền tảng thành năm nhóm đang mở trong 90 câu đã rà. Chưa viết stem thay cho hai nhóm mới; không tự xóa hoặc chuyển ID. [Chi tiết](practice/runtime-evidence/llm-question-review/semantic-candidates.json).

## Thực hành và kiểm giao diện

Python cục bộ dùng Pydantic2.14.4 và jsonschema4.26.0: thiếu required key bị loại, explicit null được nhận khi schema nullable; chuỗi3 được model thường chuyển số, strict model từ chối; enum không nhận critical; date annotation mặc định không chặn 2027-02-31, FormatChecker và Pydantic date chặn; 2028-02-29 được nhận. Tổng trọng số attention minh họa bằng5; ba unit-vector dot scores bằng cosine scores.

[Native receipt](practice/runtime-evidence/llm-question-review/native-references.json) ghi14 kết quả quan sát. Đây không là chạy Transformer, embedding model, ANN backend hoặc structured-output API của nhà cung cấp.

Worker grade/normalize thật được trích và chạy trong Node24:296 lượt, gồm mọi lựa chọn single, mọi tập con multi và các accepted text variants. React Exam thực đạt120 lượt/40 câu ở desktop/mobile/dark. Phản hồi check được cấp từ worker-core probe qua API fixture, không D1/model thật. validate/content:check exit0;350 ID câu giữ nguyên,87 file nguồn ngoài bank giữ hash đầu lô.

Cumulative hiện hành:90/350 câu,646 lượt worker-core và270 lượt UI từ hai lô có source/UI hashes khớp. Đây là ghép độ phủ hai nguồn không đổi, không phải một lần chạy liên tục90 câu. Còn260 câu và review ngữ nghĩa324 thẻ; không nhận hết trùng hoặc nghiệm thu toàn track.

## Nguồn đối chiếu và giới hạn

- State và nối lượt: [OpenAI conversation state](https://developers.openai.com/api/docs/guides/conversation-state). Refusal/incomplete và giới hạn schema: [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs).
- Required/null: [JSON Schema object](https://json-schema.org/understanding-json-schema/reference/object). Format: [JSON Schema string](https://json-schema.org/understanding-json-schema/reference/string#format). Coercion/strict: [Pydantic strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/).
- Attention ở mức trực giác: [Attention Is All You Need](https://arxiv.org/abs/1706.03762). Không dùng ví dụ một chiều thay toàn bộ kiến trúc.
- [Lost in the Middle](https://arxiv.org/abs/2307.03172) là kết quả trên những nhiệm vụ/model nghiên cứu, không một luật của mọi model hiện hành. [M3-Embedding](https://arxiv.org/abs/2402.03216) minh họa nghiên cứu retrieval đa ngôn ngữ, không xác nhận score của hai cụm trong câu hỏi local.

Các trang được đọc qua công cụ web, không nhận đã GET trực tiếp hoặc benchmark provider. Trang counting-tokens không đọc được trong lượt này và không được tính vào nguồn đã xác minh. Giữ nguyên23 trường hợp card migration đang chờ; không seed/deploy.
