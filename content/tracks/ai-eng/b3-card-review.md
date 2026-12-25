# Review79 thẻ LLM/RAG và vòng đời dữ liệu

Đã đọc54 thẻ `ai-llm-rag` và25 thẻ `ai-rag-data`, sửa back/example,
giữ front/deck/thứ tự/reading/tags/ID. Deck dùng chung chứa cả token/embedding của B2;
không chuyển thẻ chỉ để tên deck khớp bậc, tránh tạo thêm thay đổi ID.
Sau lô này đã review159/324 thẻ, còn165 thẻ.

## Sửa kiến thức chính

- Token không có tỷ lệ ký tự hoặc chênh lệch ngôn ngữ cố định. Context, output budget,
  usage tính phí và state theo hợp đồng model/API; cutoff không ngăn model dùng thông tin mới từ nguồn ngoài.
- Temperature thấp/0 không bảo đảm output lặp hoặc đúng; top-p không kiểm sự thật.
  Lost in the Middle là kết quả ở các điều kiện đã đo, không định luật mọi model.
- Cặp encoder query/document có thể khác nhau nhưng tương thích; cùng chiều không đủ.
  `input_type` có thể optional. Nhiều chiều không tự tốt hơn; vector gần theo metric không là oracle relevance.
- Dot=cosine và thứ hạng L2 tương ứng cần vector đơn vị đúng điều kiện; cosine vector0 có miền xác định riêng.
  Exact kNN, recall ANN, relevance recall, query hit và claim coverage là các đơn vị khác nhau.
- Bỏ hứa ANN/HNSW/cross-encoder luôn nhanh hoặc chính xác hơn. Reranker không cứu được
  item ngoài pool; tăng top-k/size/overlap/scan budget cần đo cả quality, cost và quyền.
- pgvector parameters/operator/dimension limit được gắn type/version; SQL trong thẻ dùng vector
  hai chiều thật thay literal `[...]` không chạy được. Đây là ví dụ backend để thực hành sau
  phần chuẩn bị SQL, không thêm SQL vào cổng bắt buộc B3.
- Metadata phải có provenance; ACL cần theo các đường retrieval, parent expansion, cache, tool và output.
  Không suy governance tự kế thừa từ bảng sang index. Tài liệu Databricks AI Search đang nêu
  row/column permissions không được hỗ trợ ở index, có thể làm ACL ở ứng dụng bằng filter.
- Tombstone khác physical deletion; rollback/snapshot không được khôi phục quyền/xóa đã thu hồi.
  Dedup/canonical source không tự gộp quyền hoặc làm nguồn thành đúng/public.
- Citation phải hỗ trợ đúng claim/span/version. Guard no-answer cần ca có đáp án để tránh
  hệ từ chối hết vẫn được coi là đạt. Schema-pass hoặc đưa nguồn vào prompt chưa là grounding-pass.

## Nhận xét từng thẻ

| Deck / thẻ | Front | Nhận xét nội dung cũ / sửa | Trường đổi |
|---|---|---|---|
| ai-llm-rag / 1 | Token (trong LLM) | Bỏ quy tắc xấp xỉ tiếng Anh/Việt thành khẳng định chung; tách token, context và các loại phí. | back, example |
| ai-llm-rag / 2 | Tokenizer | Sửa mỗi họ model có tokenizer riêng thành phụ thuộc hợp đồng thực; thêm version. | back |
| ai-llm-rag / 3 | Context window | Không đóng cứng công thức đếm cho mọi API hoặc coi cache miễn context; overflow tùy hợp đồng. | back |
| ai-llm-rag / 4 | Model có trí nhớ giữa các request không? | Giữ ý hiện có, bổ sung state reference và không đồng nhất memory với cập nhật weights. | back |
| ai-llm-rag / 5 | Lost in the Middle | Giới hạn kết luận paper theo điều kiện đo, không suy cứ ít chunk hơn là tốt hơn. | back |
| ai-llm-rag / 6 | Max output tokens | Không giả định mọi API đếm như nhau hoặc truncation luôn làm JSON lỗi. | back |
| ai-llm-rag / 7 | Temperature | Bỏ lời hứa ổn định/lặp lại được và không coi temperature cao luôn làm lạc đề. | back, example |
| ai-llm-rag / 8 | Temperature 0 có đảm bảo đầu ra giống hệt mỗi lần không? | Không hứa gần như xác định trên mọi dịch vụ; tách tính tái lập với correctness. | back |
| ai-llm-rag / 9 | Top-p (nucleus sampling) | Bỏ quy tắc cấm chỉnh hai tham số như định luật; ví dụ xác suất kiểm được. | back |
| ai-llm-rag / 10 | Hallucination | Không quy mọi lỗi về một nguyên nhân duy nhất; làm rõ factual/grounding và kiểm nguồn. | back |
| ai-llm-rag / 11 | Knowledge cutoff | Sửa khẳng định model không biết sự kiện sau cutoff; phân biệt parametric knowledge và dữ liệu lúc chạy. | back |
| ai-llm-rag / 12 | Grounding | Không mặc định tài liệu thật hoặc RAG là grounding duy nhất; thêm kiểm claim và quyền. | back |
| ai-llm-rag / 13 | Fine-tuning so với RAG, khi nói về kiến thức | Không cấm fine-tuning mang kiến thức hoặc hứa RAG tự cập nhật/quản trị đúng. | back |
| ai-llm-rag / 14 | Embedding | Bỏ hứa cùng nghĩa luôn gần và ví dụ chiều tùy ý; khái niệm có thể áp text hoặc input khác. | back, example |
| ai-llm-rag / 15 | Vì sao phải dùng cùng embedding model cho tài liệu và câu hỏi? | Back sửa tiền đề front sai; ghi đề xuất front riêng, chưa đổi ID. Hai encoder khác nhau có thể được thiết kế thành cặp. | back |
| ai-llm-rag / 16 | Cosine similarity | Bổ sung hướng âm, miền xác định và không coi similarity là độ đúng semantic đã hiệu chuẩn. | back |
| ai-llm-rag / 17 | Dot product và cosine khi vector đã chuẩn hoá | Sửa thiếu điều kiện cả hai phía và phân biệt thứ hạng toán với hiệu năng/ANN. | back |
| ai-llm-rag / 18 | Số chiều embedding ảnh hưởng gì? | Bỏ suy nhiều chiều thường tốt hơn như quy tắc chọn; không gắn model cụ thể làm kiến thức bền. | back |
| ai-llm-rag / 19 | input_type (query và document) trong embedding | Voyage docs nói optional và các kiểu vẫn tương thích; bỏ khẳng định luôn cần/luôn giảm chất lượng. | back |
| ai-llm-rag / 20 | Anthropic có embedding model riêng không? | Xác minh lại nguồn chính thức, giữ thời điểm và đề xuất front theo hướng bền riêng; không suy từ tên Claude sang embedding. | back, example |
| ai-llm-rag / 21 | kNN chính xác (brute force) | Sửa 'đúng nhất' thành exact theo metric; không đồng nhất gần nhất với đáp án đúng. | back |
| ai-llm-rag / 22 | ANN (approximate nearest neighbor) | Bỏ cam kết nhanh hơn nhiều và chỉ xét phần nhỏ trong mọi đường thực thi. | back |
| ai-llm-rag / 23 | Recall của ANN | Làm rõ đơn vị/query, oracle exact và không suy95% cho mọi truy vấn/slice. | back |
| ai-llm-rag / 24 | HNSW | Giữ trực giác graph, bỏ performance guarantee và tách khỏi knowledge graph. | back |
| ai-llm-rag / 25 | Tham số HNSW của pgvector | Không đóng cứng default thành kiến thức bền hoặc hứa tăng luôn tốt; đối chiếu cấu hình runtime. | back |
| ai-llm-rag / 26 | IVF (IVFFlat) | Bỏ kết luận luôn kém recall/tốc độ hoặc ít RAM trong mọi triển khai. | back |
| ai-llm-rag / 27 | Toán tử khoảng cách của pgvector | Thay literal '[...]' không chạy được bằng vector hai chiều cụ thể; kiểm operator theo phiên bản. | back, example |
| ai-llm-rag / 28 | Giới hạn số chiều khi đánh index trong pgvector | Giữ ví dụ có nguồn/version, phân biệt backend đang chạy với README hiện hành và không coi halfvec luôn tồn tại. | back |
| ai-llm-rag / 29 | RAG (Retrieval-Augmented Generation) | Giữ mẫu kiến trúc, không giới hạn duy nhất vào một pipeline dense/text hoặc đồng nhất RAG với correctness. | back |
| ai-llm-rag / 30 | Hai pha của RAG | Gắn phạm vi dense điển hình thay định nghĩa bắt buộc mọi RAG; thêm lỗi liên pha. | back |
| ai-llm-rag / 31 | Chunking | Bỏ size ngầm định cố định; giữ liên kết nguồn và đo chất lượng thay khẩu hiệu. | back |
| ai-llm-rag / 32 | Chunk overlap | Bỏ tỷ lệ phổ biến thành quy định; thêm duplicate/span và trade-off. | back |
| ai-llm-rag / 33 | Chọn chunk size thế nào? | Bổ sung generation/safety/cost, không tối ưu một metric hoặc xem test rồi tune mãi. | back |
| ai-llm-rag / 34 | Chunk theo cấu trúc | Sửa giữ bảng/code nguyên khối vô điều kiện; xử lý quá budget mà giữ provenance. | back |
| ai-llm-rag / 35 | Parent-child retrieval | Thêm ACL khi expand và budget; tránh coi smallretrieve/largepack là chất lượng bảo đảm. | back |
| ai-llm-rag / 36 | Metadata filter trong RAG | Không coi một WHERE retrieval là toàn bộ phân quyền; bổ sung parent/cache và nguồn metadata. | back |
| ai-llm-rag / 37 | Vì sao filter với ANN index có thể trả ít hơn k kết quả? | Bỏ phép suy10%×ef_search như bảo đảm từngquery; iterative scan từ0.8 cần runtime hỗ trợ và còn scan cap. | back |
| ai-llm-rag / 38 | BM25 | Thêm length normalization và analyzer; không hứa BM25 luôn giỏi mọi mã/tên riêng. | back |
| ai-llm-rag / 39 | Hybrid search | Không định nghĩa bắt buộc song song BM25+dense hoặc hứa lấy đủ hai loại khớp. | back |
| ai-llm-rag / 40 | Reciprocal Rank Fusion (RRF) | Tách ký hiệu c với k, tie và identity; không xem60 là hằng số tốt nhất mọi workload. | back |
| ai-llm-rag / 41 | Reranker (cross-encoder) | Bỏ cam kết luôn chính xác hơn bi-encoder; đo quality/cost và giới hạn candidate recall. | back |
| ai-llm-rag / 42 | Bi-encoder và cross-encoder | Giữ khác biệt cơ chế, bỏ thứ hạng hiệu năng tuyệt đối và không nhầm mọi reranker đều cross-encoder. | back |
| ai-llm-rag / 43 | Contextual Retrieval (Anthropic) | Giữ tên phương pháp, phân biệt preprocessing với systemprompt và không chép benchmark thành guarantee. | back |
| ai-llm-rag / 44 | Recall@k (retrieval) | Tách oracle relevance với exact neighbors; ít nhất một hit chưa có nghĩa lấy đủ mọi bằng chứng. | back |
| ai-llm-rag / 45 | Precision@k (retrieval) | Nêu mẫu số và cách xử lý thiếu k; precision giảm chưa chắc làm câu trả lời sai. | back |
| ai-llm-rag / 46 | System prompt | Không hứa roleprompt tự tách hoàn hảo dữ liệu/chỉ dẫn hoặc chống injection. | back |
| ai-llm-rag / 47 | Few-shot prompting | Thêm chất lượng/quyền/contamination; không coi model luôn bắt chước đúng hoặc chỉ dùng cặpinput/output. | back |
| ai-llm-rag / 48 | Structured output | Không đồng nhất ép tool với bảo đảm input schema, hoặc JSON mode với strict schema. | back |
| ai-llm-rag / 49 | Tách dữ liệu khỏi chỉ dẫn trong prompt | Giữ cách trình bày như biện pháp hỗ trợ, không biến tag thành rào chắn bảo mật. | back |
| ai-llm-rag / 50 | Stale data trong RAG | Sửa định nghĩa chỉ nói index cũ; thêm các đường dẫn xuất và lỗi cache. | back |
| ai-llm-rag / 51 | Hành vi no-answer trong RAG | Sửa khẳng định vector search luôn trả k; threshold/reranker không tự bảo đảm abstention đúng. | back |
| ai-llm-rag / 52 | pgvector so với vector DB chuyên dụng | Bỏ phân chia quy mô vừa/rất lớn như lời khuyên chắc chắn; giữ trade-off dựa số đo. | back |
| ai-llm-rag / 53 | Vector search trên lakehouse | Không mặc định sync/governance tự động; tài liệu Databricks hiện không hỗ trợ row/column permissions ở index. | back |
| ai-llm-rag / 54 | Kỹ năng DA/DE tái dùng cho RAG | Giữ bản đồ kỹ năng; kinh nghiệm dữ liệu không thay mọi cổng chất lượng model. | back |
| ai-rag-data / 1 | Source identifier | Thêm namespace và quy tắc identity; cùng tên không có nghĩa cùng nguồn. | back, example |
| ai-rag-data / 2 | Document version | Phân biệt các loại version, không dùng một trường để đại diện mọi thay đổi. | back, example |
| ai-rag-data / 3 | Chunk identifier | Bổ sung collision, rechunk và provenance; số thứ tự chunk không luôn là identity ổn định. | back, example |
| ai-rag-data / 4 | Ingestion manifest | Manifest không chỉ là danh sách file; phân biệt đang xử lý, hoàn tất và lỗi. | back, example |
| ai-rag-data / 5 | Tombstone (document) | Làm rõ thứ tự event; tombstone khác việc xóa dữ liệu vật lý. | back, example |
| ai-rag-data / 6 | Deletion propagation | Một truy vấn search không đủ chứng minh đã xóa; ghi rõ scope và retention/backup. | back, example |
| ai-rag-data / 7 | Tenant isolation | Kiểm toàn bộ đường đọc và ca cache sai tenant; không bắt buộc storage vật lý riêng mỗi tenant. | back, example |
| ai-rag-data / 8 | Authorization filter | Tách auth filter với filter nghiệp vụ tùy ý; kiểm cả allow và deny ở backend. | back, example |
| ai-rag-data / 9 | Metadata provenance | Kiểm nguồn metadata, không coi JSON hợp lệ là nguồn quyền đáng tin. | back, example |
| ai-rag-data / 10 | Retrieval hit@k | Đơn vị hit là query; khác recall đầy đủ và chất lượng generation. | back, example |
| ai-rag-data / 11 | Index snapshot | Snapshot không là bản sao đủ toàn hệ hoặc quyền đọc lịch sử vĩnh viễn. | back, example |
| ai-rag-data / 12 | Embedding compatibility | Kiểm hợp đồng runtime; cùng họ hoặc cùng chiều chưa chứng minh cùng không gian. | back, example |
| ai-rag-data / 13 | Deduplication (documents) | Quy tắc khử trùng phải giữ identity và quyền, tránh gộp nhầm version/tenant. | back, example |
| ai-rag-data / 14 | Canonical source | Thêm tiêu chí chọn, quyền và lineage; canonical không tự là oracle đúng. | back, example |
| ai-rag-data / 15 | Citation span | Tách link tài liệu với evidence cho claim và quyền tại thời điểm đọc. | back, example |
| ai-rag-data / 16 | Retrieval candidate pool | Nêu vị trí đo recall; không thêm nguồn ngoài quyền sau bước chọn. | back, example |
| ai-rag-data / 17 | Reranking budget | Thêm đơn vị tài nguyên và trade-off; output nhỏ chưa có nghĩa work nhỏ. | back, example |
| ai-rag-data / 18 | Context packing | Giữ ID chưa đủ; kiểm span, điều kiện, coverage và budget output. | back, example |
| ai-rag-data / 19 | Document parser | Kiểm tính trung thành và giới hạn format; một parser không tự đọc đúng mọi PDF. | back, example |
| ai-rag-data / 20 | Ingestion quarantine | Thêm trạng thái lỗi và guard serving; quarantine không chỉ là thư mục chứa file. | back, example |
| ai-rag-data / 21 | Freshness test | Phân biệt test với SLA; kiểm đường cache, update và delete. | back, example |
| ai-rag-data / 22 | Retrieval regression | Chốt thiết kế đo và baseline; không quy nhân quả chỉ từ số tổng. | back, example |
| ai-rag-data / 23 | No-answer evaluation | Tách phương pháp đo với hành vi no-answer; chặn hết không được coi là đạt. | back, example |
| ai-rag-data / 24 | Index rollback | Giữ lifecycle/quyền hiện hành; quay lại bản cũ không tự là an toàn. | back, example |
| ai-rag-data / 25 | Evidence coverage | Ghi đơn vị claim và weight; không đếm URL thay evidence hoặc lẫn với document recall. | back, example |

[review.json](practice/runtime-evidence/b3-card-review/review.json) lưu nguyên từng bản cũ/mới và trường đổi.
Nhiều thẻ cũ thiếu ví dụ; các ví dụ mới đều có câu tiếng Anh kèm dịch Việt,
hoặc SQL có chú thích và fixture cụ thể. Bảng phân biệt nội dung sai/quá tuyệt đối,
điều kiện bị thiếu với bổ sung ví dụ/diễn đạt.

## PostgreSQL/pgvector thật

[Receipt SQL](practice/runtime-evidence/b3-card-review/pgvector-real.json):15 kiểm đạt trên
PostgreSQL16.15 và pgvector0.6.0 từ các gói Ubuntu đã tải/extract vào thư mục tạm.
Không chạy package-install scripts, không tạo system service hoặc đụng DB dự án.
Cluster mới dùng Unix socket riêng, tắt TCP, dữ liệu tổng hợp và đã dừng sau kiểm.

1. Chạy nguyên query trong thẻ operator: top2 cosine của vector[1,0] trả A,B.
   Kiểm toán tử L2, cosine distance và negative inner product; với dữ liệu đơn vị,
   ba cách xếp hạng tương ứng. Phản ví dụ không chuẩn hóa làm dot/cosine chọn khác nhau.
2. Tạo HNSW và IVFFlat thật; EXPLAIN xác nhận đúng index được dùng ở các ca nhỏ,
   truy vấn trả A,B. Không dùng ba vector để suy recall/latency/capacity production.
3. Candidate pool materialized lấy trước2, sau lọc chỉ còn1 item được phép;
   exact reference lọc trước có2. Đây là đối chứng cơ chế, không phải khẳng định mọi HNSW query
   với ef_search nhất định sẽ thiếu đúng số item đó.
4. Cột vector(2001) tạo được nhưng HNSW index bị từ chối với giới hạn2000 trong bản cài.
   Fixed reader role có SELECT/RLS chỉ thấy tenantA; DELETE bị từ chối.
   Không coi ca role này là audit mọi function/procedure, privilege hoặc mọi đường ứng dụng.

Bản0.6.0 đang chạy không có L1, halfvec hoặc iterative scan trong các kiểm này.
Giới hạn halfvec và iterative scan ở bản mới được **đối chiếu README, chưa chạy trên bản mới**.
Không dùng README hiện hành để nói runtime cũ đã hỗ trợ tính năng đó.
Receipt SQL tạo trước lượt sửa khoảng trắng ở các thẻ khác; helper và query thực thi khớp nguyên văn
với thẻ hiện hành. Native binder kiểm sự khớp này, giữ receipt cũ thay vì viết lại lịch sử nguồn.

## Các reference còn lại

[Native references](practice/runtime-evidence/b3-card-review/native-references.json) có15 nhóm quan sát,
bao gồm liên kết receipt PostgreSQL; không gọi model/provider:

- Cosine âm/vector0, unit-vector L2 identity, counterexample dot/cosine khi chưa normalize;
  xoay query mà giữ vector document cùng chiều làm thay top item. Không chạy encoder semantic thật.
- Oracle ANN4/5 khác relevance recall1/2 và hit100%; precision2/5 và claim coverage2/3 theo đơn vị đã ghi.
  RRF với hai ranking ABC/BCA cho B,A,C; nucleus p0.8 trên0.6/0.3/0.1 lấy hai token đầu.
- `Implementation.retrieve` thật chỉ là lexical baseline trong fixture, kiểm tenantA không nhận nguồnB;
  không gọi đó là BM25, embedding hoặc full per-user ACL.
- SQLite thật: query-only cache có thể lộ tenant khác; current grant/version/tombstone guard chặn đúng.
  Thu hồi grant dù nội dung chưa đổi vẫn chặn cache cũ. Tombstone chặn phục vụ nhưng raw cache row
  còn tồn tại cho tới bước delete cụ thể, nên query không thấy chưa chứng minh xóa mọi bản sao.
- Child public không cấp quyền đọc private parent; guard parent riêng từ chối.
  Upsert version1 không làm sống lại tombstone version2 trong hợp đồng thứ tự giả định.
- Dedup chỉ text hash gộp nhầm ba scope; grouping có tenant/scope giữ ranh giới minh họa.
  Cắt theo ký tự làm mất exception clause; budget đó không phải số token của tokenizer thật.
  Hệ từ chối cả5 query chỉ đạt2 ca no-answer và fail3 ca có đáp án.

Không đo live tokenizer/embedding/reranker, BM25 engine, Contextual Retrieval LLM,
Anthropic/Voyage/Databricks endpoint, hoặc xóa toàn bộ backup/export/replica thực.
Metadata/SQL guard minh họa không thay audit end-to-end production.

## Front, trùng ý và ID còn mở

[pending-fronts.json](practice/runtime-evidence/b3-card-review/pending-fronts.json) ghi hai đề xuất chưa áp dụng:

| Front hiện có | Đề xuất | ID cũ → ID nếu duyệt |
|---|---|---|
| Vì sao phải dùng cùng embedding model cho tài liệu và câu hỏi? | Có cần cùng embedding model cho tài liệu và câu hỏi không? | `s_69eb1ea6625ec22c` → `s_f2ca8f30fc819de9` |
| Anthropic có embedding model riêng không? | Hợp đồng dịch vụ embedding cần kiểm gì? | `s_5c13c3c0e8d65c5b` → `s_545b989f403359b0` |

Front đầu có tiền đề sai, back đã trả lời đúng về compatibility. Front sau là thông tin danh mục
mau cũ, được kiểm lại ngày2026-12-04; thay bằng năng lực khác cần quyết định về ý thẻ/lịch sử SRS,
không chỉ alias ID. Không tự thay hoặc chuyển deck.

Hai ứng viên trùng ý cụ thể ở
[semantic-candidates.json](practice/runtime-evidence/b3-card-review/semantic-candidates.json):
temperature7/8 và encoder compatibility15/ai-rag-data12. Chưa xóa/gộp hoặc tạo thẻ mới có cùng ý.
Các quan hệ với abstention/no-answer, schema/contract và stale chunk sẽ đối chiếu tiếp ở các deck sau.
23 trường hợp migration thẻ gốc và các quyết định stem câu hỏi vẫn giữ riêng;
ID trước/sau lô này không đổi không có nghĩa đã giải quyết lifecycle legacy23 thẻ.

## Render và kiểm nguồn

[UI/checks](practice/runtime-evidence/b3-card-review/check.json):237 lượt lật/474 mặt thẻ,
6 lượt danh sách deck ở desktop/mobile/dark. Nội dung khớp source, không lỗi JS hoặc tràn ngang;
rating bị fulfill trong fixture, không ghi SRS/D1. Validate/content:check exit0.
Kiểm ảnh/hit-test bổ sung thấy chat bubble che một phần preview lịch ôn ở mobile scrollY0;
cuộn tới cuối trang hết che. [Ghi chú và đề xuất code riêng](card-render-ui-notes.md)
phân biệt lỗi overlay này với overflow ngang; không tuyên bố mọi control luôn không bị che.
324 ID thẻ và350 ID câu giữ nguyên;86 nguồn giảng khác không đổi.
Lũy kế159 thẻ có477 lượt lật/954 mặt thẻ; đây là tổng receipt các lô, không một lượt ôn chung159 thẻ.
Không seed/deploy và chưa nghiệm thu toàn track hoặc hết trùng ý.

## Nguồn sơ cấp đã đối chiếu

- [pgvector README](https://github.com/pgvector/pgvector): type/index/operator/parameters và version;
  native runtime ghi riêng0.6.0, không nhầm với nhánh README hiện hành.
- [Voyage embeddings](https://docs.voyageai.com/docs/embeddings): input_type optional và hợp đồng compatibility.
- [Anthropic embeddings](https://platform.claude.com/docs/en/build-with-claude/embeddings):
  thông tin danh mục đọc ngày2026-12-04, không coi là bất biến hoặc bằng chứng gọi endpoint.
- [Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval):
  context theo chunk trước embedding/BM25; không chép tỷ lệ benchmark thành bảo đảm.
- [Lost in the Middle](https://arxiv.org/abs/2307.03172): giới hạn theo task/model/vị trí đã nghiên cứu.
- [Microsoft RRF](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking):
  fusion constant khác nearest-neighbor k; trang vẫn có nội dung đọc được dù xuất hiện banner authorization.
- [Databricks AI Search](https://docs.databricks.com/aws/en/ai-search/ai-search):
  sync/index/access controls và hạn chế row/column permissions, không phát hành lại bài data-eng.

Các nguồn đã đọc web; không từ readability suy native GET200.
