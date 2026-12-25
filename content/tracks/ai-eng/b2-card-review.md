# Review30 thẻ nền tảng LLM và hợp đồng đầu ra

Đã đọc30 thẻ `ai-llm-foundations`, sửa back/example, giữ front/deck/thứ tự/reading/tags/ID.
Đây là bộ B2 mới; các thẻ token/embedding còn trong deck dùng chung `ai-llm-rag`
sẽ được review ở lô deck B3, không tính là đã xong theo tên bậc.
Sau lô này có80/324 thẻ qua vòng review chi tiết mới, còn244 thẻ.

## Các sửa chính

- Inference/context không tự cập nhật trọng số; pretraining không tự biết nguồn vừa thay đổi.
  Ví dụ Q/K/V, logit/softmax và causal mask là phép tính nhỏ, không huấn luyện từ đầu.
  Attention weight không được coi là chứng cứ sự thật hay giải thích nhân quả tự động.
- Required là presence, nullable là allowed value; default lại là quyết định riêng.
  Pydanticv2 không tự cho defaultNone chỉ vì annotation có `| None`.
- Extra-field policy phải cấu hình; Pydanticv2 mặc định ignore, không tự forbid.
  Coercion/strict phụ thuộc type và dạng input; strict JSON date khác strict Python date string.
  Pydantic model là model dữ liệu, không phải LLM.
- Enum/schema-pass không chứng minh nhãn đúng. Hai ngày hợp lệ vẫn có thể sai quan hệ thời gian;
  business rule có thể nằm trong custom validator, không bắt buộc thêm framework.
- Error object có thể mang input/context nhạy cảm. Refusal, incomplete, lỗi hạ tầng và abstention
  vì thiếu evidence phải có hợp đồng riêng; JSON parse được không tự là task hoàn tất.
- Field accuracy và exact-match phải có unit/mẫu số/normalization rõ.
  Ví dụ3/6 field đúng nhưng0/3 record hai trường đúng toàn bộ đã được kiểm số học.
- Replay cần bind input/version và không đo live-model quality/latency.
  Adapter phải giữ status/usage/error semantics, không hứa thay SDK là chất lượng không đổi.

## Từng thẻ

| Deck / thẻ | Front | Nhận xét nội dung cũ / sửa | Trường đổi |
|---|---|---|---|
| ai-llm-foundations / 1 | Inference | Định nghĩa cũ đúng cơ bản; thêm phân biệt inference/training và không suy correctness từ việc chạy được. | back, example |
| ai-llm-foundations / 2 | Pretraining | Quy mô lớn là phổ biến nhưng không đủ định nghĩa; làm rõ trước thích nghi và giới hạn freshness. | back, example |
| ai-llm-foundations / 3 | Attention weight | Bổ sung tổng hợp value và giới hạn diễn giải; không nói mọi tensor sau dropout đều chuẩn hóa tổng1. | back, example |
| ai-llm-foundations / 4 | Query vector (attention) | Giữ trực giác tìm thông tin nhưng tách Q nội bộ attention khỏi query embedding của RAG. | back, example |
| ai-llm-foundations / 5 | Key vector (attention) | Ví dụ cũ key không là APIkey đúng; thêm vai trò score và quyền để tránh hiểu thuậtngữbảo mật. | back, example |
| ai-llm-foundations / 6 | Value vector (attention) | Giữ định nghĩa, thêm số tính tay hai chiều và phân biệt JSONvalue. | back, example |
| ai-llm-foundations / 7 | Causal attention mask | Thêm quyước vị trí và giới hạn bảo mật; không tự tổng quát thành mọi loại attention đềucausal. | back, example |
| ai-llm-foundations / 8 | Logit | Làm rõ scorevsprobability; không có phép chia tổng logit để chuẩn hóa xác suất. | back, example |
| ai-llm-foundations / 9 | Softmax | Bổ sung finite/numericalstability và không coi phân bố là độ đúng factual; chỉ dùng trực giác/tính nhỏ. | back, example |
| ai-llm-foundations / 10 | Model parameters | Giữ phân biệt weights/context; không khẳng định provider không thể dùng dữ liệu cho training vềsau theo hợpđồngriêng. | back, example |
| ai-llm-foundations / 11 | Prompt template | Giữ versioning, thêm biến đầu vào và giới hạn chốnginjection, không coi ghépchuỗi là securitypolicy. | back, example |
| ai-llm-foundations / 12 | Output contract | Tách contract với cơ chế structuredoutput/schema; thêm semanticcounterexample thay vì nhãn hợp lệ là đủ. | back, example |
| ai-llm-foundations / 13 | Required field | Bổ sung required/nullable độc lập, không nhầm required với non-null. | back, example |
| ai-llm-foundations / 14 | Nullable field | Ví dụ nêu đúng version/hợpđồngPydantic; optionalvalue khác optionalpresence. | back, example |
| ai-llm-foundations / 15 | Enum constraint | Ví dụ cũ enum rejects inventedlabels có thểhiểu sai:nhãn trongenum vẫn cóthểbịbịa cho ca đó. | back, example |
| ai-llm-foundations / 16 | Extra-field policy | Ví dụ cũ chỉnêuyêucầubàitậpkhôngsai; thêm default/explicitconfiguration tránh tự suy đã enforced. | back, example |
| ai-llm-foundations / 17 | Type coercion | Ví dụ chọn coercion/strict theo hợp đồngqty, khác normalizationID ởB1; không nóistrictchặnmọichuyểnđổiJSONdate. | back, example |
| ai-llm-foundations / 18 | Business validation | Làm rõ cóthểcài bằngcustomvalidator trong cùngPydantic, không là tầngbuộcphảitáchnhiềuframework. | back, example |
| ai-llm-foundations / 19 | Pydantic model | Phânbiệtmodeldữliệu vàLLM, thực thi validate chứ không chỉ annotation; không dạysâuframework. | back, example |
| ai-llm-foundations / 20 | Validation error | Giữ ýkhôngrawPII nhưng nêu rõerrorobjectcóthểchứainput để người họcbiếtđườngròrỉ. | back, example |
| ai-llm-foundations / 21 | Abstention | Làm rõ thiếu bằngchứngvớirefusalpolicy; không suy abstentionluônđạtmọi ca. | back, example |
| ai-llm-foundations / 22 | Refusal state | Tách lýdo/state vớithẻAbstention; không giả định mọiAPI cócùngtêntrường hoặc refusal luôn cóJSONđápán. | back, example |
| ai-llm-foundations / 23 | Truncated response | Bổ sung caJSONcóvẻđúngnhưngfinishstatuschưađủ; khôngtựthêmngoặcđểchấmsuccess. | back, example |
| ai-llm-foundations / 24 | Prompt injection boundary | Giữ ýboundarythực thi, nêuhànhđộngcụthể; delimiterkhônglàenforcement. | back, example |
| ai-llm-foundations / 25 | Field-level accuracy | Làm rõ per-field/microaggregation và cầnmẫusố; ví dụđốichiếuvớirecordexactmatch. | back, example |
| ai-llm-foundations / 26 | Exact-match accuracy | Địnhnghĩacũquáchung; chốtunitvànormalization tránhđổithướcđotheokếtquả. | back, example |
| ai-llm-foundations / 27 | Replay evaluation | Sửaví dụwithoutAPIcostquárộng:nocallinferenceởreplaykhôngnghĩatoànprocessmiễnphí; giữinputbinding. | back, example |
| ai-llm-foundations / 28 | SDK adapter | Giữrubriccóthểchungnhưngphảiđo/modelcontractlại, khônghứa swapSDKlàchấtlượnggiữnguyên. | back, example |
| ai-llm-foundations / 29 | Attempt budget | Làm rõđơnvịphạmvi vàcountfail; attemptkhôngđồngnghĩatoànchi phí/providerrequestmọibối cảnh. | back, example |
| ai-llm-foundations / 30 | Evaluation artifact | Làm rõoracle/results/version vàaccess; commitIDmộtmìnhkhôngchứngminhđiềukiện/runtime/modelversion. | back, example |

Nội dung cũ/mới và trường đổi tại [review.json](practice/runtime-evidence/b2-card-review/review.json).
Các định nghĩa cũ đa phần đúng nhưng quá chung; bảng phân biệt phần thêm điều kiện,
phân biệt thuật ngữ và ví dụ cần làm cụ thể. Không thay front để tạo ID khác.

## Kiểm thực hành

[Native references](practice/runtime-evidence/b2-card-review/native-references.json):15 nhóm quan sát,
không network, model/provider hoặc DB dự án.

1. Pydantic2.14.4 thật và JSON Schema kiểm required/nullable/default độc lập;
   default coerce qty='3', strict int từ chối chuỗi; extra ignore/forbid/allow đúng cấu hình.
2. Strict Python date string bị từ chối trong fixture, strict JSON date string được đọc theo hợp đồng.
   Enum nhận nhãn hợp lệ nhưng sai evidence; hai ngày hợp lệ nhưng end<start bị custom rule loại.
3. Lỗi int parsing mặc định có marker input giả; export whitelist field/type bỏ giá trị thô.
   Không coi whitelist cho fixture là detector PII đầy đủ hoặc bằng chứng mọi logging path đã an toàn.
4. Attention scalar0.25×2+0.75×6=5; vector ra[5,3]; query/key dot ra1/0;
   softmax[2,1] xấp xỉ[0.731,0.269], trừ max giúp[1000,1000] ra[0.5,0.5].
   Causal position2 đếm từ0 cho phép0/1/2, không3. Đây là phép tham chiếu nhỏ,
   không kernel/model forward pass, quality embedding hoặc bằng chứng interpretability.
5. `Implementation.extract` thực với bound attempts: bodyJSON hợp lệ nhưng kind refusal
   vẫn refusal, kind truncated vẫn error; hai rate-limit rồi success dùng đủ3 attempts,
   success thứ4 không được dùng khi budget3. Adapter chịu trách nhiệm map wire status đúng;
   fixture này không gọi SDK/provider thật.
6. `BoundReplay` từ chối capture của promptv1 khi request đổi thànhv2.
   Chạy lại20 ca extraction có sẵn bằng replay:
   [receipt](practice/runtime-evidence/b2-card-review/bound-extraction-suite.json).
7. Hai adapter minh họa với envelope giả khác nhau map về cùng success/refusal/incomplete và usage.
   Không dùng ví dụ đó để chứng nhận một SDK thực hoặc đo giá/latency/provider behavior.
8. Ba record, mỗi record hai field: một field đúng mỗi record cho micro-field accuracy3/6,
   record exact-match0/3. Missing khác present-null; normalization category có thể hợp lệ
   nhưng không được biến ID0012 thành12. Đơn vị/mẫu số phải ghi trước khi chấm.

Trong lúc soạn đã sửa ví dụ field accuracy từ4/6 thành3/6: với ba record hai field,
không record nào đúng hết thì tối đa chỉ3 field đúng. Bản nháp và sửa trước nghiệm thu nằm ở
[draft amendment](practice/runtime-evidence/b2-card-review/draft-amendment.json);
snapshot nội dung gốc và mọi ID vẫn giữ nguyên. Ví dụ coercion dùng qty để phân biệt với normalization ID ở B1.

## Render và các phần còn lại

[UI/checks](practice/runtime-evidence/b2-card-review/check.json):90 lượt lật/180 mặt thẻ
trên desktop/mobile/dark,3 lượt danh sách deck; nội dung/feedback khớp nguồn,
không lỗi JS hoặc tràn trang. Rating bị fulfill trong browser fixture, không ghi FSRS/D1.
Validate/content:check exit0;324 ID thẻ và350 ID câu không đổi,87 nguồn giảng khác giữ hash.

Các khái niệm chung như output contract/structured output, abstention/no-answer và attempt budget
cần đối chiếu các deck dùng chung khi review sau, không từ front khác nhau suy đã hết trùng ý.
23 trường hợp migration thẻ gốc giữ trạng thái riêng; không thêm/xóa/chuyển thẻ.
Receipt câu hỏi và B1 giữ nguyên phiên bản; manifest hiện hành chỉ cộng bản sửa B2 đã kiểm.
Không seed/deploy, chưa nghiệm thu toàn track hoặc chất lượng model thật.

## Nguồn sơ cấp

- [Pydantic fields](https://docs.pydantic.dev/latest/concepts/fields/),
  [strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/),
  [models/extra](https://docs.pydantic.dev/latest/concepts/models/):
  tài liệu web có redirect sang tên miền Pydantic hiện hành; hành vi native ghi rõ version2.14.4,
  không mặc định mọi version/input có semantics giống nhau.
- [Attention Is All You Need](https://arxiv.org/html/1706.03762v7):
  Q/K/V, scaled attention và mask; không suy benchmark/model năm2017 thành giới hạn model hiện hành.

Đã đọc web nguồn trên, không gọi đó là kiểm native GET200. Không gắn framework sâu
hoặc API/model cụ thể thành điều kiện học; ví dụ ưu tiên hợp đồng bền và phép tính tự kiểm.
