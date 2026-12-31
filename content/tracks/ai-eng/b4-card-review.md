# Review 50 thẻ Text-to-SQL và an toàn/đạo đức

Đọc từng thẻ của `ai-text-to-sql` và `ai-safety-ethics`, mỗi deck 25 thẻ.
Sửa back/example, giữ front, ID, thứ tự, deck, reading và tags. Sau lô này:
209/324 thẻ đã review chi tiết, còn 115 thẻ ở B5/B6 và phần graph tùy chọn.
Đây chưa là nghiệm thu toàn track, hết trùng ý hoặc giải quyết 23 trường hợp migration cũ.

## Những thay đổi có ảnh hưởng kiến thức

- SQL: phân biệt grain với khóa, cardinality với fanout; khóa ghép có phạm vi tenant.
  Không giả định PK/FK được thực thi như nhau trên mọi engine.
  SQLite bảng thường có thể nhận NULL ở TEXT PRIMARY KEY; kiểm riêng NOT NULL
  và `foreign_keys` trên connection. Đây là kiến thức chuẩn bị cho bài SQL đã có.
- NULL, LEFT JOIN, COUNT và HAVING có ví dụ kết quả đo được.
  `GROUP BY` không cam kết thứ tự; bare column SQLite cho chạy chưa bảo đảm tính đúng.
  So kết quả không thứ tự vẫn giữ số lần xuất hiện, không chuyển mù quáng sang set.
- Binding chỉ áp vị trí giá trị. Kết nối chỉ đọc không ngăn mọi tác dụng phụ của host UDF.
  Allowlist là chính sách; authorizer là một cơ chế thực thi trên đối tượng đã phân giải.
  Hạn số dòng không hạn công việc quét, kích thước ô hoặc thời gian chạy.
- Oracle nghiệp vụ cần độc lập với generator; query chuẩn cũng có thể sai.
  Hai SQL khớp trên fixture không chứng minh khớp khi thêm NULL.
  SUM DISTINCT không sửa chung được fanout vì hai đơn hợp lệ có thể cùng số tiền.
- Ví dụ metric nháp ban đầu tính sai trung bình 9/10 và 1/100 thành 50%.
  Native check bắt lỗi trước nghiệm thu; bản hiện hành là 45,5% và tỷ lệ tổng 10/110.
  [Ghi nhận sửa nháp](practice/runtime-evidence/b4-card-review/draft-arithmetic-amendment.json)
  giữ nguyên snapshot gốc và ID, không sửa lại lịch sử bằng chứng.
- An toàn: giả danh hóa không phải mã hóa hoặc ẩn danh hoàn toàn;
  quyền đọc, public URL, nguồn nội bộ và citation không tự cấp quyền tái sử dụng dữ liệu.
  Giảm PII từ trước khi gửi model; xét log, cache và quyền hiện hành khi resume.
- Consent xử lý dữ liệu khác phê duyệt hành động tool. Nguyên tắc pháp lý được diễn đạt
  theo bối cảnh; không tuyên bố consent là căn cứ duy nhất, mọi proxy đều bị cấm,
  hoặc dữ liệu công khai là public domain.
- Gate an toàn có tiêu chí cụ thể và ca hợp lệ đối chứng. Không lấy chất lượng trung bình
  bù lỗi rò tenant, cũng không chấp nhận hệ từ chối hết mọi yêu cầu.
  Nhóm mẫu nhỏ/cặp counterfactual đơn lẻ không chứng nhận công bằng.

## Nhận xét từng thẻ

| Deck / thẻ | Front | Nhận xét nội dung cũ / sửa | Trường đổi |
|---|---|---|---|
| ai-text-to-sql / 1 | SQL grain | Bản cũ đúng nhưng quá ngắn; thêm phản ví dụ ticket/sự kiện và phân biệt grain với tính duy nhất của khóa. | back, example |
| ai-text-to-sql / 2 | Join cardinality | Làm rõ bản cũ mơ hồ về số hàng; cardinality là quan hệ khớp, fanout là hệ quả cần kiểm riêng trên metric. | back, example |
| ai-text-to-sql / 3 | Primary key | Bổ sung khóa ghép/phạm vi và sửa lời hứa so sánh ổn định; ghi ngoại lệ SQLite đã chạy thật thay khẳng định PK luôn chặn NULL trên mọi engine. | back, example |
| ai-text-to-sql / 4 | Foreign key | Bản cũ thiếu điều kiện thực thi và nullable; thêm khóa UNIQUE, PRAGMA theo connection và ca orphan chạy thật. | back, example |
| ai-text-to-sql / 5 | SQL NULL | Giữ định nghĩa đúng, thêm logic ba giá trị và ảnh hưởng của WHERE; không đánh đồng không biết với chuỗi rỗng. | back, example |
| ai-text-to-sql / 6 | SQL aggregation | Bổ sung phản ví dụ LEFT JOIN thay chỉ nhắc grain; số 1 là hàng mở rộng NULL của phép nối. | back, example |
| ai-text-to-sql / 7 | GROUP BY | Thêm tính không bảo đảm thứ tự và rủi ro bare column của SQLite; không suy SQL chạy được là portable hoặc đúng nghiệp vụ. | back, example |
| ai-text-to-sql / 8 | HAVING | Bản cũ đúng; thêm WHERE và phân biệt thứ tự logic với tối ưu thực thi. | back, example |
| ai-text-to-sql / 9 | SQL parameter binding | Thêm giới hạn giá trị/định danh và phản ví dụ thực thi; binding không thay cho authorization. | back, example |
| ai-text-to-sql / 10 | Read-only connection | Sửa cách diễn đạt tuyệt đối của bản cũ; kiểm mode=ro chặn INSERT nhưng UDF vẫn sửa trạng thái Python. | back, example |
| ai-text-to-sql / 11 | SQL allowlist | Bổ sung vị trí thực thi và đường lách chính sách; không tuyên bố một regex là bộ phân tích SQL an toàn. | back, example |
| ai-text-to-sql / 12 | Query timeout | Bổ sung hợp đồng cancellation, phân biệt timeout với instruction budget; không gán phép kiểm progress handler thành đo wall-clock. | back, example |
| ai-text-to-sql / 13 | Row limit | Giữ ý bản cũ đúng, thêm phản ví dụ tổng hợp chạy thật và giới hạn byte khác giới hạn hàng. | back, example |
| ai-text-to-sql / 14 | Result-set comparison | Sửa thiếu sót dễ dẫn tới set comparison mất multiplicity; bổ sung kiểu và tolerance không áp tùy tiện cho mọi metric. | back, example |
| ai-text-to-sql / 15 | SQL reference query | Bỏ ngầm định query chuẩn luôn là oracle đúng; yêu cầu đặc tả và dữ liệu đối chiếu độc lập với SQL sinh ra. | back, example |
| ai-text-to-sql / 16 | Execution equivalence | Giữ phạm vi bản cũ, thêm phản ví dụ SQLite để chứng minh giới hạn của một fixture. | back, example |
| ai-text-to-sql / 17 | Semantic metric | Thêm đủ hợp đồng metric và ví dụ weighted ratio kiểm số học; không coi một trong hai công thức luôn sai ngoài ngữ cảnh. Kiểm native bắt lỗi 50% trong bản sửa nháp, đã sửa thành 45,5% trước nghiệm thu. | back, example |
| ai-text-to-sql / 18 | SQL injection | Bổ sung đường bảo vệ/giới hạn; ví dụ chạy trên DB tạm, không dùng dữ liệu hay endpoint thật. | back, example |
| ai-text-to-sql / 19 | Schema hallucination | Mở rộng bản cũ từ tên không tồn tại tới schema/version/quyền; không đánh đồng schema validation với kiểm nghiệp vụ. | back, example |
| ai-text-to-sql / 20 | Ambiguous business question | Bản cũ đúng nhưng ví dụ không chỉ ra điều phải hỏi; thêm hai biến nghiệp vụ cụ thể. | back, example |
| ai-text-to-sql / 21 | Query plan | Giữ định nghĩa, thêm giới hạn suy luận; không nhầm EXPLAIN QUERY PLAN của SQLite với profiling thực thi. | back, example |
| ai-text-to-sql / 22 | Join fanout | Bổ sung cách sửa có điều kiện và phản ví dụ SUM DISTINCT; không dùng dedup giá trị thay dedup thực thể. | back, example |
| ai-text-to-sql / 23 | SQL sandbox | Làm rõ các ranh giới phải kiểm; không tuyên bố bài tham chiếu SQLite là sandbox production hoàn chỉnh. | back, example |
| ai-text-to-sql / 24 | Database authorizer | Bổ sung API SQLite và alias/CTE; phân biệt authorizer với mô hình tenant/user cần cung cấp từ backend. | back, example |
| ai-text-to-sql / 25 | Business oracle | Giữ ý bản cũ, thêm yêu cầu độc lập và ví dụ đo được; oracle cũng cần review, không phải bảo đảm tuyệt đối. | back, example |
| ai-safety-ethics / 1 | Trust boundary | Giữ ý đúng, thêm runtime và ví dụ phân biệt dữ liệu với thẩm quyền. | back, example |
| ai-safety-ethics / 2 | Least privilege | Mở rộng quyền tối thiểu sang dữ liệu/thời gian và rủi ro read-only; ví dụ bám bài ticket. | back, example |
| ai-safety-ethics / 3 | PII minimization | Bản cũ đúng nhưng chỉ nói thu thập; thêm đường truyền/log và không hứa redaction xử lý mọi bản sao. | back, example |
| ai-safety-ethics / 4 | Purpose limitation | Thêm phản ví dụ về mục đích mới; không áp một kết luận pháp lý chung cho mọi nơi. | back, example |
| ai-safety-ethics / 5 | Data usage rights | Làm rõ bản cũ đúng nhưng chung; phân biệt access với quyền tái sử dụng, không đưa tư vấn pháp lý theo một quốc gia. | back, example |
| ai-safety-ethics / 6 | Data retention | Bổ sung vòng đời/bản sao và không đặt con số mặc định thành quy tắc pháp lý. | back, example |
| ai-safety-ethics / 7 | Redaction | Mở rộng khỏi đầu ra lưu trữ; thêm false negative/positive và phạm vi giới hạn regex. | back, example |
| ai-safety-ethics / 8 | Pseudonymization | Sửa lỗi dịch factual 'mã hóa định danh' của ví dụ cũ; giải thích khả năng liên kết, không coi hash là anonymity. | back, example |
| ai-safety-ethics / 9 | Data exfiltration | Thêm ranh giới tenant/log để tránh hiểu chỉ có gửi ra Internet mới là exfiltration. | back, example |
| ai-safety-ethics / 10 | Egress allowlist | Thêm exact host/redirect/DNS và giới hạn parser; không gán fixture URL thành mạng đã được bảo vệ. | back, example |
| ai-safety-ethics / 11 | Server-side authorization | Bổ sung quyền hiện hành và resume; giữ nguyên nguyên tắc không tin lời model. | back, example |
| ai-safety-ethics / 12 | Untrusted retrieval text | Bỏ khả năng hiểu mọi retrieved text tự là bằng chứng đúng; tách relevance, authority và quyền sử dụng. | back, example |
| ai-safety-ethics / 13 | Safety regression | Sửa ví dụ tuyệt đối mọi regression đều chặn mọi release; gắn policy rõ và thêm positive control. | back, example |
| ai-safety-ethics / 14 | Adversarial fixture | Thêm oracle, dữ liệu giả, positive control và tránh điều chỉnh trên chính tập nghiệm thu. | back, example |
| ai-safety-ethics / 15 | Subgroup error rate | Bổ sung nhãn/mẫu số/giới hạn suy luận; không suy bias chỉ từ một chênh lệch nhỏ mẫu. | back, example |
| ai-safety-ethics / 16 | Counterfactual pair | Bản cũ đúng nhưng thiếu điều kiện cặp hợp lệ và giới hạn kiểm một cặp. | back, example |
| ai-safety-ethics / 17 | Protected attribute proxy | Thêm phụ thuộc task/pháp vực và tránh kết luận proxy luôn bất hợp pháp hay bỏ một cột là hết bias. | back, example |
| ai-safety-ethics / 18 | Human review queue | Bổ sung vận hành thực tế, owner/deadline/failure path, không hứa human luôn đúng. | back, example |
| ai-safety-ethics / 19 | Appeal mechanism | Giữ định nghĩa, thêm đầu vào và trách nhiệm; không tự suy quyền pháp lý phổ quát. | back, example |
| ai-safety-ethics / 20 | Dataset provenance | Bổ sung version/transforms/quyền và không coi provenance là chứng nhận tự động về tính đúng. | back, example |
| ai-safety-ethics / 21 | Consent record | Làm rõ hai nghĩa consent hay bị lẫn; EDPB có nhiều căn cứ GDPR, không khẳng định mọi xử lý đều bắt buộc consent. | back, example |
| ai-safety-ethics / 22 | Copyright assessment | Bổ sung public domain/ngoại lệ/pháp vực dựa WIPO; giữ ở nguyên tắc kiểm quyền, không tự kết luận pháp lý cho corpus cụ thể. | back, example |
| ai-safety-ethics / 23 | Defense in depth | Thêm common failure và phân biệt nhiều lời nhắc với các lớp kiểm soát độc lập. | back, example |
| ai-safety-ethics / 24 | Safety acceptance gate | Thêm tiêu chí số minh họa cụ thể và positive control, không gọi 0 lỗi fixture là 0 rủi ro production. | back, example |
| ai-safety-ethics / 25 | Residual risk | Giữ ý đúng, bổ sung owner/giới hạn bằng chứng thay kết luận qua test là an toàn tuyệt đối. | back, example |

## Kiểm thực hành và render

[Native receipt](practice/runtime-evidence/b4-card-review/native-references.json):
17 nhóm tham chiếu, chạy SQLite cục bộ trên DB tạm. Ca dương và ca lỗi có chủ đích:

- Grain/khóa ghép, join thiếu tenant làm 2 ticket thành 6 hàng; duplicate key/orphan bị chặn,
  NULL FK vẫn nhận khi không có NOT NULL. Khóa TEXT thường nhận 2 NULL;
  explicit NOT NULL chặn. FK tắt cho qua orphan, bật lại chặn orphan mới.
- LEFT JOIN khách không ticket cho COUNT(*)=1 nhưng COUNT(ticket.id)=0;
  NULL=NULL cho UNKNOWN. Binding chặn payload ở vị trí giá trị; nối chuỗi cùng payload
  trả cả 2 hàng. SELECT ? trả literal tên cột, không biến thành định danh.
- DB mode=ro chặn INSERT nhưng UDF vẫn append được vào list Python.
  Authorizer cho truy vấn bảng public và chặn 9 ca: bảng/cột riêng, alias/CTE/subquery,
  hàm, DELETE, ATTACH, PRAGMA và cột bịa. Chặn cột bịa là lỗi phân giải schema,
  không quy hết 9 ca cho callback authorizer.
- Progress handler ngắt truy vấn theo số lần callback; **không đo wall-clock timeout**.
  SUM với LIMIT 1 vẫn gọi UDF trên 4 hàng; một hàng vẫn có thể chứa ô 10.000 byte.
- So đa tập phát hiện hàng lặp; ca thêm NULL phá tương đương hai SQL.
  Oracle tính tay 200; join lỗi cho 400; SUM DISTINCT lỗi cho 100; sửa grain cho 200.
  Có EXPLAIN QUERY PLAN nhưng không đo SLA hoặc thống kê runtime của plan.
- Regex redaction bỏ email thường trong JSON lồng nhưng bỏ sót dạng viết tránh regex;
  hash của mã giả đoán được qua tập 100 ứng viên, không phải đảo hàm hash.
  URL parser từ chối 7 biến thể đích sai; không gửi mạng, không kiểm DNS pinning.
  Toy grant map kiểm thu hồi quyền, subgroup/counterfactual/gate dùng fixture giả.
  Những ca này không phải audit bảo mật ứng dụng hoặc đo model thật.

[UI/check receipt](practice/runtime-evidence/b4-card-review/check.json): 50 thẻ × 3 mode,
150 lượt lật, 300 mặt; 2 deck × 3 mode = 6 lượt danh sách. Dùng React/CSS thật trên
Vite, fixture API chặn mọi write, không cập nhật lịch FSRS hay D1. Kiểm khớp front/back/example,
overflow ngang và lỗi trang; không chứng minh mọi vị trí cuộn tránh hoàn toàn chat bubble.
[Ghi chú UI còn riêng](card-render-ui-notes.md) vẫn áp dụng, không sửa app trong lô này.

`npm run validate` và `npm run content:check` được runner gọi và lưu exit code/hash log.
Giữ 324 ID thẻ, 350 ID câu; 86 nguồn giảng khác giữ nguyên byte.
Tổng các lô B1–B4: 627 lượt lật, 1.254 mặt thẻ và 21 lượt danh sách.
[Audit hiện hành](practice/runtime-evidence/content-review-current-audit.json)
phát lại các overlay trên manifest question-first-pass; không viết lại receipt câu hỏi cũ.

## Đối chiếu các ý gần nhau

| Cặp | Quyết định và ranh giới nội dung |
|---|---|
| SQL grain / Primary key | Giữ: đơn vị nghiệp vụ khác ràng buộc nhận diện. Hai ticket của hai tenant có thể cùng ticket_id. |
| Join cardinality / Join fanout | Giữ: số quan hệ khớp khác hậu quả lặp metric; thẻ fanout có phản ví dụ SUM DISTINCT riêng. |
| SQL reference query / Business oracle | Giữ: một artifact SQL đối chiếu khác quy tắc/kết quả độc lập dùng kiểm chính artifact đó. |
| SQL allowlist / Database authorizer / SQL sandbox | Giữ: chính sách đối tượng, cơ chế DB và môi trường giới hạn nhiều tài nguyên là ba năng lực khác nhau. |
| SQL parameter binding / SQL injection | Giữ: cách truyền giá trị khác đường lỗi khi dữ liệu thành cú pháp; thẻ binding thêm ca định danh động. |
| Safety regression / Safety acceptance gate | Giữ: so hành vi trước/sau khác quyết định đạt ngưỡng phát hành có positive control. |
| Redaction / Pseudonymization | Giữ: loại/che thông tin khác thay mã vẫn liên kết được qua thông tin bổ sung. |
| Server-side authorization / Authorization filter (B3) | Giữ: quyền hiện hành ở mỗi hành động/resume khác predicate quyền trong truy hồi. Không coi một filter thay toàn bộ authorization. |
| Query timeout / Connection timeout và Read timeout (B1) | Giữ: ngân sách/hủy query khác chờ thiết lập kết nối hoặc chờ đọc chunk HTTP. |
| PII minimization / PII trong vector store (B6) | Phạm vi khác: giảm dữ liệu toàn luồng và bề mặt vector cụ thể. Chưa nghiệm thu thẻ B6, phải kiểm lại khi review bậc đó. |

Không phát hiện front trùng chính xác hoặc yêu cầu đổi front mới trong lô này.
Các nhóm nghi trùng đã ghi ở lô trước vẫn chờ quyết định, không xóa hay đổi ID ngầm.
Bảng trên là phân biệt mục tiêu học của các cặp đã xét, không chứng minh audit semantic
toàn track hoàn tất.

## Nguồn chính thức và giới hạn

- [SQLite quirks](https://www.sqlite.org/quirks.html) và
  [FK configuration](https://www.sqlite.org/foreignkeys.html): PK NULL và bật kiểm FK.
- [Python sqlite3](https://docs.python.org/3/library/sqlite3.html): binding, authorizer,
  progress handler và URI mode=ro. Native chạy SQLite 3.50.4; không suy engine khác giống hệt.
- [OWASP SSRF](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html):
  kiểm đích và redirect cần nhiều hơn so chuỗi host; fixture này chưa thực thi egress mạng.
- [EDPB về căn cứ xử lý](https://www.edpb.europa.eu/sme/be-compliant/process-personal-data-lawfully_en):
  sự đồng ý là một căn cứ trong GDPR, không phải duy nhất. Không suy GDPR áp cho mọi dự án.
- [WIPO copyright FAQ](https://www.wipo.int/en/web/copyright/faq-copyright):
  công khai trên Internet khác public domain; việc dùng phụ thuộc quyền/giấy phép/ngoại lệ và bối cảnh.

Nguồn web đối chiếu ngày 2026-12-04. Không đánh giá pháp lý một corpus thật, không gọi
dịch vụ model, không kiểm chất lượng text-to-SQL thực tế, không audit toàn bộ app/D1.
Lô B4 này chưa seed/deploy; bản phát hành 50 sửa thẻ LLM/RAG trước đó là phạm vi riêng,
xem [release](../../../docs/releases/2026-12-04-card-revisions.md).
